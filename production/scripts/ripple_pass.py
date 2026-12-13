"""Bake Cycles bump normals on a 24 metre orthographic patch in a fresh scene.
Run in Blender from the project root with --factory-startup. This file renders
a dedicated data pass, not the visible river or a camera background.

Output: tmp/ripples.raw, 600 contiguous RG8 frames. NormalXY = (RG8 - 128) *
0.07 / 127. X increases from left to right, Y from bottom to top (first row
y=0). World span [0,24] m on each axis, texels sampled at centres. Times are
zero-based 2160..2759 / 24, sampled at Blender frames 2161..2760.
"""
import bpy,sys,os,time,json
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
os.chdir(root);sys.path.insert(0,str(root/'scripts'))
import river
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
N=int(args[0]) if args else 512
spp=int(args[1]) if len(args)>1 else 2
frames=int(args[2]) if len(args)>2 else 600
dd=root/'tmp'/'river'
dd.mkdir(exist_ok=True,parents=True)
outdir=root/'qa'/'river';outdir.mkdir(exist_ok=True,parents=True)
exr=dd/'micro.exr'
path=root/'tmp'/'ripples.raw' if frames==600 else dd/'trial.raw'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.name='秦淮河 · 24 米正交水样'
sc.frame_start=2161;sc.frame_end=2760;sc.render.fps=24
sc.render.engine='CYCLES';sc.cycles.device='CPU'
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.cycles.samples=spp;sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=0
sc.render.use_persistent_data=True
sc.render.resolution_x=sc.render.resolution_y=N
sc.render.resolution_percentage=100
sc.cycles.pixel_filter_type='BOX';sc.cycles.use_animated_seed=False
sc.render.image_settings.file_format='OPEN_EXR'
sc.render.image_settings.color_depth='16';sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.exr_codec='NONE'
sc.render.filepath=str(exr)
cam=bpy.data.objects.new('正交机位',bpy.data.cameras.new('24米'))
sc.collection.objects.link(cam);sc.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=24.;cam.location=(12,12,10)
mesh=bpy.data.meshes.new('平面')
mesh.from_pydata([(-1,-1,0),(25,-1,0),(25,25,0),(-1,25,0)],[],[(0,1,2,3)]);mesh.update()
patch=bpy.data.objects.new('水样',mesh);sc.collection.objects.link(patch)
mat=river.shader(False);mesh.materials.append(mat)
nt=mat.node_tree;nd=nt.nodes
normal=nd['水气界面 · 1.333'].inputs['Normal'].links[0].from_socket
# Expose signed world-space XY directly through an unclamped floating-point
# emission pass, using a +0.5 bias so negative normals survive RGB transport.
bias=nd.new('ShaderNodeVectorMath');bias.operation='ADD';bias.inputs[1].default_value=(.5,.5,0)
nt.links.new(normal,bias.inputs[0])
em=nd.new('ShaderNodeEmission')
nt.links.new(bias.outputs[0],em.inputs[0])
nt.links.new(em.outputs[0],nd['秦淮水面'].inputs[0])
buf=np.empty((N,N,4),'f')
stats=[];last=None
t0=time.time()
with path.open('wb') as out:
    for i in range(frames):
        t=time.time()
        sc.frame_set(2161+i)
        bpy.ops.render.render(write_still=True)
        image=bpy.data.images.load(str(exr),check_existing=False)
        image.pixels.foreach_get(buf.ravel());bpy.data.images.remove(image)
        xy=buf[:,:,:2]-.5
        assert np.isfinite(xy).all() and np.max(np.abs(xy))<.9
        q=np.clip(np.rint(xy*(127/.07))+128,1,255).astype('u1')
        q.tofile(out);out.flush()
        dt=float(abs(xy-last).mean()) if last is not None else 0.
        last=xy.copy()
        stats.append([i+2160,float(xy[:,:,0].std()),float(xy[:,:,1].std()),float((abs(xy)>.07).mean()),dt,round(time.time()-t,4)])
        if i<4 or not (i+1)%48: print('CYCLES WATER',stats[-1],round(time.time()-t0,3),flush=True)
elapsed=round(time.time()-t0,3)
summary=dict(frames=frames,res=N,spp=spp,seconds=elapsed,bytes=path.stat().st_size,mean_std_xy=np.array(stats)[:,1:3].mean(0).tolist(),clipped=float(np.mean(np.array(stats)[:,3])),mean_delta=float(np.mean(np.array(stats)[1:,4])) if frames>1 else 0.,blender=bpy.app.version_string)
print('CYCLES COMPLETE',summary,flush=True)
assert summary['bytes']==N*N*2*frames
if frames==600:
    assert summary['mean_delta']>.00001
    (outdir/'pass.json').write_text(json.dumps(summary,indent=2))
