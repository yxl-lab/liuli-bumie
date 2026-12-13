from pathlib import Path
import bpy,numpy as np
p=Path(__file__).resolve().parents[2]
out=p/'tmp/casting';out.mkdir(parents=True,exist_ok=True)
for n in ('GEO-body_male_realistic','GEO-head_sculpting_realistic','GEO-head_animation_realistic','Hand  - Realistic'):
 ob=bpy.data.objects[n];print('NAME',n,ob.location,ob.dimensions,ob.users_collection[:]);print('MODS',[(m.name,m.type) for m in ob.modifiers])
 for c in ob.users_collection:
    if c.asset_data:print('BY',c.asset_data.author,c.asset_data.license)
 if ob.modifiers[0].type=='MULTIRES':ob.modifiers[0].levels=min(3,ob.modifiers[0].total_levels)
 print('DATA',ob.data.name,[s.name for s in ob.material_slots])
 if n not in bpy.context.view_layer.objects:
    bpy.context.scene.collection.objects.link(ob)
 bpy.context.view_layer.update()
 d=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 def fetch(group,name,size,dt='f'):
    a=np.empty(len(group)*size,dt);group.foreach_get(name,a);return a.reshape((-1,size))
 v=fetch(d.vertices,'co',3);tri=fetch(d.loop_triangles,'vertices',3,'i')
 print('GEO',len(v),len(tri),v.min(0),v.max(0))
 if 'body' in n:
    tri=tri[(v[tri,2].min(1)>(v[:,2].max()-.315))]
    ix,tri=np.unique(tri,return_inverse=True);tri=tri.reshape(-1,3);v=v[ix]
 np.savez(out/(n+'.npz'),v=v,t=tri)
(out/'readme.txt').write_text(bpy.data.texts['README'].as_string())
