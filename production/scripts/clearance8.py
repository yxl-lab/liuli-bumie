"""Optional correction for a reverse shot. Run in Blender on a copy of V8.
The baked camera and release take do not see this area. This does not edit
the master on disk. Pass -- --save-copy for a separate, editable test copy."""
import os,bpy,numpy as np,sys
from mathutils import Matrix,Vector
from pathlib import Path
sc=next(s for s in bpy.data.scenes if s.name.startswith('03'))
bpy.context.window.scene=sc
sc.frame_set(894)
brick=next(o for o in sc.objects if o.name.startswith('象纹拱门砖'))
dg=bpy.context.evaluated_depsgraph_get()
name='反打 · 指尖让位'
axis=(brick.matrix_world.to_3x3()@Vector((1.,0.,0.))).normalized()
for ob in list(sc.objects):
    if not ('屈指与虎口 · R' in ob.name or '甲床与纹理 · R' in ob.name):continue
    hand=ob.evaluated_get(dg)
    assert len(ob.data.vertices)==len(hand.data.vertices)
    co=np.empty(len(hand.data.vertices)*3,dtype='f')
    hand.data.vertices.foreach_get('co',co)
    tr=brick.matrix_world.inverted() @ hand.matrix_world
    xyz=co.reshape(-1,3)@np.array(tr.to_3x3()).T + np.array(tr.translation)
    r=np.linalg.norm(xyz-[.162,-.025,.003],axis=1)
    vg=ob.vertex_groups.new(name=name)
    w=np.clip((.040-r)/.025,0.,1.);w=w*w*(3.-2.*w)
    for j in np.flatnonzero(w>0):vg.add([int(j)],float(w[j]),'REPLACE')
    # After armature deformation, apply a small translation in object space.
    # Move with the animated wrist instead of attaching it to a world position.
    local=ob.matrix_world.inverted().to_3x3()@axis
    for i,key in enumerate('XYZ'):
        if abs(local[i])<.000001:continue
        m=ob.modifiers.new(name+' '+key,'DISPLACE')
        m.direction=key;m.vertex_group=vg.name;m.mid_level=0.
        for t,x in [(891,0.),(892,.00036),(893,.0021),(894,.00345),(895,.0021),(896,.00036),(897,0.)]:
            m.strength=x*local[i]
            m.keyframe_insert(data_path='strength',frame=t)
    print('CORRECT',ob.name,len(np.flatnonzero(w>0)),flush=True)
sc.frame_set(894)
if '--save-copy' in sys.argv:
    base=Path(bpy.data.filepath).resolve().parent
    dst=base/'琉璃不灭·反打备选.blend'
    if dst.exists():raise FileExistsError(dst)
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),copy=True,relative_remap=False)
