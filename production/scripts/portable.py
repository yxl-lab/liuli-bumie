import bpy,pathlib
from pathlib import Path
base=Path(bpy.data.filepath).resolve().parents[1]
items=[]
sc=next(s for s in bpy.data.scenes if s.name.startswith("00"))
for st in sc.sequence_editor.strips:
 if st.type=='SOUND':
    p=st.sound.filepath
 elif st.type=='IMAGE':
    p=st.directory+st.elements[0].filename
 else:continue
 assert p.startswith('//')
 path=Path(bpy.path.abspath(p)).resolve()
 assert base/'assets' in path.parents and path.exists()
 items.append(path.name)
assert len(items)==20
hdr=[im for im in bpy.data.images if im.name.endswith('.hdr')]
assert len(hdr)>=2 and all(i.packed_file for i in hdr)
assert len(sc.timeline_markers)>=10
assert sum(i.name.startswith('旁白') for i in sc.timeline_markers)==10
print('Relocation ok',items,'embedded maps',len(hdr),'cues',10)

if sc.get('edition8'):
    current=next(x for x in bpy.data.scenes if x.name.startswith('05'))
    B=current.objects['镜头 B · 玻璃幕墙检视']
    assert B!=current.camera and B.animation_data and B.data.animation_data
    assert B.data.dof.use_dof
    import numpy as np
    from sys import path
    path.insert(0,str(base/'scripts'))
    import inspection8
    target=inspection8.path()
    old=bpy.context.window.scene
    bpy.context.window.scene=current
    start=current.frame_current
    error=0.
    for i in (0,24,48,96,144,192,240,287):
        current.frame_set(i+3241)
        v=[*B.location,*B.rotation_euler,B.data.lens,B.data.dof.focus_distance,B.data.dof.aperture_fstop]
        error=max(error,float(np.max(abs(target[i]-v))))
    current.frame_set(start)
    bpy.context.window.scene=old
    assert error<1e-4, error
    print('camera B ok',B.name,'maximum sampled difference',error)
