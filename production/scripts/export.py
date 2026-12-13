"""Evaluated Blender data -> triangle stream and editable transform tracks."""
import os,sys,bpy,struct,time
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent.parent;os.chdir(root)
sys.path.insert(0,str(root/"scripts"))
from film8 import oldtime
def arr(group,attr,dtype,width):
    a=np.empty(len(group)*width,dtype);group.foreach_get(attr,a)
    return a.reshape(-1,width) if width>1 else a
def run(gray=False):
    for sc in sorted(bpy.data.scenes,key=lambda s:s.name):
        if not sc.name[:2].isdigit() or sc.name[:2]=="00":continue
        idx=int(sc.name[:2]);bpy.context.window.scene=sc;sc.frame_set(sc.frame_start)
        if "--museum-only" in sys.argv and idx!=1:continue
        pref='gray' if gray else 'shot'
        obs=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
        mats=list(bpy.data.materials);mt={m:i for i,m in enumerate(mats)}
        mm=np.array([[*m.diffuse_color[:3],m.get('family',0),m.roughness,m.metallic,m.get('radiance',0),0] for m in mats],'f')
        print('STREAM',sc.name,len(obs),flush=True)
        with open('tmp/%s%d.bin'%(pref,idx),'wb') as out:
            base=Path(out.name+'.skin')
            if base.exists():base.unlink()
            nvert=0; deform=[]; ind_map=[]
            n=0;out.write(bytes(20));mm.tofile(out)
            for k,o in enumerate(obs):
                d=o.data;tri=d.loop_triangles
                if not len(tri):continue
                pos=arr(d.vertices,'co','f',3)
                ind=arr(tri,'vertices','i',3);pol=arr(tri,'polygon_index','i',1)
                f=arr(d.polygons,'material_index','i',1)[pol]
                mid=np.array([mt[x.material] for x in o.material_slots])[f]
                smooth=arr(d.polygons,'use_smooth','?',1)[pol]
                norm=arr(d.polygons,'normal','f',3)[pol]
                a=np.empty((len(tri),3,8),'f')
                a[:,:,:3]=pos[ind];a[:,:,3]=mid[:,None];a[:,:,4:7]=norm[:,None,:]
                if smooth.any():a[smooth,:,4:7]=arr(d.vertices,'normal','f',3)[ind[smooth]]
                if o.get('deform4',0) and not gray:
                    ii=ind.ravel().astype('<i4')
                    ind_map.append(np.column_stack((np.arange(n,n+ii.size,dtype='<i4'),ii+nvert)))
                    deform.append((o,len(d.vertices)))
                    nvert+=len(d.vertices)
                a[:,:,7]=k;n+=a.shape[0]*3;a.tofile(out)
            if deform:
                assert idx in (2,3)
                t0,t1=(22*24,35*24) if idx==2 else (35*24,49*24)
                lookup=np.vstack(ind_map)
                print('SKIN STREAM',idx,nvert,len(lookup),[(o.name,n) for o,n in deform],flush=True)
                skin=open(base,'wb');skin.write(struct.pack('<5i',0x534b4934,t0,t1,nvert,len(lookup)))
                lookup.astype('<i4').tofile(skin)
                capture=np.empty((nvert,6),dtype='<f4')
                deps=bpy.context.evaluated_depsgraph_get()
            iris=[]
            for f in range(sc.frame_start,sc.frame_end+1):
                sc.frame_set(f);cam=sc.camera;ma=cam.matrix_world;iris.append(cam.data.dof.aperture_fstop)
                np.array([*ma.translation,cam.data.lens,*ma.col[0].xyz,cam.data.dof.focus_distance,*ma.col[1].xyz,oldtime((f-1)/24),*-ma.col[2].xyz,idx],'f').tofile(out)
                np.array([o.matrix_world.transposed()[:] for o in obs],'f').tofile(out)
                if deform and t0<=f-1<t1+(288 if idx==3 else 0) and not (idx==3 and 1008<=f-1<1296):
                    loc=0
                    for orig,nv in deform:
                        ob=orig.evaluated_get(deps); dm=ob.data
                        assert len(dm.vertices)==nv,(orig.name,nv,len(dm.vertices))
                        capture[loc:loc+nv,:3]=arr(dm.vertices,'co','f',3)
                        capture[loc:loc+nv,3:]=arr(dm.vertices,'normal','f',3)
                        loc+=nv
                    if (f-1)%48==0:
                        print('DEFORM',f-1,float(np.std(capture[:,:3])),flush=True)
                        assert np.isfinite(capture).all()
                    capture.tofile(skin)
            if deform:
                assert skin.tell()==20+len(lookup)*8+nvert*24*(t1-t0)
                skin.close()
            np.array(iris,dtype="<f4").tofile(out.name+".iris")
            out.seek(0);out.write(struct.pack('5i',n,len(obs),len(mats),sc.frame_start-1,sc.frame_end))
        print('EXPORTED',sc.name,n//3,flush=True)
if __name__=='__main__':run('--gray' in sys.argv)
