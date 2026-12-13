"""World space branch extensions, irregular phyllotaxis and folded leaflets."""
from random import Random
from math import sin,cos,pi,tau
from mathutils import Vector as V
from kit import Geo,mat
def enhance(sc):
 r=Random(280942);u=r.uniform
 def jitter(h):return V((u(-h,h),u(-h,h),u(-h,h)))
 def bough(path,palette,fan):
    pts=list(map(V,path))
    g.tube(pts,[.135,.091,.055,.032,.007],bark,8)
    for j in range(1,5):
        p,q=pts[j-1],pts[j]
        ax=(q-p).normalized()
        for l in range(6):
            org=p.lerp(q,(l+r.random())/6)
            s=(-1)**l
            side=V((ax.y*s,-ax.x*s,u(-.67,.65)))
            mid=org+ax*u(.22,.79)+side*u(.26,.86)
            tip=mid+ax*u(.1,.64)+side*u(.33,.96)+jitter(.38)
            g.tube([org,mid,tip],[.033,.018,.004],bark,5)
            for b in range(6):
                m=mid.lerp(tip,b/6)
                d=(side*.22+ax*u(-.26,.44)+jitter(.57)).normalized()*u(.3,.86)
                h=d*.54+jitter(.082)
                if not fan:d.z-=u(.54,1.68);h.z+=.27*d.z
                g.tube([m,m+h,m+d],[.012,.008,.002],bark,4)
                for k in range(14):
                    t=(k+r.random())/14
                    stem=m+2*(1-t)*t*h+t*t*d
                    w=k*2.399+b*1.63+j*.15+u(-.32,.32)
                    D=V((cos(w),sin(w),u(-1.42,.42) if fan else u(-1.93,-.34))).normalized()*u(.094,.198)
                    sideway=D.cross(V((u(-.7,.8),u(.2,1.1),u(.35,1)))).normalized()*D.length
                    bend=D.cross(sideway).normalized()*D.length*u(.042,.182)
                    c=r.choice(palette)
                    if fan:
                        P=stem+D*.19
                        a=[stem,stem+D*.21+sideway*.036,stem+D*.21-sideway*.036]
                        a+=[stem+D*(1.05-.39*x*x-.127*(x==0)+u(-.046,.04))+sideway*x*.574+bend*(1.-x*x) for x in [-1.,-.79,-.44,-.17,0.,.22,.51,.78,1.]]
                        g.poly(a,[(0,1,2),(2,1,3)]+[(1,i,i+1) for i in range(3,11)],c)
                    else:
                        w=sideway*u(.074,.179)
                        g.poly([stem,stem+D*.35+w,stem+D*.49+bend,stem+D*.37-w,stem+D,stem+D*.77+w*.63,stem+D*.81-w*.6],[(0,1,2),(0,2,3),(1,5,2),(2,5,4),(3,2,6),(6,2,4)],c)
 for isday in (True,False):
    if isday:
        paths=[[(-95,-137,18.93),(-93,-136.8,19.67),(-90.1,-137,20.65),(-88,-137.8,20.57),(-86.8,-136.5,19.66)],
               [(-93,-137,21.82),(-91.55,-138,22.31),(-89.01,-138.72,23.5),(-87,-139,23.57),(-84.21,-139.3,22.65)],
               [(-95,-137,21.04),(-94,-137.32,20.6),(-92,-138.42,19.47),(-90.61,-139.5,18.18),(-89.5,-139.27,17.51)]]
        colors='a85019 bd6814 d79123 e6921e e69829 ffce35 e3a92c ffe477 a07a26'.split()
    else:
        paths=[[(-135.55,166,14.88),(-136.12,165.27,14.09),(-136.67,164,13.38),(-138.5,163,13.4),(-139.15,162.6,12.9)],
               [(-136.61,163.4,14.17),(-137.67,162.63,14.45),(-138.76,161.98,14.49),(-140.26,161.42,13.74),(-141.43,160.92,14.14)]]
        colors='354b33 435c36 637742 4a6c43 385347 727641'.split()
    label='南院 | 银杏 · 叶扇' if isday else '秦淮 | 柳梢 · 细叶'
    palette=[mat(label+str(i),c,9,.64) for i,c in enumerate(colors)]
    bark=mat('树皮 · 赭褐','53392A',2,.84);g=Geo()
    for path in paths:bough(path,palette,isday)
    if not isday:
        # The trunk leans over the river. Arch the deepest whips to leave
        # a little sky above the spire as the camera passes its crown.
        def arch(x,y,z):
            floor=13.56+.254*(x+139)-.205*(y-161)+.12*sin(x*2.71)+.09*cos(y*2.14)
            dz=z-floor
            return (x,y,z+.46*((dz*dz+.24)**.5-dz))
        g.v=[arch(*pt) for pt in g.v]
    o=g.build(label);o['leaf_count']=len(paths)*4*6*6*14
    print(label,len(g.v),o['leaf_count'],flush=True)
