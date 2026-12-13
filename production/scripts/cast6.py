"""L3 face and neck replacement. Accessory geometry follows the same head pivot."""
from pathlib import Path
import bpy,numpy as np,bmesh
from kit import mat
def apply(sc):
    base=np.load(Path(__file__).resolve().parents[1]/'assets/cast6/master.npz')
    for h in [o for o in sc.objects if o.type=='MESH' and 'hm08' in o.name and 'elder_mix' in o]:
        age=h['elder_mix']
        hero=.26<age<.5
        if age<.26:continue
        assert len(h.data.vertices)>4388
        bm=bmesh.new();bm.from_mesh(h.data)
        bmesh.ops.delete(bm,geom=list(bm.verts)[:4388],context='VERTS')
        bm.to_mesh(h.data);bm.free();h.data.update()
        h['source']='MakeHuman hm08 hair support, hand modelled eyes, flyaways & turban'
        h.name='头巾眉眼 | 头颈枢轴 · hm08'
        v=base['v'].copy()
        if age>.5:
            v[:,0]*=1.024
            v[:,1]+=.0016*np.exp(-((v[:,2]-.052)/.022)**2)
        # Fit the eyelid margin around the inset sclera, then root the brows.
        vv=v*1000+[0,-32,82];x,y,z=vv.T
        v[:,2]-=.00027*(z-162)*np.exp(-((z-162)/10)**2-((abs(x)-29)/16)**4)*np.clip((-y-121)/22,0,1)
        mesh=h.data
        a=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',a.ravel())
        a*=1000;a+=[0,-32,82]
        b=a.copy();c=np.zeros(len(a),'i')
        for f in mesh.polygons:
            n=mesh.materials[f.material_index].name
            if n.startswith(('瞳','眼白','眼·','发际','束发','发梢')):c[list(f.vertices)]=1 if n.startswith(('瞳','眼白','眼·')) else 2
        a[c==1,1]+=3.25
        a[c==1,2]=.92*(a[c==1,2]-163)+162.2
        a[c==1,0]*=1.032
        brow=(c==2)&(a[:,1]<-118)&(a[:,2]>169)&(a[:,2]<191)&(abs(a[:,0])<61)
        pts=vv[(y<-104)&(z>166)&(z<196)]
        for j in range(7,63):
            idx=brow&(np.round(abs(a[:,0]))==j)
            if not idx.any():continue
            r=pts[abs(abs(pts[:,0])-j)<1.4]
            if not len(r):continue
            surf=r[:,1].min()
            a[idx,1]=surf+.28+.87*(b[idx,1]-np.median(b[brow&(abs(abs(b[:,0])-j)<4),1]))
            a[idx,2]=.87*(a[idx,2]-180)+178.5
        mesh.vertices.foreach_set('co',((a-[0,-32,82])*.001).astype('f').ravel());mesh.update()
        t=base['t'];d=bpy.data.meshes.new('匠人 · 耳廓至衣领')
        d.vertices.add(len(v));d.loops.add(t.size);d.polygons.add(len(t))
        d.vertices.foreach_set('co',v.ravel());d.loops.foreach_set('vertex_index',t.ravel())
        d.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i'))
        d.polygons.foreach_set('use_smooth',np.ones(len(t),'?'))
        for m in ['工匠·肤色','颧骨·赭','唇·赭红']:d.materials.append(bpy.data.materials[m])
        d.materials.append(mat('工匠 · 青须根','996446',5,.68))
        x,y,z=(v[t].mean(axis=1)*1000+[0,-32,82]).T
        m=np.zeros(len(t),'i')
        m[(abs(x)>70)&(z<176)&(z>99)]=1
        m[(y<-144)&(abs(x)<14)&(z<127)&(z>114)]=1
        m[(z<77+.55*abs(x)+np.sin(x*.57))&(z>45)&(y<-116)]=3
        m[(y<-157)&(((z-93-.042*abs(x))/7)**2+(x/23)**2<1)]=2
        d.polygons.foreach_set('material_index',m)
        d.update()
        ob=bpy.data.objects.new('安装师傅 | 眉骨、耳轮、下颌 · L3' if hero else '窑师 | 面颈 · L3',d)
        h.users_collection[0].objects.link(ob);ob.parent=h
        ob['credit']='Dan Ulrich | Blender Human Base Meshes | CC0 | cropped, proportioned and sculpted'
        print('Face',h.name,age,'verts',len(v), 'faces',len(t),flush=True)
