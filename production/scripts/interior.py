"""Museum, kiln and artisan. Units in metres, time in global film seconds."""
from math import *

def _ease(x):
    x=max(0.,min(x,1.))
    return x*x*(3-2*x)

def _track(t,seq):
    if t<=seq[0][0]:return seq[0][1:]
    if t>=seq[-1][0]:return seq[-1][1:]
    i=next(i for i in range(len(seq)-1) if seq[i+1][0]>=t)
    a,b,c,d=seq[max(0,i-1)],seq[i],seq[i+1],seq[min(i+2,len(seq)-1)]
    h=c[0]-b[0]
    f=(t-b[0])/h
    r=[]
    for j in range(1,len(b)):
        u=(c[j]-a[j])/(c[0]-a[0])*h
        v=(d[j]-b[j])/(d[0]-b[0])*h
        if (c[j]-b[j])*(b[j]-a[j])<0:u=0
        if (d[j]-c[j])*(c[j]-b[j])<0:v=0
        r.append((1-f*f*(3-2*f))*b[j]+(f*f*(3-2*f))*c[j]+f*(1-f)*((1-f)*u-f*v))
    return r

def carry(t):
    return _track(t,[(0,0,0,.98,0,0,0),(28.8,0,0,.98,0,0,0),(29.8,.008,-.018,1.048,-.032,.03,-.028),
                     (31.6,.044,-.102,1.238,-.14,.026,-.115),(32.8,.106,-.146,1.266,-.067,.008,-.048),
                     (35.1,.39,-.25,1.36,.08,-.045,.028)])

_M=( (0,-.48,-1.69,1.46, -.069,0,1.27,54),
     (3.5,-.29,-1.21,1.395,-.02,-.02,1.26,57),
     (6.9,-.053,-.793,1.31, .014,-.04,1.272,61),
     (10,.114,-.491,1.228,.049,-.05,1.276,65),
     (12.75,.105,-.264,1.256,.068,-.06,1.296,70),
     (15,.076,-.133,1.299,.067,-.07,1.302,73))
_K=( (15,-2.41,1.18,.645,-2.53,1.69,.694,43),
     (16.8,-2.26,.25,.817,-2.50,1.45,.677,39),
     (19.1,-1.88,-.72,1.08,-2.29,1.38,.72,36),
     (21.8,-1.546,-1.126,1.261,-1.426,.3,.907,37),
     (24.1,-1.084,-1.046,1.257,-.656,.05,.935,42),
     (26.7,-.547,-.776,1.136,-.046,.0,.991,47),
     (28.8,-.195,-.73,1.08,.009,-.015,.991,51),
     (30,.006,-.755,1.084,.011,-.049,1.075,53),
     (31.6,.136,-.792,1.203,.053,-.131,1.23,55),
     (32.8,.184,-.722,1.232,.108,-.169,1.26,56),
     (34,.299,-.555,1.29,.264,-.251,1.31,59),
     (35.1,.43,-.376,1.362,.429,-.309,1.366,61))
def camera(t):
    a=_track(t,_M if t<15 else _K)
    return tuple(a[:3]),tuple(a[3:6]),a[6]

# Dimensions follow the recorded size of object 79.2.789. The profile is a
# newly composed relief after the motif described by Nanjing Museum.
# All mould coordinates below are millimetres on the X / Z plane.
import numpy as np
from kit import *
_W, _H = 327., 235.
_SEAL = [
    ('沉碧底','214C49',.29), ('蜜黄','BF802F',.245), ('松绿','3D7961',.23),
    ('象牙白','DAC8A6',.26), ('铁赭','864127',.27), ('黑褐','563A27',.275),
    ('鹅黄','DCAB59',.225), ('浅缥绿','719478',.24), ('白象背光','B49B78',.29),
    ('漆黑','221B16',.16), ('冷玉白','F3E4C9',.19), ('深绿','143D39',.27)]
_LIGHTS = {
   1:[('展柜·斜上冷光',(-.32,-.25,1.84),(.72,.86,1),11,.19),
      ('展柜·柔光',(.5,-.45,1.45),(.73,.9,1),5,.14),
      ('展柜·琥珀缘光',(.14,.12,1.67),(1,.64,.3),6,.085)],
   2:[('窑口·余光',(-2.5,1.24,.60),(1,.24,.047),92,.32),
      ('窑火·内光',(-2.5,1.70,.80),(1,.40,.059),275,.4),
      ('案·斜天光',(1.8,-1.8,3.2),(.88,.93,1),230,1.15),
      ('案·窑火反照',(-1.6,-1.5,1.8),(1,.52,.21),64,.72)]}
# Ornaments: flame leaves and scrolling stems behind the elephant.
_STEMS = [
 [(-145,-78,2),(-122,-42,6),(-126,-14,6),(-138,10,5),(-130,31,4),(-112,27,4),(-115,14,4),(-124,15,5)],
 [(-126,-18,4),(-106,-1,6),(-108,32,6),(-84,44,5),(-79,68,4),(-99,81,4),(-115,70,4),(-108,57,5),(-100,63,5)],
 [(-145,46,2),(-125,49,5),(-112,59,3)],
 [(-91,42,2),(-66,56,6),(-69,85,5),(-82,98,2)],
 [(29,99,4),(35,76,6),(65,66,6),(89,84,5),(77,98,4),(63,93,4),(65,82,4),(73,83,5)],
 [(69,67,3),(91,56,6),(116,72,5),(139,68,5),(142,48,4),(125,40,4),(114,53,4),(127,56,4)],
 [(142,-77,3),(115,-68,5),(93,-82,5),(94,-96,4),(106,-97,4),(106,-87,5)],
 [(89,-70,2),(106,-58,5),(130,-58,6),(143,-36,5),(142,-23,2)],
 [(-22,-41,4),(-4,-63,5),(-8,-86,5),(-27,-88,4),(-32,-74,4),(-22,-71,4),(-20,-78,4)],
 [(-103,-61,2),(-114,-83,4),(-130,-93,6),(-142,-84,4),(-134,-77,4)]]

def _strand(pts,n=6):
    """Interpolating spline for hand drawn centre lines and radii."""
    A=np.array([pts[0]]+list(pts)+[pts[-1]],dtype=float)
    f=np.arange(n).reshape((1,n,1))/n
    a,b,c,d=[A[i:i+len(pts)-1,None] for i in range(4)]
    seq=b+.5*f*((c-a)+f*((2*a-5*b+4*c-d)+f*(-a+3*b-3*c+d)))
    return np.vstack((seq.reshape(-1,len(pts[0])),pts[-1]))

def _blur(a,r=1):
    for _ in range(r):
        x=np.pad(a,((1,1),(1,1)),mode='edge')
        a=(x[1:-1,1:-1]*4+x[2:,1:-1]+x[:-2,1:-1]+x[1:-1,2:]+x[1:-1,:-2])*.125
    return a

def _cast(name,verts,quads,mats,indices,smooth=True,parent=None):
    """Lattice quads in Blender without per-vertex API overhead."""
    obj=bpy.data.meshes.new(name)
    obj.vertices.add(len(verts))
    obj.vertices.foreach_set('co',np.asarray(verts,'f').ravel())
    obj.loops.add(len(quads)*4)
    obj.loops.foreach_set('vertex_index',np.asarray(quads,'i').ravel())
    obj.polygons.add(len(quads))
    obj.polygons.foreach_set('loop_start',np.arange(0,len(quads)*4,4,dtype='i'))
    for m in mats:obj.materials.append(m)
    obj.polygons.foreach_set('material_index',np.asarray(indices,'i').ravel())
    if smooth:obj.polygons.foreach_set('use_smooth',np.ones(len(quads),dtype=bool))
    obj.update(calc_edges=True)
    return link(bpy.data.objects.new(name,obj),parent)

def _anim(obj,t,xyz,rot=(0,0,0),scale=None):
    obj.location=xyz;obj.rotation_euler=rot
    for p in ['location','rotation_euler']:obj.keyframe_insert(data_path=p,frame=round(t*24)+1)
    if scale is not None:
        obj.scale=scale;obj.keyframe_insert(data_path='scale',frame=round(t*24)+1)

class _Mould:
    """Stamped relief tooling in mm. Raised carving remains editable geometry."""
    def __init__(self,N):
        self.N=N;self.Q=round(N*_H/_W)
        def knots(n,h,x0,r):
            a=np.linspace(-h/2,h/2,n+1)
            c=1+1.1*np.exp(-((a-x0)/r)**2)
            u=np.cumsum(c)-c[0]
            return np.interp(np.linspace(0,u[-1],n+1),u,a)
        self.x=knots(self.N,_W,67,31)
        self.z=knots(self.Q,_H,31,22)
        self.X,self.Z=np.meshgrid(self.x,self.z)
        self.height=np.zeros_like(self.X)
        self.col=np.zeros_like(self.X,dtype=np.int16)
    def _roi(self,x0,z0,x1,z1):
        i,j=np.searchsorted(self.x,(x0-1,x1+1))
        k,l=np.searchsorted(self.z,(z0-1,z1+1))
        return np.s_[k:l,i:j]
    def _layer(self,s,f,m,amt,start,ramp):
        take=(f>0)
        if not take.any():return
        f=np.maximum(f,0)
        q=amt*np.sqrt(f)
        curr=self.height[s]
        if start is None:curr+=q
        elif start==-1:curr-=q
        else:
            q+=start
            if ramp>0:
                q=np.maximum(q,curr)+np.maximum(ramp-np.abs(q-curr),0)**2/(4*ramp)
            else:q=np.maximum(q,curr)
            take&=q>curr+.045
            curr[take]=q[take]
        if m is not None:self.col[s][take]=m
    def oval(self,x,z,a,b,m,amt,start=None,rot=0,ramp=3):
        r=max(a,b)
        s=self._roi(x-r,z-r,x+r,z+r)
        X=self.X[s]-x;Z=self.Z[s]-z
        c=cos(rot);q=sin(rot)
        self._layer(s,1-((X*c+Z*q)/a)**2-((Z*c-X*q)/b)**2,m,amt,start,ramp)
    def line(self,P,m,amt,start=None,ramp=2,n=5):
        p=_strand(P,n);R=p[:,2].max()
        x0,z0,_=p.min(axis=0);x1,z1,_=p.max(axis=0)
        s=self._roi(x0-R,z0-R,x1+R,z1+R)
        u=self.X[s];v=self.Z[s];zz=np.zeros_like(u)
        for (x,z,r),(x2,z2,r2) in zip(p[:-1],p[1:]):
            a,b=x2-x,z2-z
            if a*a+b*b<1e-8:continue
            t=np.clip(((u-x)*a+(v-z)*b)/(a*a+b*b),0,1)
            score=1-((u-x-a*t)**2+(v-z-b*t)**2)/(np.maximum(.01,r+t*(r2-r)))**2
            np.maximum(zz,score,out=zz)
        self._layer(s,zz,m,amt,start,ramp)
    def strip(self,m,x,z,a,b,r,height):
        s=self._roi(x-a-r,z-b-r,x+a+r,z+b+r)
        u=abs(self.X[s]-x)-a;v=abs(self.Z[s]-z)-b
        d=(np.maximum(u,0)**2+np.maximum(v,0)**2)**.5+np.minimum(np.maximum(u,v),0)
        self._layer(s,1-(d/r)**2,m,height,0,0)

def _vessel(g,origin,sections,m,n=36,flutes=0,warp=0):
    """Revolved clay / metal profile. Sections = radius, height."""
    x,y,z=origin
    vertices=[];faces=[]
    for j,(r,h) in enumerate(sections):
        for i in range(n):
            q=tau*i/n
            b=r*(1+warp*sin(3*q+.2*h)+warp*.4*cos(7*q-.8)+flutes*cos(14*q))
            vertices.append((x+b*cos(q),y+b*sin(q),z+h+warp*b*sin(4*q)))
            if j:
                v=(j-1)*n+i;u=(j-1)*n+(i+1)%n;faces.append((v,u,u+n,v+n))
    g.poly(vertices,faces,m,True)

def _hand_track(t,side):
    # Leave the work surface clear until the hands enter. Stagger contact.
    t=t+(.11 if side==1 else -.10)
    x,y,z,angle=_track(t,[
       (15,.24,-.84,-.52,.32),(24.9,.24,-.84,-.52,.32),
       (26.1,.23,-.54,.071,.27),(26.75,.192,-.30,.126,.22),
       (27.3,.10,-.085,.108,.185),(27.87,.034,-.003,.022,.082),
       (28.45,0,0,0,0),(35,0,0,0,0)])
    return (side*x,-y,z+.044*_ease((28.58-t)/1.3)),(0,0,-side*angle)

def _release_track(t,side):
    d=t+(.65*(1-_ease((t+.97)/.93)) if side==1 else .025)
    x,y,z,angle,size=_track(d,[
       (-5,0,0,0,0,1),(-1,0,0,0,0,1),(-.835,.047,.001,-.004,-.01,1),
       (-.64,.069,-.056,-.016,-.18,1),(-.32,.008,-.104,-.034,-.18,1),
       (.10,.008,-.112,-.048,-.20,1),(.41,.047,-.188,-.135,-.24,1),
       (.8,.05,-.28,-.46,-.23,1),(1.2,.037,-.33,-.86,-.2,1),
       (1.75,.018,-.42,-1.5,-.13,1),(1.94,.014,-.45,-1.72,-.14,.0001)])
    # Once the tile is seated, pivot each arm down about its own shoulder.
    # For an anchored pivot P use translation P - R P.
    d=t+(.084 if side==1 else -.06)
    shift,drop,extra,theta=_track(d,[(-3,0,0,0,0),(-.86,0,0,0,0),(-.52,.031,-.012,.012,-.036),(-.15,.048,-.081,.0,-.133),(.2,.026,-.089,0,-.38),(.55,.009,-.103,0,-.74),(.97,0,-.090,-.01,-1.13),(1.76,-.017,-.086,.0,-1.44),(6,-.017,-.088,0,-1.39)])
    piv=Vector((side*.257,-.541,-.472));rot=Euler((theta,0,0));offset=piv-rot.to_matrix()@piv
    return (shift*side+offset.x,drop+offset.y,extra+offset.z),(theta,0,0),(1,1,1)

def _elephant(N=485,worn=False):
    """Earth, enamel and modeled relief. Silhouette, ear folds, harness,
    lotus seat, toes and scrolls are all part of one continuous surface."""
    a=_Mould(N);e=a.oval;L=a.line
    # Openwork Ming scrolls. Palmettes are cut in separate lobes, each
    # with one incised vein, on a common swelling, gilded stem.
    def vine(pts,c=2,h=11,edge=6):
        L(pts,c,h,0,3)
        L([(x+.4,z+.35,max(.3,r*.39)) for x,z,r in pts],None,1.85)
        L([(x+.72,z+.57,max(.22,r*.16)) for x,z,r in pts],edge,1.04)
    def fan(x,z,theta,size,c):
        def F(P):
            return [(x+size*(cos(theta)*u-sin(theta)*v),z+size*(sin(theta)*u+cos(theta)*v),r*size) for u,v,r in P]
        for pts in [[(-12,0,.63),(-1,5,4),(4,12,4.5),(2,16,2.6),(-2,16,.36)],
                    [(-11,0,1),(3,-4,5),(11,-8,5),(12,-12,3),(8,-14,.5)],
                    [(-12,0,1),(2,3,5.1),(11,6,6),(17,11,4),(15,15,.3)],
                    [(-13,0,1),(1,0,5),(12,1,6),(20,-1,3.5),(24,-6,.25)]]:
            L(F(pts),c,10,2,3)
            L(F([(u,v,.27*r) for u,v,r in pts]),None,1.37)
        L(F([(-15,-.5,.4),(0,0,1.6),(13,1,1.0),(20,-.94,.33)]),6 if c==1 else 7,1.63)
    for pts in _STEMS[:6]:
        vine(pts,2,10,7)
    for p in [[(-130,-53,2),(-145,-37,5),(-148,-8,4),(-142,16,2),(-154,47,5),(-151,78,6),(-123,97,4),(-104,84,3)],
             [(-154,85,1),(-146,98,3),(-121,105,4),(-92,102,3),(-74,87,2)],
             [(12,107,2),(30,101,4),(53,106,5),(82,103,4),(105,91,5),(134,89,4),(146,99,2)],
             [(138,82,2),(149,68,4),(155,41,5),(144,17,3),(146,-12,3),(152,-38,5),(139,-61,4),(106,-69,2)]]:
        vine(p,2,10,6)
    vine([(-133,-60,2),(-119,-32,4),(-126,-5,4),(-148,17,2)],1,11,6)
    vine([(81,64,2),(110,70,4),(136,59,3),(148,34,2)],1,10,6)
    for args in [(-125,92,3.18,.93,2),(-99,90,-2.75,.82,7),(-83,60,2.62,.85,2),
                (-132,55,2.13,.89,1),(-136,46,-.36,.92,1),(-119,-31,1.98,.97,1),
                (-147,-18,-1.11,.89,7),(-133,8,.71,.74,2),(-89,52,-2.94,.8,7),
                (48,88,-.92,.8,2),(92,90,-.2,.92,7),(135,89,2.75,.81,2),
                (105,72,-.7,1.04,1),(119,39,-.5,.84,7),(149,-26,-1.98,.83,2),
                (140,-69,-2.7,.87,7),(-108,28,2.37,.7,2)]:
        fan(*args)
    # Scrolling wave crests under the animal. Curled gold and jade foam
    # breaks the lower edge of the ground, following the lifted front foot.
    for j,(x,z,r,dir) in enumerate([(-138,-76,18,-1),(-101,-91,18,1),(-56,-95,14,-1),
             (-15,-86,21,-1),(13,-64,13,1),(45,-94,15,1),(87,-87,20,-1),(123,-69,20,1),(136,-90,14,-1)]):
        pts=[]
        c=(2,1,2,1,2,7,2,1,2)[j]
        for u in np.linspace(0,1,14):
            t=u*2.17*pi+1.3
            a0=r*(1.53-1.38*u)
            pts.append((x+dir*cos(t)*a0,z-.73*sin(t)*a0,(1.5+sin(2.34*u)*.39*r)*(1-.18*u)))
        L(pts,c,15,1,5)
        L([(xx-.35,zz-.7,rad*.58) for xx,zz,rad in pts],None,2.7)
        L([(xx+.3,zz+.76,rad*.17) for xx,zz,rad in pts],6 if c==1 else 7,1.13)
        for k in range(4,10):
            xx,zz,rad=pts[k]
            e(xx,zz+.75,rad*1.16,rad*1.2,c,12.6,1,0,1.7)
    for pts in [[(-149,-82,.6),(-110,-72,4),(-90,-78,4),(-72,-88,3),(-43,-88,3),(-16,-93,1)],
                [(-37,-105,.7),(1,-87,5),(33,-84,5),(72,-87,4),(102,-76,3),(127,-78,1)],
                [(-143,-102,.3),(-120,-106,4),(-92,-99,5),(-69,-98,3),(-54,-106,1)],
                [(11,-106,.5),(36,-98,3),(63,-106,4),(95,-102,4),(122,-92,1)]]:
        vine(pts,2,18,6)
    # Preserve the seat of each thumb on the freshly fired clay.
    for s in (-1,1):
        w=((a.X-137*s)/32)**2+((a.Z-21)/21)**2
        a.height-=np.maximum(a.height-8.,0.)*np.clip(2-w,0,1)
    # Single walking elephant. The back pair step behind the forelegs.
    for sx,tx,h,near in [(-55,-45,-81,0),(16,22,-76,0),(-77,-85,-80,1),(46,64,-82,1)]:
        m=3 if near else 8
        L([(sx,-15,22),(sx,-34,20),(.54*sx+.46*tx,-51,15.6),(tx-1,h+7,13.7)],m,22+9*near,4,5)
        e(tx+1,h+3.4,16.5,7.8,m,21+5*near,6,0,5)
        for j in (-1,0,1):
            e(tx+6.75*j+2.5,h+.2,3.89,4.93,8,1.2,None,-.065*j)
            e(tx+6.75*j+2.5,h-.4,3.21,4.43,10 if near else 3,2.4,None,-.055*j)
        for dz in [1.2,4.2]:L([(tx-11,h+10+dz,.3),(tx-1,h+9+dz,.8),(tx+10,h+9+dz,.4)],None,1.34,-1)
        for k in range(2):L([(tx-4,h+19+k*3,.24),(tx+1,h+18+k*3,.76),(tx+8,h+20+k*3,.17)],None,.8,-1)
    # Hip, belly, shoulder, throat and bowed head.
    e(-25,5,83,46,3,35,5,-.046,7)
    e(-72,2,36,44,3,34,3,.19,7)
    e(28,6,41,44,3,35,6,.12,8)
    e(63,16,39,43,3,36,8,.13,7)
    e(79,32,23,26,3,33,7,.18,7)
    L([(-89,31,5),(-105,12,4),(-112,-18,3.1),(-108,-41,2.7),(-112,-55,1.8)],3,11,8)
    L([(-111,-48,1),(-113,-58,4),(-109,-67,.5)],8,10,10)
    for j in [-1,0,1]:
        L([(-113.5,-54,.19),(-114+2*j,-59,.74),(-109+j,-65,.1)],None,1,-1)
    for x,z in [(-53,-24),(28,-19),(-94,-8)]:
        for i in range(3):
            L([(x+3*i,z+3,.18),(x-3+3*i,z-4,.63),(x-3+3*i,z-11,.13)],None,1.01,-1)
    # Trunk returns upwards in a tight scroll, ending in a flared opening.
    L([(88,31,14),(98,16,13),(101,-8,11),(104,-28,10),(110,-41,9),
       (124,-46,8.2),(134,-38,7.7),(130,-27,6.8),(122,-27,6),(120,-32,5.4)],3,23,9,4)
    for i in range(9):
        x=101+.68*i;z=-3-3.84*i
        L([(x-7,z+1,.33),(x-1,z,.83),(x+7,z+1.67,.23)],None,1.58,-1)
    for i in range(7):
        t=(-2.42+i*.39)
        def ring(k,r):return (122+k*cos(t),-32+k*sin(t),r)
        L([ring(9,.21),ring(13,.83),ring(19,.22)],None,1.22,-1)
    e(120.8,-32,3.5,2.2,8,1.3,None,-.19)
    e(121,-32,2.16,1.13,5,.87,-1,-.18)
    # Ivory tusk swept upwards. Its narrow ridge catches light.
    L([(72,4,3.4),(82,5,6),(93,-4,4.85),(110,-7,3.3),(122,-5,1.84),(131,1,.22)],8,5.62)
    L([(75,5,3.4),(82,6,5),(95,-3,4.22),(110,-6,3.2),(122,-4.1,1.75),(131,1.2,.17)],10,3.3)
    L([(76,1,.14),(82,-3,1.11),(89,-3,.17)],None,1.59,-1)
    # Ear has a raised hem which curls back over the temple.
    e(39,17,23,34,8,10,None,-.26)
    e(38,16,21,31,3,2.8,None,-.28)
    L([(52,33,.5),(49,43,2.5),(35,47,3.4),(21,37,3.5),(18,13,2.8),(25,-9,2.9),(43,-15,2),(54,3,1)],3,2.4)
    L([(47,27,.6),(48,35,2),(42,38,1.5),(38,36,.35)],8,1.8,-1)
    L([(48,21,.6),(52,34,2.4),(45,41,2.7),(37,38,.44)],10,1.9)
    for j in range(5):
        L([(22+2*j,32-j*9,.18),(34+1.6*j,32-j*7.6,1.07),(44+j,28-j*3,.17)],None,1.71,-1)
        L([(23+2*j,30-j*9,.14),(34+1.6*j,30-j*7.6,1.26),(44+j,27-j*3,.17)],None,1.12)
    # Brow, lower lid, dark brown iris and light point of glazed eye.
    L([(53,36,.4),(62,39,2.1),(74,38,2.1),(82,35,.3)],8,1.6)
    L([(56,32,.6),(64,35,1.3),(73,34,1.21),(77,31,.32)],5,1.1)
    e(67,31.5,7.5,4.15,10,1.8,None,.026)
    e(67.9,31.5,4.3,4.12,5,1.78)
    e(68.6,31.5,2.85,3.25,9,1.3)
    e(69.8,32.6,.38,.34,10,.27)
    L([(57,29,.15),(66,25.4,.58),(72,26,.61),(77,29,.32)],None,.89,-1)
    L([(58,33,.3),(66,36,.73),(71,35.5,.75),(77,32,.28)],None,.73,-1)
    L([(55,32,.45),(65,27,1.2),(74,28,.94),(79,31,.37)],8,1.3)
    for j in range(3):
        L([(78,49-4*j,.28),(86,47-4*j,.72),(91,43-4*j,.38)],None,1.0,-1)
    # Two fitted breast bands, jade bridges and hanging bells.
    def bell(x,z,s):
        e(x,z+2*s,1.4*s,1.7*s,6,1.2)
        L([(x,z+1,.74*s),(x-.27*s,z-4*s,2.7*s),(x,z-6*s,1.95*s)],1,3.25)
        e(x-.21*s,z-4*s,1.65*s,2.17*s,6,1.5)
    for pts in [[(-101,9,.8),(-92,12,3.6),(-75,17,4.16),(-54,25,3.33)],
                [(-2,24,3.8),(8,18,4),(17,11,4),(24,7,1)],
                [(25,-7,2.2),(43,-22,3.9),(62,-20,3.7),(77,-9,2.57)]]:
        L(pts,1,3.19)
        L([(x,z,.47*r) for x,z,r in pts],2,.87)
        for x,z,r in _strand(pts,3)[1::2]:
            e(x,z,1.61,1.84,6,1.47)
    for x,z in [(-93,6),(-80,10),(12,8),(40,-25),(55,-26),(68,-21)]:bell(x,z,1.07)
    # Squared saddle cloth: the ground and the lifted piping share a
    # shallow catenary with the animal's rib cage.
    X,Z=a.X,a.Z
    x0=-26
    u=(X-x0)/33.
    lo=-14+5*u**2
    hi=36+10*u**2
    w=33.5+2.8*np.cos((Z+13)*.082)
    f=np.minimum(np.minimum(Z-lo,hi-Z),w-abs(X-x0))
    a.height+=4.75*np.sqrt(np.clip((f+3)/8,0,1))
    a.col[f>-1.7]=1
    a.col[f>1.1]=2
    a.col[f>3.7]=0
    for i in [0.,4.14]:
        a.height+=1.95*np.sqrt(np.clip(1-((f-i)/1.72)**2,0,1))
    for i in (-2,-1,0,1,2):
        x=x0+i*13
        bell(x,-16+i*i*.84,.94 if i else 1.19)
    for d in (-1,1):
        def side(pts,c,amt):
            L([(x0+x*d,z,r) for x,z,r in pts],c,amt)
        side([(1,-8,.43),(13,-6,1.4),(22,1,1.89),(26,1,1.76),(26,-3,1.55),(23,-3,.74)],7,2)
        side([(12,-5,.62),(16,1,1.83),(15,5,1.83),(12,4,.73)],2,1.84)
        side([(20,24,.2),(27,21,1.8),(23,18,1.9),(22,20,.72)],7,2.36)
        side([(24,20,.4),(28,26,1.43),(27,31,1.75),(23,32,1.66),(21,29,.6)],2,1.98)
        side([(9,30,.3),(14,34,1.52),(21,32,1.12)],7,1.49)
        e(x0+d*29,-6,2.49,2.75,6,2.1)
    L([(-32,-8,.33),(-24,-3,1.48),(-26,9,.9)],7,1.84)
    # A lotus drawn petal by petal. Gold underglaze is left exposed on
    # the edges and in the central groove between two ivory lobes.
    def petal(x,z,theta,h,w,amt,base=None,colour=3):
        c,s=cos(theta),sin(theta)
        def pts(seq):
            return [(x+h*t*c-w*a*s,z+h*t*s+w*a*c,w*r) for t,a,r in seq]
        L(pts([(0,0,.24),(.37,0,.96),(.6,.08,.93),(.82,.07,.53),(1,0,.031)]),1,amt,base)
        L(pts([(.08,0,.11),(.41,.04,.78),(.59,.09,.77),(.85,.06,.33),(.93,0,.045)]),colour,min(amt*.37,2.76))
        L(pts([(.11,0,.026),(.36,0,.13),(.67,.12,.119),(.85,.07,.017)]),8,min(amt*.29,1.68),-1)
    for i in [-1,1]:
        petal(-26+2*i,7,pi/2-i*.77,24,4.7,2.6)
        petal(-26+2*i,6,pi/2-i*1.32,21,4.12,2.76)
    petal(-26,7,pi/2,23,6.03,3.64)
    # Lotus throne. Turned pedestal and a full cup of overlapping buds.
    for y,r,w,m,h in [(44,5.3,28,1,28),(50,5.48,23,2,29),(55,4.13,32,1,29)]:
        L([(x0-w,y+2,r*.76),(x0,y-1,r),(x0+w,y+2,r*.76)],m,h,4)
    for j in range(-4,5):
        e(x0+4.41*j,49+.047*j*j,1.86,2.34,7,1.99)
    for j in [0,-1,1,-2,2]:
        theta=pi/2-j*.44
        petal(x0+4*j,60,theta,47-4.2*abs(j),10.35,18,3,8)
    for j in [-1,1]:
        petal(x0+9*j,61,pi/2-j*1.12,42,9.5,23,3)
        petal(x0+5*j,59,pi/2-j*.58,40,10.67,27,3)
    petal(x0,60,pi/2,36.9,12.1,31,2)
    for j in [-1,1]:
        petal(x0+j*5,56,pi/2-j*1.39,38,6.3,33,2,8)
    e(x0,59,6,4.5,1,3.39)
    # Fused, slightly irregular edge between pigment fields and a hand-pressed face.
    X,Z=a.X,a.Z
    a.height=_blur(a.height,4)
    a.height+=.27*np.sin(.091*X-.054*Z)*np.cos(.12*Z+.065*X)+.117*np.cos(.49*X+.126*Z)*np.cos(.442*Z)
    # Chips expose a granular body, not a border. Long wavelength
    # profiles are shared between the silhouette and the penumbra.
    edge=np.minimum(_W*.5-abs(X),_H*.5-abs(Z))
    dx=_W*.5-abs(X);dz=_H*.5-abs(Z)
    rng=np.random.default_rng(117)
    grain=_blur(rng.normal(size=X.shape),1)
    mottle=(np.sin(X*.28+Z*.39)+.67*np.cos(X*.43-Z*.56)+.52*np.sin(X*.71+Z*.9)+grain)
    bevel=np.maximum(0,4.2-edge+mottle*.37)
    a.height-=bevel**1.32
    a.worn=worn
    if worn:
        b=np.maximum(0.,np.maximum(0.,16.-dx-dz)*.48)
        pit=np.maximum(0,3.28-edge+.94*mottle+b)
        a.height-=pit*1.98
        a.col[pit>1.07]=12
        for k in range(171):
            x,z=rng.uniform(-163,163),rng.uniform(-117,117)
            if k<25:x=(1 if k%2 else -1)*rng.uniform(154,164)
            if 25<=k<58:z=(1 if k%2 else -1)*rng.uniform(110,120)
            r=rng.uniform(2.5,8.1) if k<58 else rng.uniform(.25,1.27)
            if k in [59,60,61,62,63]:
                x,z,r=[(-85,-24,5.7),(69,54,3.97),(-106,82,5.64),(5,-42,3.39),(151,-6,5.4)][k-59]
            rx=r*rng.uniform(.78,1.62)
            u=a._roi(x-1.5*rx,z-r*1.5,x+1.5*rx,z+r*1.5)
            f=np.clip(1-((X[u]-x)/rx)**2-((Z[u]-z)/r)**2+.21*mottle[u],0,1)
            a.height[u]-=f**.61*min(5.9,r)
            a.col[u][f>.23]=12
        a.height+=grain*np.where(a.col==12,.74,.126)
    else:
        a.height+=grain*.068
        a.col[edge+.4*mottle<1.53]=12
    a.height*=54./a.height.max()
    return a


def _pigment_edges(a):
    # Relax the boundaries of contiguous fields. Keep shared corners welded,
    # interpolate z again after tangential relaxation. No image maps are used.
    m=a.col
    k=np.zeros(m.shape,dtype=np.int8)
    for i in [0,1]:
        k[:,:]+=np.roll((m!=np.roll(m,1,axis=0)).astype(np.int8),i,axis=1)
        k[:,:]+=np.roll((m!=np.roll(m,1,axis=1)).astype(np.int8),i,axis=0)
    k[:2,:]=0;k[-2:,:]=0;k[:,:2]=0;k[:,-2:]=0
    z,x=np.where(k==2)
    A=np.zeros(m.shape);B=np.zeros(m.shape)
    delta=np.array([[0,1],[0,-1],[1,0],[-1,0]],dtype='f')
    cross0=(m[z,x]!=m[z-1,x]);cross1=(m[z,x-1]!=m[z-1,x-1])
    cross2=(m[z,x]!=m[z,x-1]);cross3=(m[z-1,x]!=m[z-1,x-1])
    step=delta[np.nonzero(np.column_stack((cross0,cross1,cross2,cross3)))[1]].reshape(-1,2,2)
    uz=(z[:,None]+step[:,:,0]).astype('i')
    ux=(x[:,None]+step[:,:,1]).astype('i')
    for _ in range(5):
        for F,i in ((A,0),(B,1)):
            v=F[z,x]*.48+.52*(F[uz,ux]+step[:,:,i]).mean(axis=1)
            F[z,x]=np.clip(v,-.46,.46)
            # Regularise the unpainted grid on either side of each seam.
            J=_blur(F)
            J[z,x]=F[z,x]
            F[:]=J
    Z,X=np.indices(m.shape)
    z=np.clip(Z+A,0,m.shape[0]-1.001)
    x=np.clip(X+B,0,m.shape[1]-1.001)
    i=z.astype('i');j=x.astype('i')
    t=z-i;s=x-j
    def sample(w):
        return ((1-t)*((1-s)*w[i,j]+s*w[i,j+1])+t*((1-s)*w[i+1,j]+s*w[i+1,j+1]))
    return sample(a.X),sample(a.Z),sample(a.height)

def _cast_brick(a,name,mats,parent,invert=False):
    N,Q=a.N,a.Q
    X,Z,H=_pigment_edges(a)
    # A very small tangential distortion suppresses perfectly ruler-straight edges.
    X=X+.26*np.cos(.117*Z+.093*X)*np.sin(.15*X)*np.minimum(1,(_W/2-abs(X)))
    Z=Z+.24*np.sin(.091*Z-.103*X)*np.minimum(1,(_H/2-abs(Z)))
    # Recede chipped edges in the mould plane. Displacements are
    # smoothly attenuated towards the interior to retain a welded shell.
    wx=_W*.5-abs(X);wz=_H*.5-abs(Z)
    wear=1 if a.worn else .26
    lost=np.maximum(0.,15-wx-wz)*.29
    X=X-np.sign(X)*wear*(lost+(1.36+.54*np.sin(.29*Z)+.39*np.cos(.11*Z)+.25*np.sin(1.2*Z))*np.exp(-wx/8))
    Z=Z-np.sign(Z)*wear*(lost+(1.43+.51*np.sin(.27*X)+.46*np.cos(.13*X)+.31*np.sin(1.17*X))*np.exp(-wz/8))
    Y=-40-H if not invert else -40+H
    ring=np.arange(X.size,dtype='i').reshape(X.shape)
    outline=np.r_[ring[0,:-1],ring[:-1,-1],ring[-1,:0:-1],ring[:0:-1,0]]
    verts=np.stack((X.ravel(),Y.ravel(),Z.ravel()),axis=1)
    flat=np.array(verts[outline])
    flat[:,1]=55
    flat[:,[0,2]]*=.991
    verts=np.r_[verts,flat]
    corner=ring[:-1,:-1].ravel()
    quads=np.stack((corner,corner+1,corner+N+2,corner+N+1),axis=1)
    back=X.size+np.arange(len(outline),dtype='i')
    quads=np.r_[quads,np.stack((np.roll(outline,-1),outline,back,np.roll(back,-1)),axis=1)]
    # Cap rear with a quad fan.
    center=len(verts)
    verts=np.r_[verts,np.array([[0,55,0]])]
    quads=np.r_[quads,np.stack((back[::2],np.full(len(back)//2,center,dtype='i'),np.roll(back,-2)[::2],back[1::2]),axis=1)]
    idx=np.full(len(quads),len(mats)-1,dtype='i')
    if len(mats)>1:idx[:len(corner)]=a.col[:-1,:-1].ravel()
    return _cast(name,verts*.001,quads,mats,idx,True,parent)

def tile(worn=False):
    rt=empty('白象驮莲 | 窑成' if not worn else '白象驮莲 | 藏品')
    m=[mat(('风化·' if worn else '鲜釉·')+n,h,1 if worn else 13,r+.054*worn) for n,h,r in _SEAL]+[mat('露胎·陶土','975D41',8,.86)]
    a=_elephant(650 if worn else 550,worn)
    _cast_brick(a,'象纹拱门砖 · 模压浅浮雕',m,rt)
    return rt

def _loft(g,pts,m,side=1,n=24,fabric=0,axis=(0,0,1),step=4):
    """Elliptical moving sections; millimetre-space, parallel translated frames."""
    rr=_strand(pts,step)
    V=[];F=[];u=Vector(axis)
    for k,row in enumerate(rr):
        p=Vector(row[:3]);r,q=row[3:]
        w=Vector(rr[min(k+1,len(rr)-1),:3]-rr[max(k-1,0),:3]).normalized()
        v=w.cross(u).normalized();u=v.cross(w).normalized()
        for i in range(n):
            a=tau*i/n;t=k/(len(rr)-1)
            b=1+fabric*(.091*sin(7*a+3*t)+.057*sin(13*a-6*t+.5*sin(t*22))+.067*cos(28*t-4*a)+.027*sin(5*a+43*t)+.018*cos(21*a+9*t))
            P=p+u*(max(0,r)*b*cos(a))+v*(max(0,q)*b*sin(a))
            V.append((P.x*.001*side,P.y*.001,P.z*.001))
            if k:
                l=(k-1)*n+i;h=(k-1)*n+(i+1)%n;f=(l,h,h+n,l+n)
                F.append(f if side>0 else f[::-1])
    F.append(list(range(n))[::-side]);F.append(list(range(len(V)-n,len(V)))[::side])
    g.poly(V,F,m,True)

    if fabric and n>=36 and len(rr)>=5:
        # Pins of the faded warp follow the actual deformed cloth rings.
        # Reed and clay fibres lodge in the folds of the cuff.
        rng=random.Random(n*13+len(rr)+side)
        thread=mat('袖口·褪色棉线','6C7774',4,.93)
        dust=mat('袖口·泥斑','91755D',4,.95)
        lint=mat('袖口·亮麻','AF9976',4,.93)
        rings=np.array(V).reshape(-1,n,3)
        def at(j,k,f,r):
            j=min(len(rr)-1,j)
            p=(1.-f)*rings[j,k%n]+f*rings[j,(k+1)%n]
            c=np.array(rr[j][:3])*.001
            c[0]*=side
            return tuple(p+(p-c)*r)
        if n==56:
            for k in range(n):
                f=rng.uniform(.56,.82)
                g.tube([at(4,k,0,.007),at(4,k,f*.45,.014),at(4,k,f,.007)],.00038,thread,5)
        for k in range(153 if n>40 else 83):
            i=rng.randrange(n);j=rng.randrange(len(rr)-1)
            t=rng.random();amt=rng.uniform(.00026,.0012)
            g.ball(at(j,i,t,.009),(amt,amt*.77,amt*.71),rng.choice([dust,dust,thread,thread,lint]),5,3)
            if k%6==1:
                g.tube([at(j,i,t,.005),at(j,i,t+.13,.029),at(j+1,i,t+.05,.018)],.00017,thread,4)

def hand(parent,side=1,install=False):
    rt=empty(('右' if side==1 else '左')+' · 虎口和腕袖',parent)
    g=Geo();details=Geo()
    skin=mat('工匠·肤色','9D6648',5,.62)
    nail=mat('工匠·指甲','C39278',5,.53)
    dark=mat('工匠·关节纹','895438',5,.74)
    blue=mat('工匠·茶褐' if install else '靛青粗布','806347' if install else '293B46',4,.85)
    band=mat('靛青粗布·袖襕','1C2C34',4,.89)
    lining=mat('本色麻衬','857058',4,.86)
    def xyz(x,y,z):return (x*side*.001,y*.001,z*.001)
    def add(P,m=skin,n=24,fold=0):_loft(g,P,m,side,n,fold)
    # Forearm, carpals, thenar / hypothenar and a continuous arched palm.
    add([(309,-213,-31,36,37),(261,-136,-24,31,32),(240,-90,-19,27,25),
         (226,-63,-16,28,24),(217,-49,-12,31,24),(206,-32,-8,36,26),
         (194,-9,-4,43,25),(186,13,-3,42,22),(182,29,-3,38,18),
         (178,34,-4,30,13),(176,44,-5,8,7),(176,45,-5,0,0)],skin,40)
    # Four folded fingers, with progressively shorter intermediate phalanges.
    for j in range(4):
        z=(28,6,-15,-34)[j]+(side*1.4 if not install else 0);r=(10.7,11.1,10.15,8.69)[j]
        x=(135,125,131,145)[j]+(3*side if not install else 0);h=60+j%2
        add([(187,5,z,9,8),(186,22,z,r,r*1.35),(183,35,z,r*.93,r),
             (177,52,z-1,r,r*1.07),(167,h-2,z-3,r*.91,r),
             (x+18,h+1,z-4,r*.85,r*.98),(x+7,h,z-4,r*.89,r*.88),
             (x+1,h-.4,z-4,r*.52,r*.51),(x,h-1,z-4,.1,.1)])
        details.ball(xyz(x+11,h+10.26-(.98*j if j>=2 else 0),z-4),(.007,.0027,.00584),nail,20,10)
        for dx in (23,25,44,46):
            details.tube([xyz(x+dx-1,h+r*.65,z-8),xyz(x+dx,h+r*.925,z-4),xyz(x+dx-1,h+r*.67,z+1)],.00053,dark,6)
        for k in [0,1]:
            details.tube([xyz(189+k,48+k*2,z-5),xyz(190+k,48+k*2,z),xyz(188+k,48+k*2,z+6)],.0004,dark)
    # Thumb pad presses the carved scrollwork. Thumbnail has a convex bed.
    add([(218,-44,-3,9,7),(206,-36,1,18,14),(197,-34,4,21,15),(181,-43,8,17,15),
         (161,-54,13,13,13.4),(149,-58,16,12.4,12.6),(136,-59,20,12.7,11.7),
         (126,-58,23,10.0,9.2),(121,-57,24,6.9,6.3),(119,-56,24,.25,.25)],skin,40)
    # Convex thumb nail fitted directly to the sloping bed of the
    # distal phalanx. A pale worn edge, half-moon and thin cuticle.
    lip=mat('工匠·甲缘','C99D7F',5,.53)
    root=mat('工匠·半月','B88668',5,.57)
    rng=random.Random(333+side)
    def bed(u,v):
        return xyz(133.34+u+.21*v,-71.2+.017*u*u+.041*v*v-.086*u+.014*v,21+v-.25*u)
    def arc(i,r):
        t=tau*i/36
        return bed(8.41*r*copysign(abs(cos(t))**.74,cos(t)),6.58*r*copysign(abs(sin(t))**.79,sin(t)))
    for j in range(14):
        for i in range(36):
            c=cos(tau*(i+.5)/36)
            m=lip if j>=13 and c<.06 else root if c>.6 and j>9 else nail
            if j==0:
                details.poly([bed(0,0),arc(i,1/14),arc(i+1,1/14)],[(0,1,2)],m,True)
            else:
                details.poly([arc(i,j/14),arc(i,(j+1)/14),arc(i+1,(j+1)/14),arc(i+1,j/14)],[(0,1,2,3)],m,True)
    details.tube([arc(i,1.02) for i in range(12,25)],.00024,lip)
    details.tube([arc(i,1.027) for i in range(-10,11)],.00043,skin)
    for i in range(16):
        a=rng.uniform(-1.4,1.32)
        px,py,pz=arc(18+a*4,1.08)
        details.ball((px,py+.0002,pz),rng.uniform(.000093,.000395),dark,5,3)
    for j in range(3):
        add([(197-2*j,-6,24-15*j,.2,.2),(206,-16,18-13*j,2.1,2.3),
             (219,-38,11-10*j,2.3,2.4),(227,-58,-4-6*j,.1,.1)])
    # Fuse overlapping palm and digit sections in a local temporary space.
    o=g.build('握持 · 手掌连续曲面',rt)
    o.data.remesh_voxel_size=.00129
    with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o],selected_editable_objects=[o]):
        bpy.ops.object.voxel_remesh()
    o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),dtype=bool))
    if not len(o.data.materials):o.data.materials.append(skin)
    # Mild curvature flow removes stair-stepping of the temporary voxel grid.
    v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    edges=np.empty(len(o.data.edges)*2,'i');o.data.edges.foreach_get('vertices',edges)
    P=np.r_[edges[::2],edges[1::2]];Q=np.r_[edges[1::2],edges[::2]]
    count=np.maximum(1,np.bincount(P,minlength=len(v)))
    for _ in range(4):
        s=np.array([np.bincount(P,weights=v[Q,j],minlength=len(v))/count for j in range(3)]).T
        v=.38*v+.62*s
    # Carve creases into the thumb instead of drawing stripes across it.
    # Blend the tint into the curvature with tiny deposits of ochre.
    x,y,z=v.T*1000
    x=x*side
    q=z-16+.118*(x-154)
    start=151.43+1.2*side
    w=np.exp(-((y+69)/7)**2-(q/9.75)**4)
    dd=0
    for i,(off,wr,deep) in enumerate([(0,1.02,.91),(2.74,.79,.68),(-3.02,.71,.48),(5.1,.66,.34)]):
        p=x-(start+off)-q*(.21+.05*sin(i))+.023*q*q+.22*np.sin(q*.72+2*i)
        d=np.exp(-(p/wr)**2)*w
        dd+=d*deep
    v[:,1]+=.00135*dd
    # Long digital tendons travelling towards the wrist; a hint of the
    # small irregular ridges that catch reflected light along the knuckles.
    und=(.117*np.sin(x*.61+.15*z)*np.sin(.63*z+.31*y)+.079*np.cos(.62*y+.93*x))
    for d in [-1,0,1]:
        und+=.84*np.exp(-((x-201-10*d+.52*y)/4.3)**2-((y+38)/33)**2-((z-20)/17)**2)
    v[:,2]+=.001*und
    o.data.materials.append(dark)
    clay_tone=mat('工匠·泥渍','946346',5,.76)
    o.data.materials.append(clay_tone)
    vi=np.empty(len(o.data.loops),'i')
    o.data.loops.foreach_get('vertex_index',vi)
    first=np.empty(len(o.data.polygons),'i')
    o.data.polygons.foreach_get('loop_start',first)
    idx=vi[first]
    speckle=np.sin(.397*z+.227*y)*np.sin(.29*x+.376*z)+.57*np.cos(2.27*y+.89*x)+.33*np.sin(x+y+.42*z)
    tonal=np.where(dd>2.04,1,np.where((speckle>1.69)&(x<231),2,0))
    o.data.polygons.foreach_set('material_index',tonal[idx].astype('i'))
    o.data.vertices.foreach_set('co',v.astype('f').ravel());o.data.update()
    g=details
    # Nested linen lining, indigo cuff, hand-stitched binding and drape.
    add([(231,-94,-21,31,30),(233,-98,-21,37,36),(238,-109,-21,39,40),
         (248,-119,-21,36,37),(264,-138,-21,44,44)],lining,36,.55)
    add([(248,-110,-22,39,43),(252,-115,-22,54,54),(263,-130,-21,56,57),
         (269,-146,-20,62,59),(277,-159,-20,65,61),(284,-170,-19,67,63)],band,56,.64)
    for k in (0,1):
        add([(255+k*10,-118-17*k,-21,55,56),(256+k*10,-120-17*k,-21,56,57)],
             lining if k==0 else blue,56,.55)
    reach=[(275,-154,-17,61,61),(285,-169,-16,75,76),(291,-183,-16,79,78),
           (305,-215,-12,76,75),(312,-237,-10,86,83),(328,-261,-10,77,79),
           (337,-293,-8,86,84),(349,-336,-5,90,89),(367,-383,-4,91,93)]
    if install:
        reach=reach[:4]+[(318,-234,-25,69,70),(335,-261,-42,77,72),
                (351,-294,-69,78,77),(362,-326,-101,82,82),(365,-359,-151,83,82),
                (360,-404,-213,88,87),(345,-449,-296,93,94),(316,-497,-381,98,92),
                (298,-518,-453,101,95),(276,-539,-539,105,97),(265,-541,-712,105,99)]
    else:
        reach+=[(384,-433,24,93,95),(409,-489,68,94,98),(424,-512,92,92,90)]
    add(reach,blue,60,1)
    g.build('握持 · 指甲与卷袖',rt)
    return rt

def install_hands(root,seat_seconds=38.9):
    arms=[]
    for side in (-1,1):
        rt=hand(root,side,True)
        for f in range(-48,53,2):
            _anim(rt,seat_seconds+f/24,*_release_track(f/24,side))
        arms.append(rt)
    return arms

def _pickup():
    center=tile()
    for f in range(24*15,24*35+1,3):
        loc=carry(f/24)
        _anim(center,f/24,loc[:3],loc[3:])
    for side in (-1,1):
        rt=hand(center,side)
        for o in rt.children:
            d=o.data
            v=np.empty(len(d.vertices)*3,'f');d.vertices.foreach_get('co',v)
            v=v.reshape(-1,3)
            v[:,1]*=-1
            q=np.clip((abs(v[:,0])-.22)/.171,0,1)
            v[:,0]-=side*q*.125
            v[:,2]+=q*.062+np.clip(v[:,1]-.277,0,1)*.52
            d.vertices.foreach_set('co',v.ravel());d.flip_normals();d.update()
        for f in range(24*24,24*30+1,2):
            _anim(rt,f/24,*_hand_track(f/24,side))
    return center

def _museum():
    bronze=mat('博物馆·拉丝黄铜','B69358',3,.34,.74)
    frame=mat('博物馆·乌铜','44484A',3,.31,.71)
    dark=mat('展台·玄色','172128',0,.57)
    granite=mat('展台·烟灰石','485156',0,.76)
    linen=mat('展台·灰麻','8D8C82',4,.9)
    wall=mat('展墙·黛色','243F45',0,.83)
    jade=mat('展柜·透边','45777C',3,.17,.62)
    glass=mat('展柜·净片','B5DFE8',7,.06)
    strip=mat('展柜·照明','C5E5FD',0,.4,0,2.8)
    warm=mat('展墙·金色光点','E49B52',0,.4,0,2.8)
    # Treat thin museum glazing as a paired air/glass boundary. The wire
    # viewport draw mode keeps a clay inspection possible in Blender.
    nt=glass.node_tree
    if not nt.nodes.get('Transparent BSDF'):
        bs=nt.nodes.get('Principled BSDF')
        bs.inputs['Transmission Weight'].default_value=.2
        mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(300,120)
        tr=nt.nodes.new('ShaderNodeBsdfTransparent');tr.location=(0,340)
        mix.inputs[0].default_value=.043
        out=nt.nodes.get('Material Output');out.location=(551,100)
        nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(bs.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0])
    panes=Geo();g=Geo()
    g.box((0,0,.515),(.876,.658,1.03),dark)
    g.box((0,0,1.035),(.872,.654,.011),bronze)
    g.box((0,0,1.054),(.87,.664,.027),frame)
    g.box((0,0,1.069),(.85,.638,.009),granite)
    g.box((0,0,1.082),(.507,.272,.023),dark)
    g.box((0,-.003,1.096),(.526,.284,.009),linen)
    g.box((0,-.004,1.093),(.529,.286,.003),bronze)
    for s in [-1,1]:
        # Bent brass hooks and felt pads.
        x=.102*s
        for y in (-.021,.063):
            g.rod((x,y,1.097),(x,y,1.15),.0048,bronze,16)
        g.box((x,.007,1.1495),(.016,.116,.0055),bronze)
        g.box((x,.007,1.1523),(.016,.114,.0009),dark)
        g.box((x,-.05,1.159),(.014,.006,.022),bronze)
        g.rod((x,.063,1.12),(x,.063,1.34),.006,bronze,16)
        g.box((x,.056,1.334),(.018,.002,.018),dark)
        for y in (-.321,.321):
            g.box((s*.424,y,1.422),(.012,.012,.71),frame)
            g.box((s*.417,y-.004,1.422),(.002,.003,.7),jade)
            g.box((s*.416,y-.005,1.422),(.001,.001,.7),strip)
        panes.box((s*.424,0,1.422),(.002,.642,.7),glass)
        for y in (-.32,.32):
            g.box((0,y,1.768),(.85,.008,.014),bronze)
    for y in (-.321,.321):
        panes.poly([(-.42,y,1.065),(.42,y,1.065),(.42,y,1.769),(-.42,y,1.769)],[(0,1,2,3)],glass)
    g.box((0,0,1.796),(.878,.665,.046),frame)
    for y in (-.215,.175):g.box((0,y,1.772),(.77,.025,.003),strip)
    panes.build('展柜 · 玻璃').display_type='WIRE'
    g.build('展柜 · 脚座及承托')
    g=Geo()
    g.box((0,2.5,-.08),(15,16,.16),frame)
    g.box((0,3.38,2.22),(11,.22,4.6),wall)
    g.box((0,1.36,4.5),(12,12,.16),dark)
    for j in range(-3,4):
        x=j*1.63
        g.box((x,3.2,1.9),(1.44,.14,3.7),dark)
        for h in range(-6,7):
            g.box((x+.105*h,3.08,1.91),(.028,.06,3.58),frame)
        # Low pin lights reflected across neighbouring display cases.
        for i,(dx,z,r) in enumerate([(-.675,1.453,.014),(-.53,1.459,.007),(.467,1.184,.012),(.589,1.185,.005)]):
            g.ball((x+dx,3.016,z+.038*sin(j*3+i*.2)),r,warm,12,7)
        g.box((x-.78,3.12,1.73),(.022,.041,3.43),bronze)
    for x in [-2.26,2.38]:
        g.box((x,1.8,.484),(1.4,.83,.97),granite)
        g.box((x,1.8,.978),(1.38,.81,.019),bronze)
        g.box((x,1.8,.99),(1.4,.84,.02),dark)
        g.box((x,1.8,2.21),(1.4,.84,.06),dark)
        for k in (-1,1):g.box((x+.681*k,1.41,1.59),(.022,.022,1.24),frame)
        g.box((x,1.78,2.16),(1.3,.27,.022),strip)
        for j in range(3):
            c=x+(j-1)*.39
            _vessel(g,(c,1.78,1),[(.04,0),(.062,.012),(.135,.26),(.112,.32),(.056,.35),(.048,.42),(.059,.435)],bronze,36,0,.012)
    g.build('展厅 · 背景')
    o=tile(worn=True);o.location=(0,0,1.27)
    # The warm glint gains strength near the match cut into the firebox.
    k=point('釉光 · 窑口映入',(.108,-.138,1.367),(1,.33,.066),0,.029)
    for t,r in [(0,0),(10.45,0),(12.3,.15),(13.85,.81),(14.7,2),(15.05,17)]:
        k.data.energy=r;k.data.keyframe_insert(data_path='energy',frame=round(t*24)+1)

def build(i):
    if i==1:_museum()
    else:_workshop()
    for args in _LIGHTS[i]:point(*args)

def _kiln(R):
    # Brick firebox, a locally vaulted entrance and an earthen cover.
    g=Geo();rand=R.uniform
    masonry=[mat('窑砖·'+str(i),c,8,.86) for i,c in enumerate(['58483B','81614C','6D5143','9B6B4E','664D39','775D4C','996E51','85645A','655447'])]
    soot=[mat('炭砖·'+str(i),c,8,.92) for i,c in enumerate(['2C2422','493832','2E2721','3D312B','5E3B28'])]
    mortar=mat('窑·接缝','3B322C',8,.92)
    x0=-2.5
    def blob(x,y,z,w,d,h,m):
        V=[];F=[]
        for k,(t,s) in enumerate([(-1,.88),(-.873,.995),(.881,.994),(1,.87)]):
            S=[(-.93,-1),(.91,-1),(1,-.83),(1,.83),(.91,1),(-.93,1),(-1,.84),(-1,-.78)]
            for j,(a,b) in enumerate(S):
                V.append((x+a*w*.5*s+rand(-.003,.003),y+b*d*.5*s+rand(-.004,.004),z+t*h*.5+rand(-.002,.002)))
                if k:
                    c=(k-1)*8+j;r=(k-1)*8+(j+1)%8;F.append((c,r,r+8,c+8))
        g.poly(V,F+[tuple(range(7,-1,-1)),tuple(range(24,32))],m)
    # Brick curb with a slightly splayed stoke opening. No filled backing panel.
    for side in (-1,1):
        g.box((x0+side*1.13,1.787,.66),(1.255,.60,1.32),mortar)
        for j in range(17):
            z=j*.087+.043
            r0=max(.46, sqrt(max(0,.724**2-max(0,z-.713)**2))-.026) if z>=.699 else .72
            if z>1.42:r0=.0
            x=r0
            while x<1.78:
                w=.312 if j%2==1 or x>r0 else .17
                w=min(1.79-x,w)
                blob(x0+side*(x+.5*w),1.44+rand(-.018,.018),z,w-.002,.278,.085,
                     R.choice(soot if x<.96 and z>1 else masonry))
                x+=w
            if z<.70:
                blob(x0+side*.591,1.394+rand(-.01,.01),z,.248,.405,.086,R.choice(soot))
                for k in range(3):
                    blob(x0+side*.59,1.74+.26*k,z,.28,.259,.085,R.choice(soot))
    # Receding arch rings. The tapered wedge bricks follow radial beds.
    for k,(ri,ro,y,d,n) in enumerate([(.467,.695,1.18,.37,23),(.705,.782,1.253,.26,33),(.465,.606,1.553,.36,23),(.464,.597,1.918,.4,23)]):
        for j in range(n):
            u=pi*(j+.021)/n;v=pi*(j+.98)/n
            Z=.698;dep=rand(-.016,.016);V=[]
            for w in (y+dep,y+d):
                for a,r in ((u,ri),(u,ro),(v,ro),(v,ri)):
                    V.append((x0+r*cos(a)+rand(-.004,.004),w+rand(-.006,.006),Z+r*sin(a)+rand(-.004,.004)))
            g.poly(V,[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],R.choice(soot if k!=1 else masonry))
    g.box((x0,1.79,1.926),(3.58,.69,1),mortar)
    for j in range(10):
        for k in range(12):
            blob(x0+(k-5.5+.44*(j%2))*.298,1.46+rand(-.02,.02),1.516+j*.088,.295,.27,.087,R.choice(masonry))
    g.box((x0,3.94,.083),(3.56,5.47,.162),mortar)
    for k in range(5):blob(x0+(k-2)*.27,1.22,.142,.269,.463,.064,R.choice(soot))
    g.box((x0,4.8,2.3),(3.53,5.67,.39),mortar)
    for s in (-1,1):g.box((x0+s*1.64,4.86,1.18),(.33,5.85,2.33),mortar)
    g.box((x0,7.66,1.1),(3.54,.24,2.22),mortar)
    g.rod((x0,7.44,1.71),(x0,7.44,4.79),.49,mortar,24,.3)
    g.build('聚宝山 · 砖砌火塘与拱券')
    ash=mat('芦柴·余炭','2A211B',8,.9)
    reed=mat('芦柴·新','A57B46',2,.88)
    cord=mat('麻绳','765439',4,.77)
    coal=mat('炽炭','E9470A',6,.8,0,1.8)
    orange=mat('火·橘焰','FF6E16',6,.35,0,4.4)
    yellow=mat('火·焰心','FFC451',6,.34,0,6.2)
    red=mat('火·内膛','C7370A',6,.46,0,1.3)
    sparks=mat('火·灰星','FFD892',6,.8,0,6)
    g=Geo()
    g.box((x0,2.42,.72),(1.36,.05,1.23),red)
    for j in range(92):
        x=x0+rand(-.443,.443);y=rand(1.34,2.1)
        g.ball((x,y,.194),(.057,.079,rand(.021,.063)),R.choice([ash,ash,coal,red]),9,6,rand(0,pi))
    for j in range(35):
        x=x0+rand(-.39,.39);y=rand(.90,1.34)
        base=(x,y,.19+rand(.0,.052))
        tip=(x+rand(-.12,.12),1.85,.26+rand(-.03,.11))
        width=rand(.007,.014)
        g.rod(base,tip,width,ash,8)
        a=.34+.27*sin(3*j)
        g.rod(tuple((1-a)*b+a*t for b,t in zip(base,tip)),tip,width*1.04,coal,8)
    for side in (-1,1):
        for j in range(85):
            u=rand(0,tau);r=.152*sqrt(R.random())
            a=side*1.07+cos(u)*r;z=.177+sin(u)*r
            g.rod((x0+a,rand(.08,.218),z),(x0+a+rand(-.04,.04),1.17,z+rand(-.016,.058)),rand(.0035,.01),reed,7)
        for y in [.42,.436,.91]:
            g.tube([(x0+side*1.07+.155*cos(tau*j/26),y,.176+.155*sin(tau*j/26)) for j in range(27)],.007,cord,6)
    g.build('芦柴、捆绳与余烬')
    # Staggered tongues of flame. Time modulation in each group remains editable.
    for k in range(8):
        f=Geo()
        for j in range(12):
            x=rand(-.392,.392);y=rand(-.32,.34);p=rand(0,tau)
            q=rand(.43,1.09) if j<6 else rand(.175,.612)
            w=rand(.042,.096) if j<6 else rand(.009,.034)
            if j>5:y+=.01
            curl=rand(5.2,10.9)
            pts=[]
            for i in range(33):
                d=i/32;r=(w*(1-d)**.95+.001)*(1+.27*sin(d*17+p)+.11*cos(d*32+p))
                pts.append((x+.059*sin(d*curl+p)*d+.068*(1.1-q)*d+.011*sin(d*24+p),y+.057*sin(d*6+p),q*d,r,r*.39))
            pts2=np.array(pts)*1000
            _loft(f,list(pts2),R.choice([red,orange,orange,yellow]),1,9,0,axis=(1,0,0),step=1)
        o=f.build('窑火 · 焰舌')
        for j in range(85):
            t=15+j/8
            _anim(o,t,(x0+rand(-.046,.046),1.83+rand(-.039,.039),.209),(0,rand(-.088,.088),0),(rand(.93,1.1),1,rand(.69,1.07)))
    for j in range(5):
        g=Geo()
        for k in range(26):
            g.ball((rand(-.34,.34),rand(-.17,.21),rand(-.3,.24)),(.002,.002,rand(.004,.013)),sparks,5,3)
        o=g.build('窑火 · 飞星')
        for k in range(11):
            t=14.34+j*.211+1.04*k
            for dt,x,z,s in [(0,0,.15,.0001),(.38,.025,.495,1),(.73,-.046,.79,.91),(.99,.037,.94,.0001)]:
                _anim(o,t+dt,(x0+x,1.51,z),(0,0,dt*1.24),(s,)*3)

def _workshop():
    R=random.Random(2408);rand=R.uniform
    _kiln(R)
    timber=[mat('榆木·'+str(j),q,2,.74) for j,q in enumerate(['60422C','61472D','49362A','77523A','745334','966641','8B633D','7C552E'])]
    clay=[mat('湿坯·'+str(j),q,8,.73) for j,q in enumerate(['B08C66','C3956C','826044','A4775A','BD8754','D2AF83'])]
    clayware=[mat('釉陶罐·'+str(j),q,13,.37) for j,q in enumerate(['673F2D','4A5741','5F3A28','79532E','75654A'])]
    bronze=mat('青铜小件','957B53',3,.57,.46)
    charcoal=mat('背阴','1B1713',8,.86)
    hemp=mat('束绳','896741',4,.87)
    wall=mat('工坊·土墙','6D5543',8,.92)
    sun=mat('工坊·窗外天光','C3D8DC',0,.87,0,1.37)
    glow=mat('工坊·日透纸窗','D2B383',0,.87,0,.41)
    cream=mat('工坊·窑具','AB8A61',8,.67)
    g=Geo()
    g.box((-.2,-.14,-.04),(13,12,.076),wall)
    g.box((1,3.25,1.15),(3.75,.19,2.31),wall)
    g.box((2.96,0,1.6),(.18,6.69,3.85),wall)
    g.box((-.32,-3.5,1.37),(5.97,.14,2.8),wall)
    g.box((-4.67,1,1.5),(.16,7.6,3.3),wall)
    for x in (-4.49,-.613,2.656):
        for y in (-2.84,2.91):
            g.rod((x,y,0),(x,y,3.43),.115,timber[1],20,.097)
            g.rod((x,y,0),(x,y,.214),.16,wall,12,.149)
            g.rod((x,y,.214),(x,y,.247),.163,wall,12,.168)
    for j in range(19):g.box((-4.51+j*.404,0,3.42),(.101,7.56,.145),R.choice(timber))
    for j in range(30):g.box((-.3,-3.76+j*.253,3.53),(8.73,.248,.079),R.choice(timber))
    for j in range(5):g.box((-.352,-2.94+1.47*j,3.232),(8.85,.212,.249),R.choice(timber))
    # Warm upper part of the back wall, with a second daylight opening at right.
    for j in range(4):
        x=-.3+j*.831;y=2.977
        g.box((x,y,1.858),(.813,.044,1.594),glow if j%3 else sun)
        for i in range(-4,5):
            w=.026 if abs(i)<4 else .062
            g.box((x+.102*i,y-.042,1.861),(w,.046,1.65),timber[1])
        for i in (-.807,-.613,-.46,.46,.613,.807):
            g.box((x,y-.057,1.862+i),(.841,.05,.044),timber[2])
    for x in [-1.01,1.06,2.49]:
        for y in [1.655,2.328]:
            g.box((x,y,1.039),(.084,.075,2.078),timber[2])
    for z in [.28,.77,1.24,1.73,2.064]:
        g.box((.73,1.986,z),(3.683,.81,.052),timber[1])
        g.box((.73,1.595,z-.046),(3.69,.055,.064),timber[0])
    g.build('作坊 · 梁架、连窗、素坯架')
    # Shelf-loaded matching fragments, jars, stacks of half-round roof tiles.
    g=Geo()
    def jar(x,y,z,r,h,m):
        profile=[(.13,0),(.53,0),(.59,.048),(.562,.108),(.7,.28),(.87,.536),(.88,.7),(.841,.769),(.673,.875),(.41,.935),(.401,.966),(.46,.977),(.46,.996),(.39,1),(.347,.987),(.349,.948),(.38,.884),(.5,.834),(.637,.58),(.412,.166),(.001,.14)]
        _vessel(g,(x,y,z),[(r*q,h*w) for q,w in profile],m,28,0,.016)
        for v in [.665,.73]:
            g.tube([(x+.877*r*cos(tau*k/24),y+.877*r*sin(tau*k/24),z+v*h) for k in range(25)],.0028,m,5)
    for j,z in enumerate([.307,.797,1.267,1.757]):
        for k in range(10):
            x=-.795+k*.342
            if j in (1,2) and k<5:continue
            if k in (2,6,7,9):
                for p in range(3):
                    V=[];F=[]
                    for f in range(18):
                        angle=f*pi/17
                        for r,y in [(.142,1.722),(.142,2.13),(.12,2.13),(.12,1.722)]:
                            V.append((x+r*cos(angle),y,z+.028*p+r*sin(angle)))
                        if f:
                            for k2 in range(4):
                                a=(f-1)*4+k2;b=(f-1)*4+(k2+1)%4;F.append((a,b,b+4,a+4))
                    g.poly(V,F,R.choice(clay if j%2 else clayware))
            elif k in (1,4,5):
                for h in range(3 if j!=3 else 2):
                    g.box((x,1.931,z+.04+.08*h),(.308,.354,.077),R.choice(clay),rand(-.044,.044))
            else:jar(x,1.91,z,.151,rand(.19,.274) if j==3 else rand(.28,.39),R.choice(clayware))
    # A second, small arch at the end of the work aisle warms the pans.
    # Its fire is framed beside the relief during the initial lift.
    soot=mat('烘盏·熏砖','44362B',8,.93)
    darkclay=mat('烘盏·陶砖','76533B',8,.87)
    glow=mat('烘盏·炭红','CA3E08',6,.79,0,1.16)
    flare=mat('烘盏·明火','FE861A',6,.49,0,2.86)
    ix=len(g.v)
    x0=-.758
    y0=1.027
    g.box((x0,y0+.156,.403),(.678,.512,.795),soot)
    g.box((x0,y0+.115,.774),(.729,.646,.087),darkclay)
    for s in [-1,1]:
        for h in range(2):
            g.box((x0+s*.216,y0+.201,.85+.062*h),(.106,.41,.059),soot)
    g.box((x0,y0+.38,.952),(.507,.074,.291),soot)
    g.box((x0,y0+.348,.903),(.305,.014,.168),glow)
    for j in range(17):
        a=(j+.025)*pi/17
        b=(j+.975)*pi/17
        V=[]
        for y in [y0+rand(-.009,.009),y0+.432]:
            for u,r in [(a,.162),(a,.27),(b,.27),(b,.162)]:
                V.append((x0+r*cos(u),y,.938+r*sin(u)))
        g.poly(V,[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],R.choice([darkclay,soot]))
    for j in range(26):
        x=x0+rand(-.14,.14);y=y0+rand(.018,.229)
        g.ball((x,y,.842),(.033,.039,rand(.022,.046)),R.choice([soot,soot,glow]),8,4)
        if j<11:
            u=x0+rand(-.109,.109)
            g.ball((u,y+.087,.912),(.036,.043,rand(.043,.117)),R.choice([glow,flare]),9,6)
    for h in [-1,1]:
        for j in range(5):
            g.rod((x0+rand(-.126,.126),y0-.11,.838),(x0+.117*h,y0+.156,.883+rand(-.018,.019)),.015,soot,8)
    for i in range(3):
        jar(x0+.278+i*.159,y0+.174,.82 if i==0 else 0,.076 if i==0 else .148,.176 if i==0 else .313,clayware[i])
    g.v[ix:]=[(x0+1.12*(x-x0),y-.13,z*1.208) for x,y,z in g.v[ix:]]
    g.build('层架 · 釉罐、筒瓦与砖坯')
    # A linked trio of lower-resolution bisque and glaze masters.
    med=_elephant(93)
    m0=[mat('架上·'+n,h,13,r) for n,h,r in _SEAL]+[clay[2]]
    for k in range(5):
        o=_cast_brick(med,'晾架 · 素烧', [clay[k]],None)
        o.location=(-.773+.366*k,1.761,.915);o.rotation_euler=(rand(-.03,.03),0,rand(-.085,.085))
        o=_cast_brick(med,'晾架 · 烧成',m0,None)
        o.location=(-.802+.364*k,1.767,1.386);o.rotation_euler=(rand(-.02,.02),0,rand(-.086,.086))
    # Workbench and the tooling in the foreground.
    g=Geo()
    for j in range(7):
        y=(j-3)*.124
        g.box((-.355,y,.826),(2.879,.122,.068),timber[3+j%4])
        for i in range(18):
            x=rand(-1.56,.895);b=y+rand(-.056,.056)
            g.tube([(x-.19,b,.86),(x,b+.002,.8598),(x+.129,b+.002,.86)],[.00015,.00077,.00013],timber[2],4)
    for x in (-1.684,.972):
        for y in (-.33,.33):
            g.box((x,y,.405),(.108,.113,.807),timber[1])
            g.rod((x,y,.854),(x,y,.8615),.011,timber[0],10)
        g.box((x,0,.728),(.152,.834,.133),timber[2])
    g.box((-.37,.013,.268),(2.695,.097,.151),timber[2])
    # A wooden negative mould cut into a fired-clay insert.
    o=_cast_brick(_elephant(133),'印模 · 反相象纹',[clay[3]],None,True)
    o.rotation_euler=(-pi/2,0,0);o.location=(-1.494,-.103,.915)
    for s in (-1,1):
        g.box((-1.494+s*.178,-.103,.91),(.029,.283,.1),timber[6])
        g.box((-1.494,-.103+s*.129,.91),(.329,.023,.1),timber[7])
        for h in [-1,1]:g.rod((-1.494+s*.178,-.103+.129*h,.95),(-1.494+s*.178,-.103+.129*h,.961),.005,bronze,10)
    # Reddish clay rolls, mallet and tool ribs.
    for k in range(6):
        x=-1.56+rand(-.12,.12);y=.195+rand(-.077,.11);r=rand(.047,.078)
        g.ball((x,y,.862+r*.54),(.107,.085,r*.75),R.choice(clay[:4]),14,7,(.11,.17,rand(0,tau)))
    for k in range(5):
        x=-1.669+.061*k;y=-.311+rand(-.028,.028)
        g.rod((x,y,.872),(x+.193,y+.054,.869),rand(.005,.01),R.choice(timber),10,.005)
        g.rod((x+.193,y+.054,.869),(x+.229,y+.065,.867),.005,bronze,7,.001)
    master=_elephant(162)
    for k in range(3):
        o=_cast_brick(master,'待施釉 · 素烧象砖',[clay[1+k*2]],None)
        o.location=(-1.153+.356*k,.228,.978)
        o.rotation_euler=(0,0,rand(-.145,.024))
    # Bowls of raw stones, ochres and opaque slips.
    pigments=[mat('矿色·'+str(i),v,8,.68) for i,v in enumerate(['A75534','4C6558','C18437','DFCEAD','5B4033'])]
    for j,(x,y,r) in enumerate([(-1.173,-.137,.092),(-.948,-.068,.109),(-.708,-.095,.096),(-.541,-.235,.071),(-.93,-.302,.088)]):
        profile=[(.34,0),(.47,0),(.468,.073),(.58,.14),(.81,.384),(.994,.736),(1,.802),(.98,.829),(.929,.837),(.90,.793),(.868,.662),(.733,.411),(.484,.233),(.28,.176),(.001,.16)]
        _vessel(g,(x,y,.86),[(r*p,r*z) for p,z in profile],clayware[(j+2)%5],46,0,.006)
        g.tube([(x+.964*r*cos(tau*k/40),y+.964*r*sin(tau*k/40),.86+r*.818) for k in range(41)],.0026,cream,8)
        _vessel(g,(x,y,.86),[(r*.844,.571*r),(.38*r,.692*r),(.001,.809*r)],pigments[j],36)
        for k in range(395):
            a=rand(0,tau);l=.8*r*sqrt(R.random())
            d=r*rand(.012,.093)*(1 if j<3 else .68)
            ox=x+l*cos(a);oy=y+l*sin(a);oz=.86+.81*r-.26*l
            V=[(ox+rand(-.3,.3)*d,oy+rand(-.43,.43)*d,oz+d*rand(.66,1.49))]
            V += [(ox+cos(u*tau/5)*d*rand(.7,1.23),oy+sin(u*tau/5)*d*rand(.71,1.31),oz+rand(-.75,.56)*d) for u in range(5)]
            V += [(ox,oy,oz-.76*d)]
            F=[(0,1+u,1+(u+1)%5) for u in range(5)]+[(6,1+(u+1)%5,1+u) for u in range(5)]
            g.poly(V,F,pigments[j])
    g.rod((-.926,-.073,.913),(-.828,-.035,1.112),.027,cream,20,.019)
    g.ball((-.828,-.035,1.112),.019,cream)
    for k in range(2):
        a=(-.697,-.08+.015*k,.926);b=(-.55+.039*k,-.098,1.176-.063*k)
        g.rod(a,b,.005,timber[6],10,.004)
        g.rod(a,(-.683,-.083+.017*k,.95),.007,bronze,10)
    for k in range(245):
        x=rand(-1.283,-.378);y=rand(-.392,.122);j=min(4,int((-x-.316)*5))
        g.ball((x,y,.86),(rand(.001,.005),rand(.001,.005),rand(.001,.003)),pigments[j],6,3)
    # Keep at least a forearm length of empty table around the hero brick.
    jar(.69,.218,.86,.144,.38,clayware[2])
    jar(.959,.151,.86,.119,.273,clayware[0])
    for j in range(11):
        x=.69+rand(-.032,.032);y=.218+rand(-.032,.032)
        g.rod((x,y,1.125),(x+rand(-.07,.07),y+rand(-.066,.066),rand(1.318,1.452)),.005,R.choice(timber),8)
    # A second negative on a sloping timber wedge, behind the hand path.
    o=_cast_brick(master,'随案 · 斜置象纹印模',[clay[1]],None,True)
    o.rotation_euler=(-1.04,0.,0.)
    o.location=(.349,.241,.973)
    for s in [-1,1]:
        g.box((.349+s*.176,.241,.972),(.023,.117,.257),timber[6],(-1.04,0,0))
        g.box((.349+s*.131,.316,.905),(.048,.066,.091),timber[3])
    # Mineral tests in hand-turned, chipped bowls at the front of the table.
    malachite=mat('矿色·孔雀绿','28665D',8,.81)
    for j,(x,y,r,pigm) in enumerate([(-.186,-.227,.053,malachite),(-.062,-.233,.047,pigments[3]),
                   (.052,-.263,.046,pigments[2]),(.161,-.213,.054,pigments[0])]):
        outline=[(.001,0),(.43,.01),(.44,.063),(.6,.15),(.82,.36),(.994,.681),(.98,.717),
                 (.914,.731),(.87,.658),(.721,.393),(.49,.211),(.28,.155),(.001,.144)]
        _vessel(g,(x,y,.86),[(r*p,r*z) for p,z in outline],clayware[(j+1)%5],42,.017,.013)
        _vessel(g,(x,y,.86),[(r*.782,.456*r),(.42*r,.543*r),(.169*r,.631*r),(.001,.647*r)],pigm,36,.04,.06)
        for k in range(185):
            u=rand(-pi,pi);l=rand(.04,.788);d=r*rand(.015,.086)
            c=(x+r*l*cos(u),y+r*l*sin(u),.86+r*(.659-l*.275))
            g.ball(c,(d*1.2,d*.83,d),pigm,5,3,rand(0,tau))
        for k in range(111):
            t=rand(0,tau);d=rand(.996,1.4)*r
            g.ball((x+d*cos(t),y+d*sin(t),.8604),(rand(.00022,.0024),rand(.00026,.00158),rand(.00024,.00123)),pigm,5,3)
    for k in range(6):
        x=.094+.016*k
        g.rod((x,-.125,.864),(x+.072,-.112,.864),.003,R.choice(timber),7,.0028)
        g.rod((x,-.125,.864),(x-.033,-.131,.864),.0037,hemp,7,.00052)
    # Fine scars of a scraper, dropped slip, wood knots and flecks of ash.
    for k in range(424):
        x=rand(-1.56,.786);y=rand(-.411,.414);r=rand(.00019,.001)
        g.tube([(x-.017,y,.86022),(x,y+.0011,.86032),(x+rand(.008,.066),y+.0017,.86022)],
               [.00007,r,.0001],R.choice([timber[1],timber[2],timber[0],cream]),4)
    for k in range(16):
        x=rand(-1.566,.849);y=rand(-.372,.365)
        for j in range(3):
            a=.026+j*.009;b=.006+j*.004
            g.tube([(x+a*cos(tau*p/28),y+b*sin(tau*p/28)+.002*sin(3*tau*p/28),.8601) for p in range(29)],
                   .00051,timber[0],5)
    g.build('作案 · 榆木模、泥团、矿料与研杵')
    _pickup()
    import artisans
    artisans.workshop()
