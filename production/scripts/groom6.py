"""Rebuild the temple and nape on the actual L3 surface. Short tapered strands."""
import bpy,bmesh,numpy as np
from kit import mat,Geo
def hairline(x,y):
    return (195+1.3*np.sin(x*.24)-111*np.clip((y+54)/75,0,1)**.86
       -63*np.exp(-((y+91)/11)**2)*np.clip((abs(x)-49)/11,0,1)+.78*np.sin(y*.46))
def refine(sc):
 for h in [o for o in sc.objects if 'elder_mix' in o and o.get('elder_mix',0)>.25 and not o.get('groom6')]:
    face=next(o for o in h.children if 'L3' in o.name)
    bm=bmesh.new();bm.from_mesh(h.data);bm.verts.ensure_lookup_table()
    seed=bm.verts[0];patch={seed};wave=[seed]
    while wave:
        v=wave.pop()
        for link in v.link_edges:
            q=link.other_vert(v)
            if q not in patch:patch.add(q);wave.append(q)
    assert len(patch)>130 and all('束发' in h.data.materials[f.material_index].name for vert in patch for f in vert.link_faces)
    bmesh.ops.delete(bm,geom=list(patch),context='VERTS')
    bm.to_mesh(h.data);bm.free();h.data.update()
    d=face.data
    v=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',v.ravel())
    xyz=v*1000+[0,-32,82]
    t=np.empty(len(d.loops),'i');d.loops.foreach_get('vertex_index',t);t=t.reshape((-1,3))
    m=np.empty(len(d.polygons),'i');d.polygons.foreach_get('material_index',m)
    x,y,z=xyz[t].mean(axis=1).T
    edge=hairline(x,y)
    pin=(abs(x)<72)|(y<-73)|(y>-19)
    mats=[bpy.data.materials[s] for s in ['发际·暖黑','束发·棕黑','发梢·栗褐']]
    for shade in mats:d.materials.append(shade)
    m[(z>edge-1.4)&pin]=6;m[(z>edge)&pin]=5;m[(z>edge+6)&pin]=4
    d.polygons.foreach_set('material_index',m);d.update()
    norm=np.empty_like(v);d.vertices.foreach_get('normal',norm.ravel())
    x,y,z=xyz.T;edge=hairline(x,y)
    g=Geo();r=np.random.default_rng(856)
    roots=np.where((abs(z-edge)<7.5)&(z<185)&(np.abs(x)<70)&(norm[:,2]<.6)&((y<-75)|(y>-30)))[0]
    def sprig(i,nape=True):
        p=v[i].copy();n=norm[i]
        side=np.sign(p[0])
        if nape:
            tangent=np.array([side*r.uniform(-.05,.052),r.uniform(-.21,.13),-1.])
            a=r.uniform(.006,.021)
            radius=r.uniform(.00018,.00052)
        else:
            tangent=np.array([-side*r.uniform(.03,.4),r.uniform(-.2,.25),-1.])
            a=r.uniform(.00082,.00265)
            radius=r.uniform(.00008,.00023)
        tangent-=np.dot(tangent,n)*n
        path=[p-n*radius,p+.34*a*tangent+n*radius*.77,p+.72*a*tangent+n*radius*1.31,p+a*tangent+n*radius*.9]
        g.tube(path,[radius*.52,radius,.66*radius,.054*radius],mats[r.choice(3,p=[.53,.38,.09])],4)
    for i in r.choice(roots,min(920,len(roots)),replace=False):sprig(i)
    candidates=np.where((z<66+.63*np.abs(x))&(z>46)&(y<-109)&(abs(x)<56)&(norm[:,1]<.17))[0]
    for i in r.choice(candidates,min(660,len(candidates)),replace=False):sprig(i,False)
    ob=g.build('鬓角与颌须 | 贴面散发',h)
    print('Groom',h.name,len(patch),len(roots),len(g.v),flush=True)
    h['groom6']=1
