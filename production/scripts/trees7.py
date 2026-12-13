"""Courtyard and bank trees. Deterministic 3D fork, twig and leaf geometry.
All dimensions in metres. The two existing foreground frames of ginkgo and
willow and the water margins are intentionally separate from this pass.
"""
import bpy, numpy as np
from math import pi, sin, cos
from kit import mat,Geo

def _arr(g,key,n=1,dtype='i'):
    a=np.empty(len(g)*n,dtype);g.foreach_get(key,a)
    return a if n==1 else a.reshape(-1,n)

def _mesh(name,v,t,f,materials):
    d=bpy.data.meshes.new(name)
    for m in materials:d.materials.append(m)
    d.vertices.add(len(v));d.loops.add(t.size);d.polygons.add(len(t))
    d.vertices.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
    d.loops.foreach_set('vertex_index',np.ascontiguousarray(t,'i').ravel())
    d.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i'))
    d.polygons.foreach_set('material_index',np.ascontiguousarray(f,'i').ravel())
    d.update()
    return d

def _trim(o):
    # These six trees precede the far court in the V6 mesh. Check the
    # actual root rings before replacing them to guard against edits.
    d=o.data
    v=_arr(d.vertices,'co',3,'f')
    n=28+11*(15+4*26*6*4)+26*6*4
    for j,(x,y,h,_,_,_) in enumerate(_PLACEMENTS):
        if np.linalg.norm(v[j*n:j*n+7].mean(0)-(x,y,0))>.1:
            raise ValueError("The courtyard tree order changed. Check its root rings.")
    t=_arr(d.loop_triangles,'vertices',3)
    p=_arr(d.loop_triangles,'polygon_index')
    f=_arr(d.polygons,'material_index')[p]
    sm=_arr(d.polygons,'use_smooth',1,'?')[p]
    k=n*len(_PLACEMENTS)
    keep=t.min(axis=1)>=k
    o.data=_mesh('远庭 | 水杉与秋树',v[k:],t[keep]-k,f[keep],d.materials)
    o.data.polygons.foreach_set('use_smooth',sm[keep])
    if d.users==0:bpy.data.meshes.remove(d)

def _leaves(sc,name,r,base,az,elev,size,tone,palette):
    # Staggered, folded blades with an off-centre midrib; individual
    # upturn, roll and width. No alpha cutouts or camera-facing planes.
    n=len(base)
    dx,dy=np.cos(az),np.sin(az)
    stem=np.stack([dx*np.cos(elev),dy*np.cos(elev),np.sin(elev)],1)*size[:,None]
    across=np.stack([-dy,dx,r.uniform(-.74,.74,n)],1)*(size*r.uniform(.216,.365,n))[:,None]
    shoulder=base+stem*r.uniform(.34,.56,(n,1))
    shoulder[:,2]+=r.uniform(-.147,.115,n)*size
    v=np.stack([base,shoulder-across,base+stem,shoulder+across],1).reshape(-1,3)
    t=(np.arange(n,dtype='i')[:,None,None]*4+np.array([[[0,1,2],[0,2,3]]],'i')).reshape(-1,3)
    f=np.repeat(tone,2)
    o=bpy.data.objects.new(name,_mesh(name,v,t,f,palette))
    sc.collection.objects.link(o)
    return o

# Root, height, palette, sprays per growing tip, leaves per spray.
_PLACEMENTS=[(-82,-63,22,0,17,18),(-89,-64,16.91,1,10,13),
             (-73,-62,14.31,1,8,12),(-48,-63,12.4,2,9,12),
             (-22,-62,15.5,0,11,14),(34,-61,16,2,8,12)]

def _tree(sc,j,x,y,h,c,n,m):
    r=np.random.default_rng(77201+j)
    u=r.uniform
    g=Geo()
    bark=bpy.data.materials['江南 | 苍皮']
    parent=np.array([x,y,0.])
    name=('庭樟','乌桕','秋杏')[c]+' · '+str(j+1)
    palette=[mat('疏影 | '+col,col,9,.73) for col in (
        '1c2823 27392b 3f512e 606c37 899043 b6a752 dcb657',
        '1c2e2c 233c35 364836 4d6346 7b874d a09747 c59142',
        '63321e 864521 a45f21 c78722 e4a833 f3c54b ffd970')[c].split()]
    def xy(az,length,dz):return np.array([cos(az)*length,sin(az)*length,dz])
    # Slightly leaning central leader, open lower tiers and smaller
    # sunward forks near the crown. Dissimilar twig angles break symmetry.
    rot=u(0,6.28)
    trunk=[parent+h*xy(rot+1.1*t,.053*t+.014*sin(8*t),t)
           for t in [0,*np.linspace(.251,.845,12),.92]]
    g.tube(trunk,[h*.038]+[h*(.027-.023*float(t)) for t in np.linspace(0,1,13)],bark,10)
    tips=[];shade=[]
    for i in range(12):
        z=i/11
        az=i*2.39996+rot+u(-.36,.36)
        reach=h*u(.196,.303)*(1-.68*z**2)*(.71 if c==2 else 1.)
        a=trunk[i+1]
        lift=h*u(.107,.155)*(1.28 if c==2 else 1.)
        b=a+xy(az+u(-.37,.37),.42*reach,lift*.59)
        k=b+xy(az+u(-.34,.34),.33*reach,lift*.19)
        end=k+xy(az,.25*reach,lift*.22)
        rad=h*(.015-.009*z)
        g.tube([a,b,k,end],[rad,rad*.66,rad*.385,rad*.12],bark,7)
        for q in range(7):
            v=q/6
            out=az+(-1 if q%2 else 1)*(1.47-v+u(-.49,.35))
            a=b+(k-b)*v*2 if v<.5 else k+(end-k)*(v-.5)*2
            w=h*u(.067,.14)*(1-.36*z)
            b2=a+xy(out,.65*w,w*u(.16,.72))
            e=b2+xy(out+u(-.45,.45),.35*w,w*u(.12,.51))
            g.tube([a,b2,e],[rad*.257,rad*.154,rad*.038],bark,5)
            light=u(-.95,.8)+.45*z
            for t in range(4):
                a2=b2+(.324*t)*(e-b2)
                theta=out+(-1 if t%2 else 1)*u(.16,1.81)
                tip=a2+xy(theta,u(.028,.072)*h,u(-.017,.054)*h)
                g.tube([a2,(a2+tip)*.5+xy(theta+.89,h*.009,-h*.011),tip],
                       [h*.00164,h*.001,h*.00046],bark,4)
                tips.append(tip);shade.append(light+u(-.42,.42))
    tips=np.repeat(np.array(tips),n,axis=0);ns=len(tips)
    az=u(0,pi*2,ns)
    scale=h*u(.025,.075,ns)
    pitch=u(-.46,.93,ns)
    shoot=np.stack([np.cos(az)*np.cos(pitch),np.sin(az)*np.cos(pitch),np.sin(pitch)],1)*scale[:,None]
    for p,d in zip(tips,shoot):
        g.tube([p,p+d],[h*.00078,h*.00023],bark,3)
    g.build('疏影 | '+name+' · 细枝')
    s=np.tile(np.linspace(.29,1,m),ns)
    base=np.repeat(tips,m,axis=0)+np.repeat(shoot,m,axis=0)*s[:,None]
    azimuth=np.repeat(az,m)+np.where(np.arange(ns*m)%2,1.,-1.)*u(.29,1.62,ns*m)
    elev=u(-.62,.88,ns*m)+np.repeat(pitch,m)*.49
    size=u(.137,.343,ns*m)*(h/19)**.55
    tone=2.25+np.repeat(np.repeat(shade,n)+pitch*1.15+u(-.69,.71,ns),m)+r.normal(0,.75,ns*m)+s*.48
    _leaves(sc,'疏影 | '+name+' · 叶簇',r,base,azimuth,elev,size,
            np.clip(np.rint(tone),0,6).astype('i'),palette)

def _sprays(sc,o,idx,budget):
    # Split large existing blades on the nearer bank and along the
    # cloister without expanding the silhouette across the water.
    r=np.random.default_rng(408+budget+idx)
    d=o.data
    v=_arr(d.vertices,'co',3,'f')
    t=_arr(d.loop_triangles,'vertices',3)
    p=_arr(d.loop_triangles,'polygon_index')
    f=_arr(d.polygons,'material_index')[p]
    leaf=np.array([m.name.startswith('江南 | 枝叶') for m in d.materials])
    z=t[:-1,0]
    ok=leaf[f[:-1]]&(t[1:,0]==z)&(t[:-1,1]==z+1)&(t[:-1,2]==z+2)&(t[1:,1]==z+2)&(t[1:,2]==z+3)
    a=np.nonzero(ok)[0]; ids=z[a,None]+np.arange(4)
    xyz=v[ids];length=np.linalg.norm(xyz[:,2]-xyz[:,0],axis=1)
    x,y,h=xyz[:,0].T
    allowed=(h>1.06)&(length>.26)
    if idx==3:allowed&=(np.abs(x)<120)&(y>-135)&(y<112)
    else:allowed&=(np.abs(x+45)<149)&(y>10)&(y<183)
    sel=np.nonzero(allowed)[0]
    if not len(sel):return
    # Spend the triangle budget first on the coarsest patches.
    sel=sel[np.argsort(-length[sel])[:budget//4]]
    old=xyz[sel]
    mid=old.mean(axis=1)
    size=np.minimum(.265/length[sel],.63)
    v[ids[sel]]=mid[:,None,:]+(old-mid[:,None,:])*size[:,None,None]
    d.vertices.foreach_set('co',v.ravel());d.update()
    count=min(7,budget//len(sel))
    m=len(sel)*count
    radius=np.repeat(np.minimum(.28,length[sel]*.26),count)
    axis=np.repeat(old[:,2]-old[:,0],count,axis=0)
    base=np.repeat(mid,count,axis=0)+axis*r.uniform(-.225,.225,(m,1))
    az=np.arctan2(axis[:,1],axis[:,0])+r.uniform(-2.2,2.2,m)
    _leaves(sc,'碎叶 | '+o.name,r,base,az,r.uniform(-.8,.95,m),
            radius*r.uniform(.78,1.42,m),np.repeat(f[a[sel]],count),d.materials)

def _clumps(sc,o,idx,budget):
    # A distant stand-in crown is a closed double ring of 5/6 corners.
    # Near the lens it reads as a solid polyhedron. Recess its core and
    # grow fine tufts on irregular, overlapping shells of the same span.
    r=np.random.default_rng(779+idx+budget)
    d=o.data
    v=_arr(d.vertices,'co',3,'f')
    t=_arr(d.loop_triangles,'vertices',3)
    p=_arr(d.loop_triangles,'polygon_index')
    f=_arr(d.polygons,'material_index')[p]
    leaf=np.array([m.name.startswith('江南 | 枝叶') for m in d.materials])
    i=t[:,0]
    cand=np.nonzero(leaf[f]&(t[:,1]==i+2)&(t[:,2]==i+1))[0]
    cand=cand[cand<len(t)-24]
    cores=[];colors=[];radii=[]
    for n in (5,6):
        z=i[cand]
        ok=(t[cand+n-1]==np.stack([z,z+1,z+n],1)).all(axis=1)&(t[cand+1,0]==z)
        a=cand[ok]
        ids=i[a,None]+np.arange(2+2*n)
        xyz=v[ids]
        center=xyz.mean(1)
        x,y,h=center.T
        if idx==3:visible=(y<-47)&(y>-161)&(x>-114)&(x<24)&(h>3.7)
        else:visible=(y>56)&(y<159)&(x>-174)&(x<22)&(h>4)
        if not visible.any():continue
        ids=ids[visible];center=center[visible];xyz=xyz[visible]
        cores.append(center)
        radii.append(np.ptp(xyz,axis=1)*.55)
        colors.append(f[a[visible]])
        v[ids]=center[:,None,:]+.297*(xyz-center[:,None,:])
    if not cores:return
    d.vertices.foreach_set('co',v.ravel());d.update()
    center=np.concatenate(cores);rad=np.concatenate(radii)
    importance=np.sum(rad**2,axis=1)*(.21+np.maximum(center[:,2]-4.,0.)**.68)
    count=np.floor(budget/6*(importance/importance.sum())).astype('i')
    rr=np.repeat(rad,count,axis=0)
    points=np.repeat(center,count,axis=0)
    n=len(rr)
    if n==0:return
    axis=r.normal(size=(n,3))
    axis/=np.linalg.norm(axis,axis=1)[:,None]
    seed=points+rr*axis*r.uniform(.42,1.01,(n,1))
    yaw=np.arctan2(axis[:,1],axis[:,0])
    az=np.repeat(yaw,6)+r.uniform(-1.94,1.94,6*n)
    base=np.repeat(seed,6,axis=0)+r.uniform(-.094,.094,(6*n,3))
    size=np.repeat(np.clip(rr.mean(1)*.32,.16,.384),6)*r.uniform(.6,1.15,6*n)
    tone=np.repeat(np.concatenate(colors),count*6)
    _leaves(sc,'碎叶 | 剪影 · '+o.name,r,base,az,r.uniform(-.79,1.05,len(base)),size,tone,d.materials)

def enhance(sc,idx):
    idx=int(idx)
    if idx not in (3,5) or sc.get('grove7'):return
    bpy.context.window.scene=sc
    def tris():return sum(len(o.data.loop_triangles) for o in sc.objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('庭松','松风','堤树','遗址公园 | 水边树影','疏影','碎叶')))
    start=tris()
    if idx==3:
        _trim(sc.objects['松风 | 庭荫与水杉'])
        for j,tree in enumerate(_PLACEMENTS):_tree(sc,j,*tree)
    budgets=({'庭松 | 南':15000,'松风 | 两庑':62000,'松风 | 庭荫与水杉':26000} if idx==3 else
             {'松风 | 庭荫与水杉':100000,'遗址公园 | 水边树影':130000,'堤树 | 南':38000,'堤树 | 北':19000,'松风 | 两庑':21000})
    shells=({'松风 | 两庑':48000} if idx==3 else {'遗址公园 | 水边树影':152000,'堤树 | 南':36000})
    for o in list(sc.objects):
        name=o.name.split('.')[0]
        if name in shells:_clumps(sc,o,idx,shells[name])
        if name in budgets:_sprays(sc,o,idx,budgets[name])
    sc['grove7']=tris()-start
    print('GROVE7',sc.name,'triangle delta',sc['grove7'],flush=True)
