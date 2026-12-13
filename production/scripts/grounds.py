"""Changgan, outside the southern city wall. Axes follow the temple.
Layout of the north precinct keyed to the excavated west-east sequence,
north and south galleries and positions of the halls, not a cadastral map.
The tower is a historical interpretation. See CREDITS.md.
All measurements in m. The tower is at (0,0,0). No external geometry.
"""
from math import *
import random as _rand

# canonical name, centre x, centre y, axial depth, width, height, façade bays, rotation
HALLS = [
    ('金刚殿', -181,0,11.17,24.09,9.89,5,0),
    ('天王殿', -134,0,17.6,28.2,12.89,5,0),
    ('大殿', -55,0,36.30,53.03,22.67,9,0),
    ('观音殿',43,0,11.4,18.7,13.45,3,0),
    ('法堂',90,0,14.74,25.7,12,5,0),
    ('伽蓝殿',0,34,8.08,14.79,9.19,3,pi/2),
    ('祖师殿',0,-34,8.08,14.79,9.19,3,-pi/2),
    ('永乐碑亭',-169,-50,6.66,10.62,12.7,3,0),
    ('宣德碑亭',-169,50,6.66,10.62,12.7,3,0),
]

def river(x):
    return 155 - .094*x + .00019*x*x + 6*sin(x/74)

def gray(modern=False):
    """Massings for initial camera and horizon checks."""
    from kit import Geo,mat
    g=Geo()
    body=mat('灰模·殿身','9c9c9c')
    top=mat('灰模·屋面','797979')
    base=mat('灰模·前庭','a8a8a8')
    water=mat('灰模·水面','707070')
    g.box((0,-390,-.52),(1960,1024,1),base)
    g.box((0,605,-.52),(1960,830,1),base)
    g.box((0,156,-1.25),(1960,73,1),water)
    g.box((0,213,8),(1960,13,16),top)
    g.box((-204,155,.6),(12,86,2),body)
    if not modern:
        for name,x,y,d,w,h,bays,a in HALLS:
            g.box((x,y,.31*h),(d,w,.62*h),body,a)
            s=h*.13
            c,sn=cos(a),sin(a)
            p=[(x+u*c-v*sn,y+u*sn+v*c,z) for u,v,z in (
                (-d/2-s,-w/2-s,.56*h),(d/2+s,-w/2-s,.56*h),
                (d/2+s,w/2+s,.56*h),(-d/2-s,w/2+s,.56*h),
                (0,-w*.31,h),(0,w*.31,h))]
            g.poly(p,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5),(3,2,1,0)],top)
        for y in (-53,53):
            g.box((-3,y,2.65),(235,5,5.3),body)
    else:
        for y in (-50,50):
            g.box((-8,y,4.1),(250,33,8.2),body)
        for x in (-124,108):g.box((x,0,4.1),(30,80,8.2),body)
    for i in range(-15,16):
        for j in range(5):
            h=(10+sin(i+j)*3)*(1+(j*j*.32 if modern else 0))
            g.box((i*47,j*48+257,h/2),(33,35,h),body)
    return g.build('预演 | 宫墙、外秦淮与金陵轮廓')

# Final scene ---------------------------------------------------------------
from kit import Geo, mat, empty, Vector
S=(-1,1)
def place(g,name,parent,x=0,y=0,z=0,a=0):
    ob=g.build(name,parent)
    ob.location=(x,y,z)
    if a:ob.rotation_euler.z=a
    return ob

def face(g,p,m):
    g.poly(p,[tuple(range(len(p)))],m)

def span(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]

def loft(g,rows,m,smooth=False,reverse=False):
    k=len(rows[0]); p=[v for q in rows for v in q]
    f=[(i,i+1,i+k+1,i+k) for j in range(len(rows)-1) for i in range(j*k,j*k+k-1)]
    g.poly(p,[tuple(reversed(q)) for q in f] if reverse else f,m,smooth)

class Precinct:
    """Materials are shared, while each building, gallery and boat can move as one."""
    def __init__(self,modern):
        self.modern=modern
        self.rng=_rand.Random(143105)
        self.flora=_rand.Random(1428)
        self.u=self.rng.uniform; self.pick=self.rng.choice
        self.all=empty('长干里 | '+('遗址公园' if modern else '大报恩寺'))
        self.axis=empty('01 轴线 | 西入东行',self.all)
        self.wings=empty('02 两庑与南院',self.all)
        self.trees=empty('03 松风与堤岸',self.all)
        self.water=empty('04 外秦淮与长干桥',self.all)
        self.city=empty('05 金陵 | 城南',self.all)
        def M(n,c,*args):return mat('江南 | '+n,c,*args)
        def family(n,c,*args):return [M(n+str(i),a,*args) for i,a in enumerate(c.split())]
        self.ivory=M('青白石','cfccb9',0,.55)
        self.bases=M('阶石','9c9587',0,.63)
        self.stone=M('望柱','babaaa',0,.59)
        self.burn=M('磨砖','706f68',0,.71)
        self.slate=family('铺地','91918a 8e8e88 99968a a19d90 92918a 93938e 8e8b7e',0,.66)
        self.soil=M('园土','736b55',0,.83)
        self.lawn=M('苔','657045',9,.86)
        self.land=M('林下','475239',9,.83)
        self.bank=M('驳岸','645e54',0,.76)
        self.brick=M('城砖','636260',0,.79)
        self.deep=M('角影','342321',2,.92)
        self.shadow=M('堂奥','1a1515',2,.86)
        self.red=M('丹漆','703326',2,.38)
        self.red2=M('朱漆','8e482e',2,.38)
        self.cedar=M('杉木','573426',2,.63)
        self.earth=M('石青','344b49',2,.54)
        self.blue=M('石绿','476157',2,.50)
        self.brass=M('铜鎏','c99b53',3,.36,.63)
        self.screen=M('纱','98693f',4,.62)
        self.lamp=M('庭灯','ffad58',11,.4,0,3.2)
        self.candle=M('窗烛','ffb763',11,.5,0,.69)
        self.windows=family('远窗','ffbd7a ff9751 ffd29a e2914b',11,.5,0,.99)
        self.plaster=M('粉壁','cec6b1',0,.66)
        self.tiles=family('孔雀釉','4e5250 585657 65655e 645e58 474b4a',13,.34)
        self.tilebase=M('瓦阴','363b3d',13,.39)
        self.ridge=M('琉璃脊','7d7972',13,.32)
        self.yellow=M('黄釉','978772',13,.29)
        self.oldtiles=family('布瓦','3f434a 34393c 736d63 454448 525556 635e56 5a5955',8,.71)
        self.lime=family('街坊','b7b09d c3baa3 928773 bdb4a2 9a9184 a89b8a',0,.84)
        self.foliage=[family('枝叶'+str(i),c,9,.84) for i,c in enumerate([
           '252e28 3d4631 59633b 858849','24322f 2e3a31 425438 6d7848',
           '333422 4f5230 727039 9e9346','303629 41492e 5e633b 8a8745',
           '79451b b87420 d4992d f6c453'])]
        self.bark=M("苍皮","3b3029",2,.84)
        self.scrub=_rand.Random(16636)
        self.oil=M("临水灯","ffbc6b",11,.43,0,6.41)
        self.stream=M('外秦淮','346367',10,.17,.11)
        self.reed=M('篷毡','907455',4,.84)
        self.glass=M('展馆深色幕墙','304859',3,.23,.47)
        self.glow=family('楼窗','ebd3ab d0e2ee 99c5d9 ebb685 718ba5',12,.45,0,.63)
        self.facade=family('城市立面','485460 737170 767575 525762 636a73 404955 626362',3,.54,.26)
        self.al=M('铝灰','aaa99f',3,.41,.45)
        self.trim=M('暗框','303338',3,.45,.51)
        self.white=M('博物馆石材','c6c3b8',0,.49)

    def roof(self,g,dx,dy,z,h,scale=1,skirt=0,detail=1,green=True):
        """Four curved planes. Each tube tile stops at the corresponding hip.
        dx and dy are half-spans with ridge parallel to Y. The lower eave
        terminates against the second drum instead of running to the ridge.
        """
        if dx>dy:
            start=len(g.v)
            self.roof(g,dy,dx,z,h,scale,skirt,detail,green)
            g.v[start:]=[(-y,x,q) for x,y,q in g.v[start:]]
            return
        tile=self.tilebase if green else self.oldtiles[1]
        edge=self.ridge if green else self.oldtiles[-1]
        ribs=self.tiles if green else self.oldtiles[3:]
        cap=self.yellow if green else self.oldtiles[2]
        r=scale
        d=skirt if skirt else dx
        lift=min(d*.41,1.65*r)
        curve=min(dx*.86,6.7*r)
        full=detail>=2
        n=9 if full else (5 if detail else 3)
        def height(t,L):
            return z+h*t*(.4+.6*t)+lift*max(0,1-L/curve)**2.35*(1-t)**1.9
        # Four facets built from the eave to the high purlin.
        for axis in [0,1]:
            w,b=(dy,dx) if axis==0 else (dx,dy)
            for s in S:
                def pos(q,t,extra=0.):
                    x=s*(b-d*t)
                    zz=height(t,max(0,w-d*t-abs(q)))+extra
                    return (x,q,zz) if axis==0 else (q,x,zz)
                rev=(axis==0 and s==-1) or (axis==1 and s==1)
                # Long straight runs need only one span between the rising corners.
                def run(t,extra):
                    a=w-d*t
                    p=min(curve,a*.98)
                    k=6 if full else 3
                    return [pos(q,t,extra) for q in span(-a,-a+p,k)+span(a-p,a,k)]
                ts=span(0,.99993 if not skirt and abs(w-d)<.0001 else 1,n)
                loft(g,[run(t,0) for t in ts],tile,True,rev)
                loft(g,[run(0,-.34*r),run(0,-.10*r),run(0,0)],self.cedar,False,rev)
                g.tube(run(0,.01*r),.115*r,edge,6)
                g.tube(run(0,-.235*r),.076*r,self.red if green else self.deep,5)
                if full:
                    g.tube(run(0,-.135*r),.026*r,self.brass,5)
                    g.tube(run(0,-.38*r),.07*r,self.earth,5)
                # Tile ribs are semicircular in section. One broad local
                # tessellation per row avoids a working object for each tile.
                if detail:
                    count=max(2,round(2*w/(.37 if full else .53)))
                    step=w*2/count
                    rr=min(.102*r,.241*step)
                    cols=[(-rr,0),(0,rr),(rr,0)] if not full else [(-rr,0),(-rr*.66,.83*rr),(.1*rr,rr),(rr*.8,.65*rr),(rr,0)]
                    for i in range(count):
                        q=(i+.5)*step-w
                        tmax=min(1,(w-abs(q)-rr)/d)
                        div=max(1,round(n*tmax))
                        loft(g,[[pos(q+v,t,dz+.015*r) for v,dz in cols] for t in span(0,tmax,div)],self.pick(ribs),True,rev)
                        if full:
                            x,y,f=pos(q,0,.015*r)
                            center=(x+s*.06*r,y,f) if axis==0 else (x,y+s*.06*r,f)
                            against=(x+s*.15*r,y,f) if axis==0 else (x,y+s*.15*r,f)
                            g.rod(center,against,rr*1.15,edge,6)
                if axis==0:
                    for sy in S:
                        path=[pos(sy*(w-t*d),t,.11*r) for t in span(0,1,n)]
                        g.tube(path,.245*r,edge,7)
                        g.tube([(x,y,u+.17*r) for x,y,u in path],.104*r,cap,6)
                        x,y,t=path[0]
                        g.tube([(x,y,t),(x+s*.34*r,y+sy*.34*r,t+.26*r),(x+s*.5*r,y+sy*.5*r,t+.58*r)],
                              [.2*r,.12*r,.03*r],cap,6)
                        if detail:
                            for j in range(4 if full else 2):
                                v=(.45+.49*j)*r/d
                                if v>.72:break
                                x,y,t=pos(sy*(w-v*d),v,.35*r)
                                g.ball((x,y,t+.07*r),(.11*r,.13*r,.2*r),cap,6,4)
                                g.ball((x+s*.092*r,y+sy*.092*r,t+.235*r),.09*r,edge,5,3)
        if not skirt:
            w=dy-dx; q=z+h
            if w>.3:
                for a,b,c,m in [(.13,.42,.38,edge),(.32,.55,.09,cap),(.42,.38,.14,edge)]:
                    g.box((0,0,q+a*r),(b*r,w*2+.32*r,c*r),m)
                for s in S:
                    g.tube([(0,s*(w-.8*r),q+.3*r),(0,s*w,q+.6*r),(0,s*(w+.31*r),q+1.18*r),(0,s*(w+.25*r),q+1.55*r),(0,s*(w-.09*r),q+1.71*r)],
                           [.34*r,.44*r,.28*r,.18*r,.028*r],edge,8)
                    g.ball((0,s*(w-.1*r),q+.63*r),(.32*r,.48*r,.41*r),cap,8,5)
                    if full:
                        for j in range(4):
                            g.tube([(0,s*(w+j*.06*r),q+(.57+.15*j)*r),(0,s*(w+(.65+.04*j)*r),q+(.72+.23*j)*r)],
                                    [.13*r,.02*r],edge,5)
            else:
                g.rod((0,0,q-.08*r),(0,0,q+1.44*r),.32*r,cap,8,.03*r)
                g.ball((0,0,q+.87*r),.29*r,cap,10,5)

    def rails(self,g,x0,y0,x1,y1,z,n,stone=True):
        a=atan2(y1-y0,x1-x0); l=hypot(x1-x0,y1-y0)
        v,h=(self.ivory,self.stone) if stone else (self.red2,self.red)
        for dz,w,high in [(.25,.19,.27),(.62,.16,.11),(.79,.19,.14)]:
            g.box(((x0+x1)*.5,(y0+y1)*.5,z+dz),(l,w,high),h,a)
        for i in range(n+1):
            x=x0+(x1-x0)*i/n; y=y0+(y1-y0)*i/n
            g.box((x,y,z+.52),(.244,.244,1.04),v,a)
            if stone:
                g.rod((x,y,z+1.02),(x,y,z+1.23),.159,v,6,.066)

    def shell(self,g,dx,dy,z,top,nx,ny,r,mode='room',detail=1):
        """Layered beams, interlocking bracket arms, vermilion columns,
        lattice doors, windows recessed one bay behind the outer gallery."""
        h=top-z
        if mode=='room':
            a,b=dx-1.5*r,dy-1.5*r
            g.box((0,0,z+h/2),(2*a,2*b,h),self.deep)
            for s in S:
                g.box((0,s*b,z+h*.45),(2*a,.17,h*.90),self.plaster)
                for x in span(-a,a,nx):
                    g.box((x,s*b,z+h*.44),(.24*r,.32*r,h*.89),self.red)
                step=2*b/ny
                for k in range(ny):
                    y=-b+(k+.5)*step
                    g.box((s*a,y,z+h*.44),(.15,step-.08,h*.87),self.red)
                    m=self.candle if self.rng.random()<.47 else self.screen
                    f=z+.53*h
                    g.box((s*(a+.095),y,f),(.085,step-.33,.43*h),m)
                    for u in span(-.435*step,.435*step,8 if detail==2 else 4):
                        g.box((s*(a+.16),y+u,f),(.09,.076,.459*h),self.cedar)
                    for u in [-.21,-.043,.043,.21]:
                        g.box((s*(a+.16),y,f+u*h),(.086,step-.25,.087),self.cedar)
                for u in span(-b,b,ny):
                    g.box((s*(a+.11),u,z+.424*h),(.3,.23,h*.845),self.red2)
        elif mode=='stele':
            g.box((0,0,z+3.3),(1.23,3.46,6.6),self.brick)
            g.box((0,0,z+6.3),(1.5,3.75,.65),self.stone)
            g.ball((0,0,z+.45),(2,2.6,.91),self.brick,12,6)
        else:
            g.box((0,0,z+h*.83),(1.8*dx,1.8*dy,h*.20),self.red)
            for sy in S:
                g.box((0,sy*dy*.68,z+h*.43),(1.8*dx,dy*.56,h*.84),self.red)
        for axis in (0,1):
            w,dep,n=(dy,dx,ny) if not axis else (dx,dy,nx)
            for s in S:
                def at(d,y,z):
                    return (y,s*d,z) if axis else (s*d,y,z)
                def box(d,y,f,dz,wz,hz,ma):
                    g.box(at(d,y,f),(wz,dz,hz) if axis else (dz,wz,hz),ma)
                for k,y in enumerate(span(-w,w,n)):
                    if axis and k in (0,n):continue
                    g.rod(at(dep,y,z),at(dep,y,top-.73*r),.302*r,self.red,12,.26*r)
                    if z<6:g.rod(at(dep,y,z),at(dep,y,z+.33*r),.481*r,self.stone,9,.38*r)
                    g.rod(at(dep,y,top-1.57*r),at(dep,y,top-1.43*r),.329*r,self.brass,9)
                    for j in range(3 if detail>0 else 1):
                        f=top-(1.11-.26*j)*r
                        box(dep+r*j*.31,y,f,.77*r,(.88+j*.61)*r,.27*r,self.earth if j!=1 else self.red2)
                        box(dep+(.23+j*.32)*r,y,f+.09*r,1.17*r,.32*r,.26*r,self.blue)
                    if detail and k<n and k%2==0:
                        p=at(dep+.53*r,y+w/n,top-1.84*r)
                        g.rod(p,at(dep+.53*r,y+w/n,top-.72*r),.028,self.cedar,5)
                        g.ball(p,(.18*r,.18*r,.29*r),self.lamp,8,4)
                for offset,v,d,h2,m in [(0,1.38,.46,.31,self.red2),(.03,1.16,.5,.105,self.brass),(.23,.92,.52,.24,self.earth),(.84,.53,.59,.22,self.red),(1.18,.38,.51,.13,self.blue)]:
                    box(dep+offset*r,0,top-v*r,d*r,2*w+2*r,h2*r,m)
        g.box((0,0,top-.2*r),(dx*2+2.75*r,dy*2+2.75*r,.42*r),self.deep)

    def hall(self,name,x,y,d,w,h,bays,a):
        g=Geo();dx=d/2;dy=w/2
        main=name=='大殿'; tall='碑亭' in name
        z=h*(.129 if main else .091); r=max(.63,min(h/15,1.32))
        # stone terraces and stair runs at both ends, subordinate to the
        # actual hall dimensions. The principal east landing faces the pagoda.
        A=dx+2*r; B=dy+2*r
        if main:A+=1.63
        for f,side,ht,m in [(.44,.28,.89,self.bases),(.12,.52,.18,self.burn),(.82,.48,.13,self.stone),(.952,.71,.10,self.ivory)]:
            g.box((0,0,z*f),(2*A+side,2*B+side,z*ht),m)
        for s in S:
            stairs=round(z/.162)
            run=(30.45-A) if main and s==1 else stairs*.336
            sw=11.0 if main else w*.39
            for i in range(stairs):
                q=z*(1-i/stairs)
                g.box((s*(A+.13+run*(i+.5)/stairs),0,q/2),(run/stairs+.013,sw,q),self.stone)
            for sy in S:
                g.box((s*(A+.13+run*.5),sy*sw*.5,z*.54),(hypot(run,z),.45,.43),self.ivory,(0,s*atan(z/run),0))
                if main or bays>=5 or name=='观音殿':
                    self.rails(g,s*A,sy*(sw/2+.2),s*A,sy*B,z,round((B-sw/2)/2.55))
            if main or bays>=5 or name=='观音殿':
                self.rails(g,-A,s*B,A,s*B,z,round(A*.8))
        mode='stele' if tall else ('gate' if name in ('金刚殿','天王殿') else 'room')
        e=h*(.42 if main else .68 if tall else .615)
        self.shell(g,dx,dy,z,e,5 if main else 3,bays,r,mode,2 if main else 1)
        if main:
            self.roof(g,dx+3.1,dy+3.1,e,3.28,r,8.46,2)
            dx-=5.3;dy-=5.3
            g.box((0,0,e+1.81),(dx*2,dy*2,3.78),self.red)
            e2=h*.659
            self.shell(g,dx+.12,dy+.12,e+3.04,e2,3,7,.95,'room',1)
            self.roof(g,dx+2.49,dy+2.49,e2,h-e2-.66,1.18,0,2)
        else:
            self.roof(g,dx+2.43*r,dy+2.43*r,e,h-e-.45*r,r,0,1)
        place(g,'明 | '+name,self.axis,x,y,0,a)

    def gallery(self,name,x,y,length,angle=0,green=True):
        g=Geo()
        g.box((0,0,.17),(5.2,length,.41),self.bases)
        g.box((0,0,1.99),(.27,length,3.23),self.plaster)
        g.box((0,0,3.68),(4.68,length,.48),self.deep)
        n=round(length/3.85)
        for s in S:
            for j,b in enumerate(span(-length/2,length/2,n)):
                g.rod((s*1.94,b,.36),(s*1.94,b,3.65),.144,self.red,7)
                g.box((s*1.94,b,3.31),(.77,.74,.21),self.blue)
                g.box((s*2.26,b,3.54),(.69,1.28,.17),self.red2)
                if not j%4 and green:
                    g.ball((s*2.24,b,2.96),(.14,.14,.27),self.lamp,6,4)
                if j<n and green:
                    g.box((s*.15,b+length/n*.5,2.1),(.064,length/n*.75,1.83),self.screen)
            g.box((s*1.97,0,3.16),(.38,length+.11,.26),self.red)
            g.box((s*1.97,0,3.39),(.4,length+.24,.12),self.brass)
        self.roof(g,3.1,length/2+.76,3.89,1.85,.61,0,0,green)
        place(g,name,self.wings,x,y,0,angle)

    def sidehouse(self,g,x,y,d,w,h,angle=0,green=False):
        b=len(g.v)
        g.box((0,0,.24),(d+1.22,w+1.69,.56),self.bases)
        g.box((0,0,h*.5),(d-1.09,w,h),self.plaster)
        for i in S:
            for q in span(-w*.47,w*.47,round(w/4)):
                g.box((i*d*.5,q,h*.44),(.3,.3,h*.93),self.red)
            g.box((i*d*.5,0,h-.43),(.47,w+.25,.58),self.red if green else self.cedar)
            for q in span(-w*.36,w*.36,round(w/4)-1):
                g.box((i*(d*.5-.515),q,h*.53),(.096,2.25,h*.45),self.red)
                g.box((i*(d*.5-.432),q,h*.61),(.085,1.8,h*.25),self.candle if self.u(0,1)>.62 else self.cedar)
        self.roof(g,d*.5+1.45,w*.5+1.74,h,d*.39,.67,0,0,green)
        c,s=cos(angle),sin(angle)
        g.v[b:]=[(x+a*c-b*s,y+a*s+b*c,h) for a,b,h in g.v[b:]]

    def riverbank(self):
        # Gently meandering water, with the narrowed reach of Jubaomen bridge.
        g=Geo()
        xs=span(-1240,1240,310)
        xx=-204;yy=river(xx)
        def edge(x,s):
            w=34+3*sin(x/48)+2*cos(x/27)
            if not self.modern:w-=14*exp(-((x-xx)/36)**2)
            return river(x)+s*w
        rows=[[(x,edge(x,s),-1.98) for x in xs] for s in S]
        loft(g,rows,self.stream)
        for s in S:
            def strip(dist,z):
                return [(x,edge(x,s)+s*dist,z) for x in xs]
            loft(g,[strip(-.06,-2.5),strip(.74,-.11)],self.bank,False,s<0)
            loft(g,[strip(.74,-.11),strip(4,-.045),strip(7,-.08)],self.bases if self.modern else self.soil,False,s<0)
            loft(g,[strip(7,-.08),[(x,s*1400,-.1) for x in xs]],self.land,False,s<0)
            g.tube(strip(.72,-.02),.124,self.stone,5)
        place(g,'秦淮 | 水面与条石驳岸',self.water)
        # Deck and spans. Five masonry arches are an inference from the earlier span.
        g=Geo()
        if self.modern:
            g.box((0,0,1.13),(21.96,98.8,1.7),self.bases)
            for y in span(-49.4,49.4,8):g.box((0,y,-1.31),(20,1.18,3.49),self.brick)
            for s in S:
                g.box((10.6*s,0,2.45),(.42,98.8,1.07),self.stone)
                g.box((0,56*s,1),(21.96,14,1.5),self.bases,(s*-.136,0,0))
        else:
            for j in range(-2,3):
                v=j*9.9;rise=4.4-abs(j)*.7
                path=span(-pi/2,pi/2,14)
                Y=[(v+4.26*sin(a),-1.54+rise*cos(a)) for a in path]
                loft(g,[[(-5.28,y,z),(5.28,y,z)] for y,z in Y],self.bank,False,True)
                for s in S:
                    loft(g,[[(5.28*s,y,z),(5.28*s,y,4.51-.0039*y*y)] for y,z in Y],self.stone,False,s<0)
                    g.tube([(5.28*s,y,z+.18) for y,z in Y],.287,self.ivory,6)
            for y in span(-24.75,24.75,5):
                z=4.51-.0039*y*y
                g.box((0,y,(z-2.6)/2),(10.56,1.44,z+2.6),self.bases)
            Y=[(y,4.51-.0039*y*y) for y in span(-34,34,24)]
            loft(g,[[(-5.37,y,z),(5.37,y,z)] for y,z in Y],self.bases)
            for s in S:
                for y,z in Y:g.box((s*5.23,y,z+.58),(.32,.32,1.18),self.ivory)
                for h in (.49,.92):
                    g.tube([(s*5.23,y,z+h) for y,z in Y],.139,self.stone,5)
        place(g,'长干桥 | '+('八跨' if self.modern else '石拱推演'),self.water,xx,yy)
        # Low canopy skiffs: curved hull, swept bamboo awning, bow light.
        for j,(x,dist) in enumerate([(-116,15),(-56,-17),(-21,-14),(11,22),(91,-28),(88,18),(144,-17),(198,-11),(313,4),(-307,-3)]):
            if self.modern and j not in (2,6):continue
            g=Geo(); length=self.u(4.4,6.86)
            a=span(-1,1,15)
            levels=[(.08,-.61),(.83,-.11),(1,.39),(.81,.41)]
            for s in S:
                row=[[(v*length,s*b*1.44*(1-.81*v**4),z+.64*v**4) for v in a] for b,z in levels]
                loft(g,row,self.cedar,False,s>0)
                g.tube(row[-1],.07,self.red2,5)
            loft(g,[[(v*length,s*1.23*(1-.81*v**4),.36+.64*v**4) for v in a] for s in S],self.bases)
            rows=[[(v*length,1.23*sin(f),.5+1.58*cos(f)) for f in span(-pi/2,pi/2,9)] for v in span(-.51,.4,5)]
            loft(g,rows,self.reed,False,True)
            for row in rows:g.tube(row,.047,self.cedar,5)
            # Short awnings over split bamboo mats, with hoop ribs and a small
            # wick light on a crook. The ferryman leans forward on the sweep.
            for v in span(-.95,.95,27):
                g.box((v*length,0,.397+.64*v**4),(.067*length,2.42*(1-.81*v**4),.048),self.cedar)
            for s in S:
                for k in range(3):
                    g.tube([(v*length,s*(1.45-.13*k)*(1-.81*v**4),.379-.17*k+.64*v**4) for v in a],.041,self.deep,5)
                for zz in (.76,1.19,1.56):
                    g.rod((-.512*length,1.238*sqrt(1-((zz-.5)/1.58)**2)*s,zz),(.4*length,1.239*sqrt(1-((zz-.5)/1.58)**2)*s,zz),.032,self.deep,5)
                g.box((-.056*length,s*1.22,.56),(.93*length,.072,.23),self.cedar)
            for t in span(-1.54,1.54,28):
                g.rod((-.51*length,1.238*sin(t),.517+1.585*cos(t)),(.40*length,1.238*sin(t),.517+1.585*cos(t)),.017,self.cedar,4)
            x0=.66*length
            g.tube([(x0,0,.49),(x0-.04,0,2.19),(x0+.015,0,2.45),(x0+.21,0,2.58),(x0+.46,0,2.57),(x0+.58,0,2.43),(x0+.58,0,2.26)],[.059,.039,.032,.028,.027,.026,.019],self.deep,7)
            g.ball((x0+.58,0,1.957),(.211,.211,.32),self.oil,12,7)
            for s in S:g.rod((x0+.58,0,1.92+s*.28),(x0+.58,0,1.92+s*.35),.145,self.deep,9)
            if not self.modern:
                bx=-length*.737
                cloth=mat('江南 | 舟子青衣','313339',4,.81)
                g.rod((bx,0,.76),(bx+.05,.02,1.54),.31,cloth,12,.18)
                g.rod((bx+.025,0,1.33),(bx+.15,.034,1.91),.18,cloth,12,.239)
                g.rod((bx+.094,-.01,1.53),(bx+.111,-.01,1.63),.212,self.deep,12)
                g.ball((bx+.21,.069,2.094),(.135,.137,.17),self.cedar,9,5)
                g.rod((bx+.197,.075,2.19),(bx+.15,.05,2.44),.444,self.reed,17,.048)
                g.rod((bx+.197,.075,2.172),(bx+.197,.075,2.20),.43,self.deep,17)
                def sweep(t):return (bx+.79-3.67*t,.317+1.89*t,2.127-2.356*t)
                g.rod(sweep(0),sweep(1),.049,self.cedar,7)
                g.rod(sweep(.75),sweep(.98),.084,self.deep,7,.136)
                for s in S:
                    g.rod((bx+.04,0,1.21),(bx+s*.26,s*.17,.565),.117,cloth,8,.087)
                    g.ball((bx+s*.26,s*.17,.619),(.173,.09,.063),self.deep,7,4)
                    g.tube([(bx+.12,s*.19,1.848),(bx+.067+.14*s,s*.29,1.51),sweep(.166+.081*s)],[.172,.139,.076],cloth,7)
            # Very narrow modeled wakes trail just above the river level.
            glint=mat('江南 | 浪花','426370',3,.31,.21)
            for s in S:
                for k in range(3):
                    path=[(length*(.74-2.8*t),s*(1.09+1.98*t+.49*k+.41*sin(5.4*t)),.048+.017*sin(5.4*t)) for t in span(.089*k,1-.087*k,23)]
                    g.tube(path,[.018+.028*sin(pi*i/23) for i in range(24)],glint,3)
            o=place(g,'灯舟 | %02d'%j,self.water)
            for k in range(10):
                off=3.1*k*(1 if j%3 and j!=4 else -1)
                a=x+off
                o.location=(a,river(a)+dist,-1.99+.032*sin(k*2.4))
                o.rotation_euler=(.023*sin(k*1.2),0,atan2(river(a+2)-river(a),2)+(pi if j%3==0 or j==4 else 0))
                o.keyframe_insert('location',frame=1+24*(35+10*k))
                o.keyframe_insert('rotation_euler',frame=1+24*(35+10*k))

    def strand(self):
        # Masonry footing, low landing steps and weeping willows. All offsets
        # are measured in the original river coordinates.
        rr=_rand.Random(10331);u=rr.uniform
        def bank(x):
            return river(x)-34-3*sin(x/48)-2*cos(x/27)+(0 if self.modern else 14*exp(-((x+204)/36)**2))
        def incline(x):
            return atan2(bank(x+.5)-bank(x-.5),1)
        stone=[mat('江南 | 潮痕'+str(i),c,0,.85) for i,c in enumerate(('383c3a','4a4640','545048','736958','56524b','514c46','69665c','777266','67625a'))]
        g=Geo()
        for row in range(5):
            x=-151+u(-1,1)
            while x<202:
                w=u(.96,2.57);x+=w*.5
                y=bank(x)-.63+row*.119+u(-.052,.052)
                g.box((x,y,-.15-.415*row),(w-.024,1.12,.398),rr.choice(stone[max(0,3-row):9-row]),incline(x))
                x+=w*.5
        for i in range(-19,21):
            x=i*17
            if abs(x+204)<24:continue
            y=bank(x)-1.35

            m=self.trim if self.modern else self.cedar
            g.box((x,y,.213),(.56,.56,.46),self.bases)
            g.box((x,y,1.04),(.14,.14,1.53),m)
            g.box((x,y,1.87),(.458,.458,.574),self.oil)
            for s in S:
                g.box((x,y,1.875+.342*s),(.63,.63,.095),m)
                for d in S:g.box((x+.224*s,y+.224*d,1.879),(.05,.05,.63),m)
            if not self.modern:g.rod((x,y,2.22),(x,y,2.534),.456,m,8,.06)
        for i in range(186):
            x=u(-143,170)
            if abs(x+109)<7:continue
            y=bank(x)-u(.75,3.7)
            if i%3==0 and x>-92:
                for n in range(5):
                    self.crown(g,x+u(-1.5,1.5),y+u(-.74,.74),u(.19,.46),u(.48,1.31),u(.52,1.07),rr.choice(self.foliage[:3]),0)
            if abs(x)>156 or i%3:continue
            for j in range(16):
                ox=x+u(-.84,.84);oy=bank(ox)-u(.09,.52)
                h=u(.49,1.36)
                for n in range(4):
                    w=u(-.37,.37);l=u(.03,.39)
                    face(g,[(ox,oy,-.16),(ox+.098,oy,.22),(ox+w,oy+l,h)],rr.choice(self.foliage[0]))
        place(g,'石塘 | 叠砌、菖蒲与沿河风灯',self.water)
        if not self.modern:
            g=Geo();gate=-109.;y0=bank(gate)-8.3
            def wall(x):return bank(gate+x)-8.3
            for start,end in [(-66,-3.1),(3.1,306)]:
                xs=span(start,end,round((end-start)/2.7))
                for rise,width,height,m in [(2.5,1.06,5.07,self.plaster),(.42,1.27,.89,self.brick),(5,1.48,.27,self.oldtiles[2]),(5.21,2.12,.27,self.oldtiles[1]),(5.47,1.17,.264,self.oldtiles[4])]:
                    for x1,x2 in zip(xs,xs[1:]):
                        x=(x1+x2)*.5
                        g.box((x,wall(x),rise),(x2-x1+.043,width,height),m,atan2(wall(x2)-wall(x1),x2-x1))
                for x in span(start,end,round((end-start)/8.17)):
                    g.box((x,wall(x),2.51),(.83,1.48,5.28),self.lime[3])
                    g.box((x,wall(x),.55),(1.14,1.67,1.12),self.brick)
                for x in span(start,end,round((end-start)/.33)):
                    g.rod((x,wall(x)+1.09,5.34),(x,wall(x)+.125,5.65),.102,self.oldtiles[5],4)
            split=len(g.v)
            for s in S:
                g.box((s*4.1,y0,3.89),(3.92,2.84,7.87),self.lime[0])
                g.box((s*4.1,y0,.51),(4.02,3.13,1.06),self.bank)
                g.rod((s*3.63,y0+1.71,3.44),(s*3.63,y0+2.41,3.44),.065,self.cedar,6)
                g.ball((s*3.63,y0+2.41,2.95),(.346,.346,.532),self.oil,9,6)
                for off in (-.46,.46):
                    g.rod((s*3.63,y0+2.41,2.95+off),(s*3.63,y0+2.41,3.03+off),.247,self.deep,7)
                g.box((s*2.319,y0+1.475,1.84),(.43,.339,3.69),self.bases)
                g.box((s*2.071,y0,2.43),(.245,2.89,4.91),self.red)
            arc=[(2.18*sin(t),3.61+2.18*cos(t))for t in span(-pi/2,pi/2,22)]
            loft(g,[[(x,y0-1.42,z),(x,y0+1.42,z)]for x,z in arc],self.bases)
            for side in S:loft(g,[[(x,y0+side*1.42,z),(x,y0+side*1.42,7.81)] for x,z in arc],self.lime[0])
            g.tube([(x*1.104,y0+1.441,z+.166) for x,z in arc],.242,self.bases,6)
            g.v[split:]=[(x,y,z*.738) for x,y,z in g.v[split:]]
            for j in range(15):
                g.box((0,y0+5.56+j*.46,-.064-j*.14),(5.32,.58,.202),self.slate[j%5])
            for s in S:
                g.box((s*2.863,y0+8.71,-.804),(.467,7.56,.54),self.bank,(-.291,0,0))
                g.box((s*2.96,y0+4.562,.59),(.746,.746,1.23),self.bases)
                g.box((s*2.96,y0+4.562,1.51),(.43,.43,.57),self.oil)
                g.box((s*2.96,y0+4.562,1.844),(.674,.674,.134),self.cedar)
            place(g,'临河 | 月门与石矶（意向）',self.water,gate)
            g=Geo();self.roof(g,3.14,7.45,5.75,1.96,.72,0,1,False)
            place(g,'临河 | 灰陶门脊',self.water,gate,y0,0,pi/2)
        # Whips descend from independent forked boughs. A fan of leaflets
        # grows at each internode along a gravity-curved spline.
        g=Geo()
        willow=[mat('江南 | 垂丝'+str(i),c,9,.81) for i,c in enumerate(('29362a','485133','525b36','6e743e','777f48'))]
        for idx,x in enumerate([-135,-122,-94,-73,-39,-17,19,26,74,105,127,161]):
            if self.modern and x in (19,26):x-=8.65
            y=bank(x)-2.91
            h=u(5.6,8.61);dx=u(-2.5,2.5)
            g.tube([(x,y,-.1),(x+.41*dx,y+.9,h*.21),(x+.64*dx,y+.814,h*.48),(x+dx,y+1.4,h*.76)],[.42,.37,.267,.147],self.bark,8)
            for j in range(10):
                a=j*2.4+u(-.32,.32)
                d=u(.24,.53)*h
                bx=x+dx+cos(a)*d;by=y+1.4+sin(a)*d;bz=h*u(.617,1.07)
                g.tube([(x+.64*dx,y+.814,h*.48),(x+dx+cos(a)*d*.51,y+1.4+.47*sin(a)*d,bz*.88),(bx,by,bz)],[.189,.113,.032],self.bark,6)
                self.crown(g,bx,by,bz,1.87,1.36,self.foliage[0],1)
                for k in range(16):
                    c,s=cos(a+k*2.4),sin(a+k*2.4)
                    dx0=u(.26,1.74)
                    drop=(bz+1.61)*u(.62,.97)
                    def P(t):
                        r=dx0*(1+.23*sin(t*pi*.81))+.14*cos(t*6.7+a)+.22*t
                        return bx+c*r,by+s*r,bz+.43-drop*t
                    points=[(bx,by,bz)]+[P(t) for t in span(.011,1,10)]
                    g.tube(points,.024,rr.choice(willow[:3]),3)
                    verts=[];faces=[]
                    for l in range(31):
                        t=(l+u(-.25,.25))/31
                        X,Y,Z=P(t);b=l*2.4+a
                        length=u(.08,.44);z=-u(.17,.69);w=u(.05,.146)
                        i=len(verts)
                        verts.extend([(X,Y,Z),(X+sin(b)*w,Y+cos(b)*w,Z+z*.28),(X+cos(b)*length,Y-sin(b)*length,Z+z)])
                        faces.append((i,i+1,i+2))
                    g.poly(verts,faces,rr.choice(willow))
        place(g,'临河 | 绛柳垂丝',self.trees)

    def ginkgo(self):
        # A mature tree in a southern court. Forks carry short spurs. Individual
        # fan-shaped leaves open at different angles around the petiole.
        rr=_rand.Random(9714)
        u=rr.uniform
        g=Geo()
        ochre=[mat('江南 | 鸭脚叶'+str(i),m,9,.78) for i,m in enumerate(('9f571f','c87a24','d9982a','e9ac30','f3bf46','f1ce58'))]
        g.tube([(-103,-139,0),(-101,-139,8),(-101,-138,13),(-99,-138,17),(-99,-139,24),(-101,-139,30)],[1.51,.91,.746,.72,.611,.277],self.bark,11)
        def arm(a,b,c,rad):
            a,b,c=map(Vector,(a,b,c))
            g.tube([a,b,b.lerp(c,.61)+Vector((0,.23,.29)),c],[rad,.58*rad,.32*rad,.016],self.bark,8)
            def offset(r):
                return Vector((u(-r,r),u(-r,r),u(-r,r)))
            for j in range(12):
                t=j/12
                p=b.lerp(c,t)
                q=p+offset(1.32)+Vector(((1.32 if c.x>b.x else -1.28),.11,.21))
                e=q+offset(.94)+Vector(((.91 if c.x>b.x else -.91),.06,-.14))
                g.tube([p,q,e],[.069,.048,.021],self.bark,6)
                for i in range(7):
                    base=q.lerp(e,i/7)
                    tip=base+offset(.71)+Vector((.17,0,-.14))
                    g.tube([base,base.lerp(tip,.54)+offset(.07),tip],[.023,.016,.006],self.bark,4)
                    for k in range(16):
                        petiole=base.lerp(tip,(k+.47)/16)+offset(.05)
                        a=k*2.4+u(-.32,.32)
                        size=u(.107,.213)
                        d=Vector((cos(a),sin(a),u(-1.31,.82))).normalized()*size
                        w=d.cross(Vector((u(-.9,.9),u(-.8,.8),1))).normalized()*size*.76
                        fold=d.cross(w).normalized()*.022
                        v=[petiole,petiole+d*.71-w*.77,petiole+d-w*.48,petiole+d*.91+fold,petiole+d+w*.48,petiole+d*.71+w*.77]
                        g.poly(v,[(0,1,2),(0,2,3),(0,3,4),(0,4,5)],rr.choice(ochre))
        arm((-99,-138,17),(-95,-137,22.64),(-90.8,-137.7,26.29),.47)
        arm((-99,-139,24),(-93,-137,26.1),(-88.1,-138.4,27.86),.347)
        arm((-99,-139,24),(-93,-141,28.4),(-86.1,-139,29.0),.37)
        arm((-99,-138,17),(-94,-134,24.5),(-90,-133,28.9),.42)
        arm((-99,-139,24),(-95,-137,25.16),(-92,-137.4,22.8),.29)
        arm((-101,-139,30),(-97,-137,31.0),(-89,-137,30.74),.311)
        for i in range(101):
            a=i*2.4
            self.crown(g,-100+u(1,4.3)*cos(a),-139+u(1,5.4)*sin(a),u(20,32),2.33,1.68,self.foliage[4],1)
        g.v=[(x,y,z*.836)for x,y,z in g.v]
        place(g,'南院 | 散金银杏',self.trees)
        # Overhanging camphor at the east end of the shoreline. A broader
        # spread of finer terminal twigs encloses the far corner of the water.
        g=Geo()
        ochre=self.foliage[0]
        g.tube([(92,111,-.1),(91,112,8),(91,113,12.4),(89,116,16.8),(87,121,22.1),(86,121,27.8)],[1.23,1,.81,.69,.51,.27],self.bark,11)
        arm((89,116,16.8),(86,120,21.6),(82,125,23.3),.4)
        arm((87,121,22.1),(81,122,24.5),(76,122,24.1),.33)
        arm((87,121,22.1),(82,123,25.7),(72,126,25.6),.42)
        arm((86,121,27.8),(79,121,26.4),(70,124,26.3),.33)
        arm((87,121,22.1),(86,122,19.5),(84,124,17.4),.34)
        for k in range(69):
            self.crown(g,u(83,95),u(116,123),u(18,28),2.3,1.72,self.foliage[0],1)
        place(g,'水际 | 探樟',self.trees,11.5,-1.5)

    def canopy(self):
        # A second, intermediate screen of garden trees. The corner opens
        # to the tower. No branches intersect the wall or the river steps.
        r=_rand.Random(143122)
        g=Geo()
        if not self.modern:
            for x,y,h in [(-82,-63,22),(-89,-64,16.91),(-73,-62,14.31),(-48,-63,12.4),(-22,-62,15.5),(34,-61,16),(-66,40,18.6),(-38,39,19),(44,37,21),(12,66,17.68),(77,59,17.67),(65,98,12.22),(71,95,15.02),(60,95,9.9),(27,96,15.06),(23,95,12.97)]:
                self.tree(g,x,y,h,2,False,x in (-48,34,-38,82))
        else:
            for x in range(-26,118,4):
                if 20<x<38:continue
                self.tree(g,x,r.uniform(81,97),r.uniform(5.71,13.45),2)
            for x in range(1,98,5):
                self.tree(g,x,r.uniform(103,108),r.uniform(1.54,4.81),1)
        place(g,'松风 | 庭荫与水杉',self.trees)

    def grounds(self):
        g=Geo()
        g.box((-26,0,-.22),(321,177,.365),self.soil)
        for x,d in [(-169.6,17.8),(-12.25,290.5)]:
            g.box((x,0,-.092),(d,156,.164),self.slate[1])
        # Narrow central court watercourse, interrupted at the bridge.
        g.box((-159,0,-.023),(3,170,.021),self.stream)
        for x in [-160.74,-157.26]:g.box((x,0,.05),(.48,170,.18),self.ivory)
        for y in (-23,0,23):
            w=7.45 if y==0 else 3.9
            for s in S:
                g.box((-159+s*2.6,y,.29),(5.4,w,.31),(self.ivory),(0,s*.165,0))
                for i in range(6):g.box((-159+s*i,y+w*.48,.94-.15*i),(.21,.21,1),self.stone)
            for s in S:
                g.tube([(-159+j,y+s*w*.48,1.59-abs(j)*.153) for j in (-5,0,5)],.102,self.stone,6)
        # Stone avenue, orthogonal joints and seasonal planting beds.
        g.box((-27.5,0,-.009),(252,2.55,.06),self.stone)
        for s in S:
            g.box((-14,s*24,-.031),(283,3.72,.097),self.bases)
            g.box((-9,s*45,-.007),(258,4.2,.052),self.bases)
            g.box((s*23,0,.009),(3.92,94,.052),self.stone)
            for x in [-127,-102,-83,-19,19,47,77,107]:
                for y in [16.8,35]:
                    if self.modern or x<-108 or (x==-83 and y<30):continue
                    g.box((x,s*y,.076),(8.1,8.1,.22),self.bases)
                    g.box((x,s*y,.146),(7.62,7.62,.141),self.lawn)
        for i in range(-14,15):
            for j in range(-16,16):
                if (i*1.41)**2+(j*1.17)**2<141:continue
                if self.modern or abs(i)>11 and abs(j)>10:continue
                if abs(j)<2:continue
                x=i*1.41+(j%2)*.705;y=j*1.17
                face(g,[(x+u,y+v,.005) for u,v in [(-.692,-.571),(.692,-.571),(.692,.571),(-.692,.571)]],self.pick(self.slate))
        place(g,'长干 | 御道与香水河',self.axis)

    def traditional(self):
        for a in HALLS:self.hall(*a)
        g=Geo()
        for s in S:
            self.gallery('南画廊' if s<0 else '北画廊',-6,52*s,229,pi/2)
            self.gallery('两庑',113,s*26,45,0,False)
            self.sidehouse(g,-132,33*s,9.1,19,5.3,0,True)
            self.sidehouse(g,-132,64*s,8.42,20.76,5.1,0,False)
            for x in [-101,-60,-18,24,66,104]:
                self.sidehouse(g,x,s*73,10.2,self.u(23,31),self.u(4.6,6.1),pi/2,False)
            for x in [-181,127]:
                g.box((x,s*49,1.8),(.84,73,3.65),self.plaster)
                g.box((x,s*49,3.67),(1.38,73,.37),self.oldtiles[0])
            g.box((-27,s*85,1.75),(308,.81,3.53),self.plaster)
            g.box((-27,s*85,3.6),(308,1.39,.36),self.oldtiles[0])
        place(g,'长廊外 | 附属配殿、院墙',self.wings)
        for y in [-111,-153,-206]:
            g=Geo()
            for x in [-149,-99,-49,1,51,101]:
                self.sidehouse(g,x,y,self.u(10,14),self.u(22,32),self.u(4.6,6.1),pi/2,False)
                self.sidehouse(g,x-19,y+7,6.17,21,4.4,0,False)
                g.box((x,y+19,1.32),(45,.67,2.7),self.plaster)
                g.box((x,y+19,2.73),(45,1,.35),self.oldtiles[0])
            place(g,'南院 | 层进僧房',self.wings)

    def crown(self,g,x,y,z,w,h,palette,detail):
        """Clustered foliage volumes and terminal sprays, no camera-facing cards."""
        k,n=(4,8) if detail==2 else (3,6) if detail else (3,5)
        rot=self.u(0,pi); asym=self.u(.66,1.09)
        p=[(x,y,z-h)]
        for i,f in enumerate(span(-1,1,k)[1:-1]):
            for j in range(n):
                a=tau*j/n+rot+self.u(-.16,.16)
                v=w*sqrt(1-f*f)*self.u(.62,1.08)
                p.append((x+v*cos(a),y+v*sin(a)*asym,z+h*(f+self.u(-.33,.33))))
        p.append((x+self.u(-.28,.28)*w,y,z+h))
        q=[]
        for i in range(k):
            for j in range(n):
                a=i*n+j+1;b=i*n+1+(j+1)%n
                if i==0:q.append((0,b,a))
                elif i==k-1:q.append((a-n,b-n,len(p)-1))
                else:q.append((a-n,b-n,b,a))
        tint=palette[self.pick((0,1,1,1,2))]
        keybank=105<y<136 and -12<x<112
        if not keybank and detail!=2 and (not detail or palette!=self.foliage[4]):
            if detail:
                p=[(x+.66*(px-x),y+.68*(py-y),z+.57*(pz-z))for px,py,pz in p]
            g.poly(p,q,tint,True)
        # Hierarchical sprays. The narrow folded leaves share a growth axis per
        # twig with alternating azimuth and a sunward tip. A single thread of
        # foliage is not an opaque quad and remains legible in silhouette.
        if not detail and (abs(x)>217 or abs(y)>216):return
        u=self.scrub.uniform
        close=abs(x)<119 and abs(y)<143
        count=(3,13 if close else 6,17 if self.modern else 26)[detail]
        if keybank:count=(72 if self.modern else 96) if detail else 52
        data=[([],[]) for _ in range(4)]
        for j in range(count):
            az=j*2.399963+rot
            t=u(-.93,1)
            radius=sqrt(1-t*t)*u(.23,1.067)
            cx,sy=cos(az),sin(az)
            ox=x+w*radius*cx
            oy=y+w*radius*sy*asym
            oz=z+h*t*.9
            size=w*(u(.15,.386) if keybank else u(.22,.447))
            for i in range((3,5,6)[detail]):
                angle=az+(1 if i%2 else -1)*u(.02,1.4)
                c,b=cos(angle),sin(angle)
                r=size*u(.57,1.14)
                dz=u(-.39,.85)*r
                f=(i-1)*.102
                px,py,pz=ox+f*size*cx,oy+f*size*sy,oz+f*size*t
                wide=r*u(.27,.58)
                color=min(3,max(0,int(1.85+t*.93+u(-.8,1.2))))
                v,faces=data[color]
                idx=len(v)
                v.extend([(px-c*r*.29,py-b*r*.29,pz-.18*r),
                          (px+c*r*.45+b*wide,py+b*r*.45-c*wide,pz+.52*dz+u(-.51,.22)*r),
                          (px+c*r,py+b*r,pz+dz),
                          (px+c*r*.38-b*wide,py+b*r*.38+c*wide,pz+.43*dz+u(-.42,.2)*r)])
                faces.append((idx,idx+1,idx+2));faces.append((idx,idx+2,idx+3))
        for i,(verts,faces) in enumerate(data):
            if faces:g.poly(verts,faces,palette[i])

    def tree(self,g,x,y,h,d=0,pine=False,gold=False):
        if y>14 and 0.66<-x/y<1.29 and y<136:h*=.41
        if y>14 and 0.44<-x/y<=.66 and y<136:h*=.63
        pal=self.pick(self.foliage[:2] if pine else self.foliage[:4] if self.u(0,1)<.94 else self.foliage[4:])
        if gold:pal=self.foliage[4]
        if d==0:
            if 91<y<136 and -12<x<112:h*=.62
            self.crown(g,x,y,h*.49,h*self.u(.31,.43),h*.48,pal,0)
            if h>6:
                for i in range(3):self.crown(g,x+h*.18*cos(i*2.1),y+h*.21*sin(i*2.1),h*self.u(.29,.82),h*.27,h*.23,pal,0)
            return
        if d==1 and (abs(y)>91 or abs(x)>138):
            cap=[]
            for i in range(11):
                a=tau*i/11
                v=self.flora.uniform(.24,.42)*h
                cap.append((x+v*cos(a),y+v*.63*sin(a),.007))
            face(g,cap,self.foliage[0][0])
        shift=self.u(-.14,.14)*h
        def P(f):return (x+shift*f,y+h*.045*sin(3*f),h*f)
        n=11 if d==2 else 6
        g.tube([P(f) for f in (0,.4,.65,.95)],[.031*h,.021*h,.014*h,.005*h],self.bark,7)
        a=self.u(0,pi)
        for i in range(n):
            t=i/(n-1)
            f=.35+.56*t
            a+=2.42+self.u(-.52,.52)
            w=h*(1-.61*t)*self.u(.17,.35)
            if pine:w*=1.17
            if gold:w*=.77
            px,py,pz=P(f)
            px+=cos(a)*w;py+=sin(a)*w;pz+=(.105 if gold else .035)*h
            g.tube([P(f-.16),(px-w*.26*cos(a),py-w*.26*sin(a),pz-h*.071),(px,py,pz)],
                    [.014*h,.008*h,.002*h],self.bark,5)
            for j in range(4 if d==2 else 2):
                v=h*(.082 if d==2 else .122)
                q=h*self.u(.085,.177)*(1-.36*t)*(1.18 if d==1 else 1)
                self.crown(g,px+v*cos(j*2.2+a),py+v*sin(j*2.2+a),pz+self.u(-v,v)*.69,q,(.57 if pine else 1.26 if gold else .94)*q,pal,d)
        px,py,pz=P(.93)
        self.crown(g,px,py,pz,h*.143,h*.108,pal,d)
    def groves(self):
        if not self.modern:
            for s in S:
                g=Geo()
                for x in [-102,-83,-19,19,47,77,107]:
                    for y in (16.8,35):
                        if x==-83 and y<30:continue
                        h=self.u(5.2,12.2)
                        if x==-19 and s==-1:h=2.5 if y<20 else 6.92
                        if x==-19 and s==1:h=7.61
                        if x==19 and s==1:h=9.77
                        autumn= (x,y,s) in [(19,35,-1),(-83,35,1),(47,16.8,1),(-19,35,1),(77,35,-1)]
                        self.tree(g,x,s*y,15.25 if autumn else h,2,not autumn,autumn)
                        for j in range(8):
                            f=tau*j/8
                            self.crown(g,x+3*cos(f),s*y+3*sin(f),.55,self.u(.52,1.2),.65,self.foliage[2],1)
                place(g,'庭松 | 南' if s<0 else '庭松 | 北',self.trees)
        for sign in S:
            g=Geo()
            for j in range(62):
                x=self.u(-390,428)
                if abs(x+204)<30:continue
                y=river(x)+sign*self.u(39.1,41.7)
                if sign<0 and (-190<x<149 and y<90 or 36<x<56):continue
                self.tree(g,x,y,self.u(4.52,12.7),1,False)
                for k in range(5):self.tree(g,x+self.u(-7,7),y+self.u(-1.6,1.6),self.u(1.3,5.6))
            place(g,'堤树 | '+('北' if sign>0 else '南'),self.trees)
        for j in range(5):
            g=Geo()
            for i in range(35):
                x=self.u(-605,605);y=self.u(-563,610)
                if -231<x<171 and -244<y<113:continue
                if -300<x<-106 and 159<y<374:continue
                if abs(y-river(x)-14)<73:continue
                for k in range(12):
                    self.tree(g,x+self.u(-16,16),y+self.u(-16,16),self.u(3,14))
            place(g,'坊巷 | 远林',self.trees)
        g=Geo()
        if not self.modern:
            for s in S:
                for i in range(28):
                    x=self.u(-117,120)
                    if 108<x<116:continue
                    self.tree(g,x,60*s,self.u(4.6,12.3),1,i%3==0)
                    self.tree(g,x,82*s,self.u(4.7,8.9),1)
            for i in range(149):
                self.tree(g,self.u(-170,125),self.pick((-100,-121,-138,-171,-187))+self.u(-2,2),self.u(3,11.4))
        else:
            for s in S:
                for i in range(32):
                    x=self.u(-114,113)
                    yy=self.pick((30,75,81))
                    if abs(x)<15 or abs(x)>84:yy=77
                    self.tree(g,x,yy*s,self.u(4,9.2),1,i%4==0)
        place(g,'松风 | 两庑',self.trees)

    def wall(self):
        g=Geo()
        # City line follows the water course. Recess for the old south gate.
        a=-204;y0=river(a)+53
        for lo,hi in [(-1110,a-46),(a+46,1110)]:
            xs=span(lo,hi,round((hi-lo)/12))
            def run(off,z):return [(x,river(x)+53+off,z) for x in xs]
            loft(g,[run(-7,-.5),run(-5,15.9),run(6,15.9),run(8,-.5)],self.brick)
            for u,z in [(-5.4,14.7),(-5.1,15.6),(5.6,15.79)]:
                g.tube(run(u,z),.23,self.bank,5)
            for x in span(lo,hi,round((hi-lo)/2.6)):
                g.box((x,river(x)+48.7,16.48),(1.59,1.22,1.23),self.brick,atan2(river(x+2)-river(x),2))
        for j in range(4):
            v=y0+(0,38,78,119)[j]
            w=12 if j else 28
            h=15.8 if j else 19.82
            for s in S:
                g.box((a+s*25.42,v,h*.5-.04),(45.12,w,h+.28),self.brick)
            row=[(a+2.89*sin(t),5.71+2.89*cos(t)) for t in span(-pi/2,pi/2,11)]
            for s in S:
                loft(g,[[(x,v+s*w/2,z),(x,v+s*w/2,h)] for x,z in row],self.brick,False,s<0)
            loft(g,[[(x,v-w/2,z),(x,v+w/2,z)] for x,z in row],self.brick,False,True)
            g.box((a,v,h+.04),(96,w,.34),self.bank)
            for x in span(-47,47,36):g.box((a+x,v-w*.5+.67,h+.62),(1.69,1.23,1.21),self.brick)
        for s in S:g.box((a+s*46,y0+64,7.9),(13.8,121,16.15),self.brick)
        place(g,'金陵 | 城垣与聚宝门',self.city)
        if not self.modern:
            g=Geo()
            self.sidehouse(g,a,y0,15,38,9.1,pi/2,False)
            for y in [38,78,119]:
                self.sidehouse(g,a,y0+y,7,17,6.5,pi/2,False)
            # Separate heights of the southern gatehouse and rear roof lines.
            g.v=[(x,y,z+(20 if y<y0+19 else 16)) for x,y,z in g.v]
            place(g,'城南 | 门楼远景推演',self.city)
        g=Geo();g.box((a,-227,-.078),(32 if self.modern else 16,751,.145),self.burn if self.modern else self.soil)
        place(g,'南向 | 长干里',self.city)

    def block(self,g,x,y,w,d,h,turn=False):
        # Low courtyard housing. Raised ridge, gable ears, lit openings.
        wall=self.pick(self.lime);tile=self.pick(self.oldtiles)
        a=w*.5;b=d*.5;t=h+d*self.u(.22,.36)
        if turn:a,b=b,a;t=h+w*.26
        def pos(u,v,z):return (x-v,y+u,z) if turn else (x+u,y+v,z)
        p=[pos(u,v,z) for z in (-.18,h) for u,v in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        p+=[pos(-a,0,t),pos(a,0,t)]
        g.poly(p,[(0,1,5,4),(1,2,6,9,5),(2,3,7,6),(3,0,4,8,7)],wall)
        loft(g,[[pos(u,v,z) for u in (-a-.33,a+.33)] for v,z in [(-b-.56,h-.13),(0,t),(b+.56,h-.13)]],tile)
        if x*x+y*y<99000:
            for side in S:
                for q in [-1,0,1]:
                    u=q*a*.632
                    face(g,[pos(u+v,side*(b+.03),z) for v,z in [(-.89,.08),(.89,.08),(.89,.75*h),(-.89,.75*h)]],self.cedar)
                for v in [0,1]:
                    g.box(pos(0,side*(b+.07),.33 if v else h-.24),(2*a,.18,.32) if not turn else (.18,2*a,.32),self.bank if v else self.cedar)
                face(g,[pos(side*(a+.027),v,z) for v,z in [(-.63,.38*h),(.63,.38*h),(.63,.67*h),(-.63,.67*h)]],self.cedar)
            g.box(pos(0,0,t),(.285,2*a+.84,.23) if turn else (2*a+.84,.285,.23),self.oldtiles[5])
        if x*x+y*y<151000:
            for side in S:
                u=side*a
                g.box(pos(u,0,t+.055),(.31,b*.66,.4) if not turn else (b*.66,.31,.4),wall)
        if self.rng.random()<.46:
            for s in S:
                for q in [-1,1]:
                    u=q*a*.61
                    face(g,[pos(u+v,s*(b+.07),h*.6+z) for v,z in [(-.73,-.59),(.73,-.59),(.73,.59),(-.73,.59)]],self.pick(self.windows))

    def distant(self):
        for row in range(-5,6):
            g=Geo()
            for col in range(-6,7):
                X=col*114+self.u(-6,6);Y=row*114+self.u(-5,5)
                skew=self.scrub.uniform(-.24,.24)
                for j in range(8):
                    for i in range(6):
                        x=X+(i-2.5)*17+self.u(-.9,.9);y=Y+(j-3.5)*12.68+self.u(-1.2,1.2)
                        x,y=X+(x-X)*cos(skew)-(y-Y)*sin(skew),Y+(x-X)*sin(skew)+(y-Y)*cos(skew)
                        r=hypot(x,y)
                        if r>680 or abs(x+204)<23:continue
                        if -207<x<146 and -237<y<100:continue
                        if -276<x<-136 and 154<y<369:continue
                        if -67<y-river(x)<78:continue
                        if y<0 and self.u(-1,1)<.28*sin(x/78)-.33:continue
                        if self.modern and (r>340 or y<-248 or x>203):continue
                        if self.flora.random()<.21+.14*sin(x*.065+y*.076) and r>208:
                            for k in range(3):
                                self.crown(g,x+self.flora.uniform(-4,4),y+self.flora.uniform(-3,3),self.flora.uniform(3,6),self.flora.uniform(2.44,4.68),self.flora.uniform(3,6.2),self.pick(self.foliage[:3]),0)
                        else:
                            start=len(g.v)
                            self.block(g,x,y,self.u(8.5,15.2),self.u(5.8,10.2),self.u(3.22,8.72),self.u(0,1)>.65)
                            a=skew+self.scrub.uniform(-.085,.085)
                            c,b=cos(a),sin(a)
                            g.v[start:]=[(x+(u-x)*c-(v-y)*b,y+(u-x)*b+(v-y)*c,z) for u,v,z in g.v[start:]]
            if g.v:place(g,'远景 | 粉墙黛瓦',self.city)
        # Nested, irregular full-azimuth ridges. Silhouette remains soft and
        # deep even when the roof eclipses the horizon during the orbit.
        g=Geo()
        for band in range(3):
            n=1248
            base=628+band*184
            def hill(t):return .59+.15*cos(6*t)+.18*sin(t*11+band*1.7)+.09*sin(t*18+.71)+.041*cos(t*52)
            cols=[]
            for i in range(n):
                t=tau*i/n
                r=base+63*sin(4*t+band)+28*sin(9*t)+self.u(-2.1,2.1)
                h=(72+48*band)*hill(t)*(.87-.21*sin(t)) + self.u(-1.91,1.89)+2.63*sin(47*t+band)+1.65*sin(93*t+1.38*band)+1.45*cos(172*t+band)+1.32*sin(301*t+band)
                cols.append([(cos(t)*(r+v),sin(t)*(r+v),z) for v,z in ((0,-4),(54,.22*h),(84,.43*h),(124,.93*h),(164,h),(202,.41*h),(259,-6))])
            cols.append(cols[0])
            loft(g,cols,self.foliage[band][1],True,True)
        place(g,'远山 | 雨花台方向与环城山影',self.city)

    def wing(self,g,x,y,dx,dy,h):
        # Broad concrete cornice, screened gallery and folded opaque roof.
        g.box((x,y,h*.5),(2*dx,2*dy,h),self.glass)
        for f,w,t,m in [(.24,.83,.65,self.bases),(.75,.24,.35,self.al),(h-.92,.31,.14,self.trim),(h-.51,.43,.34,self.white),(h-.28,.85,.11,self.trim),(h-.16,1.52,.19,self.white)]:
            g.box((x,y,f),(2*dx+w,2*dy+w,t),m)
        for axis in [0,1]:
            w,dep=(dy,dx) if not axis else (dx,dy)
            for s in S:
                def at(d,t,z):return (x+t,y+s*d,z) if axis else (x+s*d,y+t,z)
                n=round(w*2/1.6)
                for i,b in enumerate(span(-w,w,n)):
                    g.box(at(dep+.11,b,h*.48),(.126,.126,h-.85),self.al if i%4 else self.white)
                    if not i%4:
                        g.box(at(dep+.41,b,h*.48),(.36,.36,h-.77),self.white)
                    if i<n:
                        m=self.pick(self.glow[:4]) if self.u(0,1)>.49 else self.glass
                        t=b+w/n
                        face(g,[at(dep+.03,t+v,z) for v,z in ((-.58,1.5),(.58,1.5),(.58,h*.75),(-.58,h*.75))],m)
        xwide=dx>dy
        w=min(dx,dy);a=max(dx,dy)
        def pos(u,v,z):return (x+u,y+v,z) if xwide else (x-v,y+u,z)
        rows=[]
        for v,z in [(-w,h),(-w*.21,h+1.16),(.36*w,h+1.43),(w,h)]:
            rows.append([pos(u,v,z) for u in (-a,a)])
        loft(g,rows,self.facade[1])
        for u in span(-a,a,round(a*1.65)):
            g.tube([pos(u,v,z) for v,z in [(-w,h),(-w*.21,h+1.16),(.36*w,h+1.43),(w,h)]],.046,self.al,4)
        for s in S:face(g,[pos(s*a,v,z) for v,z in ((-w,h),(-w*.21,h+1.16),(.36*w,h+1.43),(w,h))],self.al)
        for u in span(-a+3,a-3,round(a/5)):
            g.box(pos(u,0,h+1.63),(3.81,1.2,.31) if xwide else (1.2,3.81,.31),self.trim)
            g.box(pos(u,0,h+1.85),(3.68,1.13,.13) if xwide else (1.13,3.68,.13),self.glass)

    def museum(self):
        g=Geo()
        for s in S:
            self.wing(g,-8,s*51,96,10.1,7.67)
            self.wing(g,-114,s*38,9,23,8.2)
            self.wing(g,102,s*35,13,26,7.9)
            self.wing(g,0,s*35,10.47,5.78,6.12)
            self.wing(g,-169,s*50,6.01,7.46,10.39)
        self.wing(g,-133,0,12,29,10.12)
        self.wing(g,101,0,12,12,8.12)
        place(g,'园区 | 双廊、展陈主厅与两座碑亭',self.axis)
        g=Geo()
        for x,d,w in [(-55,36.3,53.03),(43,11.4,18.7)]:
            g.box((x,0,.35),(d+1.6,w+1.6,.7),self.bases)
            g.box((x,0,.83),(d+.27,w+.27,.24),self.white)
            for u in span(-d*.448,d*.448,5 if d>20 else 3):
                for v in span(-w*.455,w*.455,9 if d>20 else 3):
                    g.box((x+u,v,.997),(1.81,1.81,.31),self.bases)
                    g.rod((x+u,v,1.12),(x+u,v,1.32),.77,self.white,12)
            for s in S:
                self.rails(g,x-d/2,s*w/2,x+d/2,s*w/2,.92,round(d*.48))
                for side in S:
                    self.rails(g,x+s*d/2,5*side,x+s*d/2,side*w/2,.92,round(w*.19))
                for i in range(6):
                    g.box((x+s*(d/2+.18+i*.36),0,.475-.078*i),(.36,9.54,.95-.156*i),self.stone)
        for s in S:
            for k in range(24):
                x=k*9.4-112
                y=s*26.69
                g.box((x,y,.37),(.23,.23,.8),self.trim)
                g.box((x,y,.83),(.19,.19,.22),self.glow[0])
                g.box((x,36*s,.145),(7.3,4.8,.32),self.lawn)
        for i in range(-16,17):
            for j in S:
                g.box((i*8,82*j,2.46),(.135,.15,4.92),self.trim)
                g.box((i*8,82*j,5.06),(.297,.362,.39),self.glow[3])
        place(g,'园区 | 柱网与基址露台',self.wings)
        g=Geo()
        g.box((-23,-144,-.093),(312,117,.171),self.burn)
        for i in range(6):
            for j in range(3):
                x=-151+i*51;y=-101-33*j
                self.wing(g,x,y,self.u(13,22),self.u(6,11),self.u(5,10))
                for k in range(7):
                    self.tree(g,x-17+k*5.8,y-14,self.u(3,8.4))
        place(g,'园外 | 南院街坊',self.wings)
    def skyline(self):
        # Beyond the historic centre, sparse block clusters. Avoiding excessive
        # horizon contrast preserves the independent silhouette of the new tower.
        lamp=self.glow
        for j in range(-5,6):
            g=Geo()
            for i in range(-13,14):
                x=i*53+self.u(-9,9)
                for k in range(3):
                    y=j*155+k*46+self.u(-8,8)
                    r=hypot(x,y)
                    if r>790 or abs(y-river(x)-8)<91 or abs(x+204)<25 or (r<370 and -251<y and x<219):continue
                    if -278<x<-125 and 154<y<386:continue
                    if self.u(0,1)<.22+.16*sin(x*.021+y*.031):continue
                    w=self.u(19.3,35.1)
                    d=self.u(15.3,28.1)
                    # Keep the skyline below the spire and gently step up from the site.
                    f=max(0,min((r-300)/410,1))
                    n=int(self.u(4,8)+f**1.26*self.u(2,20))
                    if y<0:n=int((.79+.23*sin(x*.019-y*.011))*(min(n,round(8+16*f*f))+int(f*5.4)))
                    if y<-347 and r>476 and self.scrub.random()<.28:n+=self.scrub.randint(2,10)
                    if r>518 and self.scrub.random()<.055:n+=self.scrub.randint(4,15)
                    h=n*3.24
                    m=self.pick(self.facade)
                    if n>10:
                        if self.scrub.random()<.59:
                            g.box((x,y,h+2),(w*.79,d*.88,4),self.glass)
                            g.box((x,y,h+4),(w*.79+.2,d*.88+.2,.62),self.scrub.choice(lamp))
                            if n>20:g.rod((x,y,h+4),(x,y,h+self.scrub.uniform(8.,29.)),.46,self.trim,6,.11)
                        if self.scrub.random()<.36:
                            for sx in S:
                                for sy in S:g.box((x+w*.5*sx,y+d*.5*sy,h*.5),(.45,.45,h),lamp[1])
                    g.box((x,y,h*.5-.16),(w,d,h+.25),m)
                    g.box((x,y,h),(w+.41,d+.38,.77),self.trim)
                    g.box((x+.08*w,y-.08*d,h+1.56),(w*.52,d*.37,3.17),m)
                    for a in [0,1]:
                        W,D=(w,d) if a else (d,w)
                        count=round(W/self.u(3.63,6.13))
                        for s in S:
                            def at(u,z):
                                return (x+u,y+s*(D*.5+.071),z) if a else (x+s*(D*.5+.071),y+u,z)
                            lg=self.pick(lamp)
                            for floor in range(n):
                                for p in range(count):
                                    if self.u(0,1)<.71:continue
                                    z=(floor+.6)*3.24;u=W*((p+.5)/count-.5)
                                    mat=lg if self.u(0,1)<.46 else self.pick(lamp) if self.u(0,1)<.56 else self.glass
                                    face(g,[at(u+v,z+q) for v,q in ((-1.1,-.82),(1.1,-.82),(1.1,.82),(-1.1,.82))],mat)
            if g.v:place(g,'当代 | 金陵灯火',self.city)

    def details(self):
        # Narrow waterside lanes and shaded landings break the hard edge of the bank.
        g=Geo()
        for i in range(-27,27):
            x=i*11.2+self.u(-2.7,2.7)
            if abs(x+204)<24:continue
            y=river(x)-43.3
            if self.modern:
                g.box((x,y,2.02),(.1,.1,4.1),self.trim)
                g.box((x,y,4.1),(.3,.32,.41),self.glow[1])
            else:
                if self.u(0,1)<.4:
                    g.rod((x,y,.02),(x,y,2.71),.077,self.cedar,6)
                    g.ball((x,y,2.54),(.24,.24,.37),self.candle,8,4)
                if i in (-14,-8,-6,-2,3,8,13,22):
                    for k in range(37):
                        t=k*.39
                        g.box((x,y+t,-.95),(5.12,.357,.18),self.cedar)
                    for k in range(4):g.box((x,y+k*.35,-.12-k*.25),(5.04,.44,.21),self.bases)
                    for s in S:
                        for t in range(0,15,3):
                            g.rod((x+s*2.29,y+t,-2.13),(x+s*2.29,y+t,-.31),.118,self.cedar,7)
        for s in S:
            rows=[]
            for x in span(-384,378,192):
                y=river(x)
                rows.append([(x,y+s*(45.8+q),-.025) for q in (0,4.42)])
            loft(g,rows,self.brick if self.modern else self.soil,False,s>0)
        place(g,'水岸 | 码头与灯影',self.water)
        if self.modern:
            g=Geo()
            for i in range(-8,10):
                x=i*52
                g.box((x,468,-.09),(9,431,.124),self.trim)
                for y in range(258,612,14):
                    if y-river(x)<75:continue
                    b=self.pick((-1,1))
                    g.box((x+b*1.84,y,.49),(1.74,4.26,1.02),self.pick(self.facade))
                    g.box((x+b*1.84,y,.99),(1.71,2.49,.71),self.glass)
                    g.box((x+b*1.84,y+2.17*b,.61),(1.42,.112,.23),self.pick(self.glow))
            for s in S:
                for y in span(-110,114,17):
                    g.box((-204+s*12,y,3.58),(.13,.13,7.22),self.trim)
                    g.box((-204+s*12,y,7.16),(.59,.41,.31),self.glow[3])
            place(g,'城市 | 河畔道路与车影',self.city)
            return
        # Candle-lit, stationary visitors, sized for the architectural long shots.
        g=Geo()
        robe=[mat('江南 | 青灰缁衣','47444a',4,.84),mat('江南 | 秋褐','795d43',4,.86),mat('江南 | 袈裟','98442d',4,.71)]
        skin=mat('江南 | 人物小景','bd886a',5,.59)
        for x,y in [(-22,8),(-21.1,8.32),(-20.35,7.64),(19,13.3),(21,11),(22,11.4),(25,-1.5),(37,-5.8),(-6,22.4),(12,-23.4),(-74,33.19),(-73.1,33.1),(-91,3.4),(-92.4,4.4)]:
            a=atan2(-y,-x);r=self.u(.92,1.04); m=self.pick(robe)
            def P(u,v,z):return (x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a),.029+z*r)
            g.rod(P(0,0,.12),P(0,0,.96),.277,m,10,.157)
            g.rod(P(0,0,.85),P(.024,0,1.39),.164,m,10,.223)
            g.rod(P(0,0,1.36),P(.05,0,1.56),.09,skin,7)
            g.ball(P(.051,0,1.565),(.116,.118,.14),skin,8,5)
            for side in S:
                g.rod(P(0,side*.17,1.32),P(.17,side*.055,1.03),.101,m,7,.138)
                g.ball(P(.16,side*.04,1.115),.065,skin,5,4)
                g.ball(P(.066,.125*side,.071),(.136,.08,.074),self.cedar,5,4,a)
        place(g,'庭院 | 礼塔僧众',self.wings)

def build(modern=False):
    p=Precinct(modern)
    p.riverbank()
    p.grounds()
    if modern:
        p.museum()
        p.skyline()
    else:
        p.traditional()
    p.wall()
    p.groves()
    p.distant()
    p.details()
    p.strand()
    if not modern:p.ginkgo()
    p.canopy()
    return p.all
