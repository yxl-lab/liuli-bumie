"""Version 8. Botanic detail on the two banks, in the courtyard and over the day crane.
Preserve the surveyed-within-the-set root rings of existing trees. Rebuild the
willow skirts from branch endpoints. All units metres. No billboards or sprites.
"""
import numpy as np

def _unit(v):
    return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))

def _link(sc,model,label,v,pattern,tones,palette):
    from trees7 import _mesh
    import bpy
    n,w,_=v.shape
    tri=(np.arange(n,dtype='i')[:,None,None]*w+np.asarray(pattern,'i')[None]).reshape(-1,3)
    data=_mesh(label,v.reshape(-1,3),tri,np.repeat(tones,len(pattern)),palette)
    o=bpy.data.objects.new(label,data)
    sc.collection.objects.link(o)
    o.parent=model.parent
    o.matrix_parent_inverse=model.matrix_parent_inverse.copy()
    o.matrix_basis=model.matrix_basis.copy()
    return o

def _spray(sc,model,label,r,base,az,pitch,L,W,tone,colors):
    # Alternating lanceolates with a raised fold at the mid-vein.
    n=len(base)
    direction=np.stack([np.cos(az)*np.cos(pitch),np.sin(az)*np.cos(pitch),np.sin(pitch)],1)
    tangent=np.stack([-np.sin(az),np.cos(az),r.uniform(-.72,.72,n)],1)
    cross=_unit(np.cross(tangent,direction))
    wide=np.cross(direction,cross)*W[:,None]
    shoulder=base+direction*(L*r.uniform(.31,.49,n))[:,None]+cross*(L*r.uniform(.034,.145,n))[:,None]
    v=np.stack([base,shoulder-wide,base+direction*L[:,None],shoulder+wide],1)
    return _link(sc,model,label,v,[[0,1,2],[0,2,3]],tone,colors)

def _willow(sc,obj):
    # Each trunk has ten upper limbs. Extract the last six-vertex ring
    # on every limb and attach a crown rather than a closed polyhedron.
    import bpy
    from kit import mat
    from trees7 import _arr,_mesh
    d=obj.data
    v=_arr(d.vertices,'co',3,'f')
    t=_arr(d.loop_triangles,'vertices',3)
    mid=_arr(d.polygons,'material_index')[_arr(d.loop_triangles,'polygon_index')]
    woody=np.array([m.name.startswith('江南 | 苍皮') for m in d.materials])[mid]
    start=t[np.flatnonzero(np.diff(np.r_[0,woody.astype('i')])>0),0].copy()
    if len(start)!=120:raise ValueError('Willow branch topology changed')
    start[::10]+=32
    tips=v[start[:,None]+np.arange(12,18)].mean(axis=1)
    prev=v[start[:,None]+np.arange(6,12)].mean(axis=1)
    assert np.all(tips[:,2]>2.)
    keep,indices=np.unique(t[woody].ravel(),return_inverse=True)
    obj.data=_mesh('秦淮 | 老柳与十枝分杈',v[keep],indices.reshape(-1,3),mid[woody],d.materials)
    obj.data.polygons.foreach_set('use_smooth',np.ones(woody.sum(),dtype='?'))
    if d.users==0:bpy.data.meshes.remove(d)
    colors=[mat('垂杨 | 叶色 '+c,c,9,.73) for c in '172923 213831 304531 3c5835 5d713e 78884a a9ad63'.split()]
    bark=[mat('垂杨 | 新枝','453b2b',2,.82)]
    r=np.random.default_rng(83421)
    u=r.uniform
    # The outer boughs arch first. Gravity then draws each whip into
    # individual tendrils. Siblings follow the same breeze at the tips.
    angle=np.arctan2(*(tips-prev)[:,1::-1].T)
    primary=u(-1.05,1.05,len(tips))+angle
    phase=u(0,2*np.pi,len(tips))
    dense=tips[:,0]<1.
    ns=np.where(dense,34,13)
    take=np.repeat(np.arange(len(tips)),ns)
    n=len(take)
    pos=tips[take]
    theta=primary[take]+u(-2.73,2.73,n)
    dx,dy=np.cos(theta),np.sin(theta)
    radial=np.stack([dx,dy,np.zeros(n)],1)
    side=np.stack([-dy,dx,np.zeros(n)],1)
    height=u(.24,1.27,n)+.17*np.sin(theta*1.9+phase[take])
    length=u(.44,1.92,n)
    drop=(pos[:,2]+.32)*np.where(r.random(n)<.31,u(.088,.46,n),u(.41,.988,n))
    turn=u(-.47,.47,n)
    def axis(x):
        run=length[:,None]*(1-np.exp(-6.8*x))+.23*x
        sway=.157*np.sin(x*5.8+phase[take,None])*x+turn[:,None]*x*x
        z=height[:,None]*(1.-np.exp(-11.*x))-drop[:,None]*np.power(x,1.23)
        q=pos[:,None,:]+run[:,:,None]*radial[:,None,:]+sway[:,:,None]*side[:,None,:]
        q[:,:,2]+=z
        return q
    steps=np.array([0.,.044,.121,.205,.33,.5,.68,.85,1.])[None,:]
    strand=axis(steps)
    direct=_unit(np.gradient(strand,axis=1))
    wing=_unit(np.cross(direct,side[:,None,:]))
    radius=np.array([.025,.018,.013,.011,.009,.007,.006,.005,.002])[None,:,None]
    rings=[strand+radius*(wing*np.cos(a)+np.cross(wing,direct)*np.sin(a))
           for a in np.arange(3)*2*np.pi/3]
    stripe=np.stack(rings,2).reshape(n,-1,3)
    faces=[]
    for j in range(8):
        for i in range(3):
            a=j*3+i;b=j*3+(i+1)%3
            faces.extend([[a,b,a+3],[b,b+3,a+3]])
    _link(sc,obj,'秦淮 | 垂柳 · 弧枝',stripe,faces,np.zeros(n,'i'),bark)
    # 52 narrow blades on each whip. The upper nodes are denser and spread
    # sideways to shade the junction at the crown. Tips become paler.
    count=52
    xp=(np.arange(count)[None,:]+u(.05,.95,(n,count)))/count
    root=axis(xp**1.36).reshape(-1,3)
    m=len(root)
    azimuth=(theta[:,None]+np.arange(count)[None,:]*2.39996).ravel()+u(-.44,.44,m)
    pitch=u(-1.46,-.56,m)+.72*np.exp(-xp.ravel()*4.2)
    size=u(.155,.43,m)*(1-.24*xp.ravel()**2)
    tone=(np.repeat(u(1.22,4.68,n),count)+r.normal(0,.67,m)+.39*np.sin(azimuth)
          +.91*np.exp(-xp.ravel()*4.6))
    _spray(sc,obj,'秦淮 | 垂柳 · 窄叶',r,root,azimuth,pitch,size,size*u(.067,.143,m),
           np.rint(tone).clip(0,6).astype('i'),colors)
    # A second generation grows out of the same bent shoots.
    sub=18
    x=u(.07,.27,(n,sub))
    anchor=axis(x).reshape(-1,3)
    a=np.repeat(theta,sub)+u(-2.25,2.25,len(anchor))
    k=3
    root=np.repeat(anchor,k,axis=0)
    m=len(root)
    size=u(.168,.357,m)
    tone=np.repeat(u(1.8,4.6,len(anchor)),k)+r.normal(.27,.82,m)
    _spray(sc,obj,'秦淮 | 垂柳 · 春梢',r,root,np.repeat(a,k)+u(-1.3,1.3,m),
           u(-1.29,.7,m),size,size*u(.125,.201,m),np.rint(tone).clip(0,6).astype('i'),colors)
    return n*106

def _fans(sc,o):
    # Pair additional curled ginkgo blades at the same petioles. Keep
    # the frame edge open for the birds when the crane clears the roof.
    from trees7 import _arr
    d=o.data
    v=_arr(d.vertices,'co',3,'f')
    t=_arr(d.loop_triangles,'vertices',3)
    mid=_arr(d.polygons,'material_index')[_arr(d.loop_triangles,'polygon_index')]
    isleaf=np.array([m.name.startswith('南院 | 银杏 · 叶扇') for m in d.materials])[mid]
    st=t[isleaf][::10,0]
    assert len(st)==6048
    r=np.random.default_rng(936)
    u=r.uniform
    # Reduce angular profile and shift the central notch inwards.
    coords=v[st[:,None]+np.arange(12)]
    pet=coords[:,0]
    orig=coords[:,7]-pet
    middle=_unit(orig)
    wide=_unit(coords[:,11]-coords[:,3])
    blade=coords.copy()
    blade[:,1:,:]=pet[:,None,:]+(coords[:,1:,:]-pet[:,None,:])*.88
    blade[:,7,:]-=middle*.008
    v[st[:,None]+np.arange(12)]=blade
    d.vertices.foreach_set('co',v.ravel());d.update()
    n=len(pet)
    D=_unit(middle+wide*r.choice([-1.,1.],(n,1))*u(.51,1.92,(n,1))+u(-.29,.29,(n,3)))
    N=_unit(np.cross(D,wide))
    W=np.cross(N,D)
    size=u(.055,.161,(n,1))
    edge=[pet,pet+size*(D*.26-W*.023)]
    for x in (-1.,-.79,-.47,-.18,0.,.18,.39,.78,1.):
        edge.append(pet+size*(D*(1.03-.37*x*x-.142*(x==0))+W*x*.563+N*(.145*x*x+.045*np.cos(x*13.))))
    edge.append(pet+size*(D*.26+W*.023))
    faces=[[0,1,11],[1,10,11]]+[[1,i,i+1] for i in range(2,10)]
    _link(sc,o,'南院 | 银杏 · 次生扇叶',np.stack(edge,1),faces,r.choice(np.unique(mid[isleaf]),n),d.materials)
    return n

def _infills(sc,obj,count,modern):
    from trees7 import _arr
    d=obj.data
    v=_arr(d.vertices,'co',3,'f')
    t=_arr(d.loop_triangles,'vertices',3)
    mid=_arr(d.polygons,'material_index')[_arr(d.loop_triangles,'polygon_index')]
    leaf=np.array([m.name.startswith('江南 | 枝叶') for m in d.materials])[mid]
    j=t[:-1,0]
    ids=np.nonzero(leaf[:-1]&(t[1:,0]==j)&(t[:-1,1]==j+1)&(t[:-1,2]==j+2)&(t[1:,1]==j+2)&(t[1:,2]==j+3))[0]
    x,y,h=v[j[ids]].T
    width=np.linalg.norm(v[j[ids]+2]-v[j[ids]],axis=1)
    if modern:sel=(x>-146)&(x<48)&(y>35)&(y<131)&(h>4.6)
    else:sel=(x>-117)&(x<46)&(y<-24)&(y>-168)&(h>2.)
    if not np.any(sel):return 0
    r=np.random.default_rng(261+count)
    eligible=ids[sel]
    # Replace coarsest silhouette blades by sprays with short folded tips.
    rank=(width[sel]+.084)**.7*(h[sel]+2.)**.38
    winner=r.choice(eligible,size=min(len(eligible),count//6),replace=False,p=rank/rank.sum())
    group=j[winner,None]+np.arange(4)
    orig=v[group]
    axis=orig[:,2]-orig[:,0]
    length=np.linalg.norm(axis,axis=1)
    center=orig.mean(1)
    v[group]=center[:,None,:]+(orig-center[:,None,:])*np.clip(.198/length,.15,1.)[:,None,None]
    d.vertices.foreach_set('co',v.ravel());d.update()
    n=len(group)*6
    base=np.repeat(center,6,0)+np.repeat(axis,6,0)*r.uniform(-.235,.235,(n,1))
    size=np.repeat(np.clip(length*.38,.107,.26),6)*r.uniform(.77,1.34,n)
    az=np.repeat(np.arctan2(axis[:,1],axis[:,0]),6)+r.uniform(-2.5,2.5,n)
    _spray(sc,obj,'疏光 | '+obj.name,r,base,az,r.uniform(-1.04,.94,n),size,
           size*r.uniform(.152,.279,n),np.repeat(mid[winner],6),d.materials)
    return n

def enhance(sc):
    import bpy
    idx=int(sc.name[:2])
    if idx not in (3,5) or sc.get('canopy8'):return
    bpy.context.window.scene=sc
    def tris():return sum(len(o.data.loop_triangles) for o in sc.objects if o.type=='MESH' and not o.hide_render)
    old=tris()
    leaves=0
    for obj in list(sc.objects):
        if obj.type!='MESH' or obj.hide_render:continue
        name=obj.name.split('.')[0]
        if name=='临河 | 绛柳垂丝':leaves+=_willow(sc,obj)
        if idx==3 and name=='南院 | 银杏 · 叶扇':leaves+=_fans(sc,obj)
        if idx==3 and name=='松风 | 两庑':leaves+=_infills(sc,obj,54600,False)
        if idx==3 and name=='庭松 | 南':leaves+=_infills(sc,obj,25600,False)
        if idx==5 and name=='遗址公园 | 水边树影':leaves+=_infills(sc,obj,96720,True)
    sc['canopy8']=tris()-old
    print('CANOPY8',idx,'triangle delta',sc['canopy8'],'leaves made',leaves,flush=True)

def apply_shader(s):
    """Patch only the canopy family. Keep terrain and distant ridge lighting intact."""
    motion='if(k==9)p.xy+=.031*saturate(p.z*.25)*float2(sin(t*1.62+p.x*.8+p.y),cos(t*2+p.z));'
    block=r'''if(k==9 && p.z>.1 && dot(p.xy,p.xy)<122500.f){
     // A slow gust over adjacent branches with smaller secondary motion
     // along each hanging shoot. The projected phase follows the branch.
     float wind8=.094*p.y+.41*p.x+.11*p.z;
     float flex8=.5+.5*sin(.61*t+wind8);
     float2 broad8=float2(sin(1.19*t+wind8),cos(t*.91+wind8*.88));
     float2 local8=float2(cos(1.79*t+p.z*1.42+p.x),sin(t*1.98+p.y+.57*p.z));
     float bank8=smoothstep(109.f,117.f,p.y)*(1.-smoothstep(133.f,140.f,p.y))*(1.-smoothstep(3.f,8.5f,p.z));
     p.xy+=saturate(p.z*1.8)*((.016+.038*bank8)*broad8+(.007+.016*flex8)*local8);
 }'''
    a=s.index('}else if(k==9){float branch6')
    b=s.index('if(sc>=3 && k==13 && dist>1.6)',a)
    tex=r'''}else if(k==9){
    float leafTone8=fbm(v.local.xy*.72+v.local.z*float2(.51,.34));
    float mottled8=noise((v.local.xy+v.local.z*float2(.25,.36))*3.18);
    float patch8=smoothstep(.22f,.78f,leafTone8*.75+mottled8*.25);
    al*=.65+.42*patch8+.24*mottled8;
    al*=mix(float3(.69,.83,.98),float3(1.15,1.11,.81),patch8);
    rough=mix(.54,.8,mottled8);
 }
 '''
    s=s[:a]+tex+s[b:]
    a=s.index('if(k==9 && dist<235.){')
    b=s.index('if(night>0 && sc==3 && p.y>125.',a)
    lit=r'''if(k==9 && dist<235. && p.z>.08){
      float2 x8=v.local.xy+v.local.z*float2(.274,-.57);
      float bush8=fbm(x8*.42);
      float beam8=smoothstep(.20f,.76f,bush8*.74+.26*noise(x8*2.7));
      float fres8=pow(1.-saturate(dot(N,E)),2.23f);
      float under8=saturate(-dot(N,L));
      float reg8=saturate(dot(-E,L)*.63+.37);
      float rise8=smoothstep(1.f,11.f,p.z);
      float gap8=(.29+.71*beam8)*(.76+.24*rise8);
      float golden8=smoothstep(.84f,1.31f,base.r/(.001+base.g));
      // Transmitted daylight is strongest on turned leaves, in small
      // connected openings that carry through the whole crown.
      float translucent8=.112+.52*under8+.24*reg8+.46*fres8;
      float3 lamina8=mix(float3(.83,1.13,.56),float3(1.27,.89,.32),golden8);
      col*=mix(.79,1.06,gap8);
      col+=base*(1.-night)*(float3(.124,.153,.107)+lamina8*gap8*translucent8*(.67+.75*occ));
      col+=(1.-night)*gap8*fres8*float3(.015,.019,.023);
      if(night>0.){
         // The bank gets a cool grazing sky and a narrow warm transmitted
         // edge nearest the pools of light under the eaves.
         float crown8=smoothstep(.5f,8.f,p.z);
         float cool8=gap8*(.19+.54*crown8+.73*fres8);
         col+=night*(base*float3(.095,.27,.48)+float3(.0013,.0031,.0054))*cool8;
         if(p.y>90.f && p.y<144.f){
            float step8=sc==3?17.:8.;
            float xx8=round(p.x/step8)*step8;
            float yy8=155.-.094*xx8+.00019*xx8*xx8+6.*sin(xx8/74.)-35.35-3.*sin(xx8/48.)-2.*cos(xx8/27.);
            float3 dist8=float3(xx8,yy8,1.65)-p;
            float lamp8=3.6/(3.+dot(dist8,dist8));
            float gate8=sc==3?exp(-.113*abs(p.x+109.)-.133*abs(p.z-3.4)-.049*abs(p.y-124.)):0.;
            float edge8=(.19+.76*abs(dot(N,normalize(dist8)))+.74*fres8)*(.41+.59*beam8);
            col+=night*(gate8+.94*lamp8)*float3(1.,.45,.113)*(.026+base)*edge8;
         }
      }
    }
    '''
    assert motion in s
    return (s[:a]+lit+s[b:]).replace(motion,block)
