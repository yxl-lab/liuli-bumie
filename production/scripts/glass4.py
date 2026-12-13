"""Close pass under the NW wing of the contemporary protective tower.
Dimensions and connection details are the film's interpretation, not as-built data.
The underside engraving is original artwork drawn as parametric strips in 3D.
"""
from kit import Geo, Vector, bpy, mat, point
from math import sin, cos, pi, tan, sqrt
from interior import _track
from tower import radial, ring,torus
C=cos(pi/8)
T=tan(pi/8)
# Camera in the west-facing bay. Local +X out, +Y towards the left bank.
A=3*pi/4
def place(x,y,z):
    return radial(A,x,z,y)
def camera(t):
    # Eye and target from separate surveys in the same local coordinate system.
    # No interpolation from the previous shot at 104 s.
    x,y,z,u,v,w,mm=_track(t,[
      (104,8.815,-.55,37.84,7.65,-1.27,40.59,54.8),
      (105,9.04,-.956,37.64,7.66,-1.3,40.60,54.6),
      (106,9.68,-1.74,37.54,7.75,-1.41,40.63,49.88),
      (106.74,11.42,-2.73,37.86,7.32,-1.75,41.09,42.6),
      (107.4,15.02,-4.73,38.93,6.07,-2.08,42.69,40.8),
      (108.2,24.67,-7.62,39.78,3.18,-1.18,45.05,37.5),
      (108.9,42.55,-10.9,40.12,.85,-1.29,47.12,35.4),
      (109.8,86.75,-13.21,39.16,-.75,-7.83,48.2,34.5),
      (110.76,156.5,-12.82,36.43,-1.4,-23.35,48.39,34.3),
      (111.81,218.62,-7.11,33.06,-.67,-42.14,43.0,38.62),
      (113,251.51,.69,32.90,.6,-57.63,39.54,40.7),
      (115,272,11.52,36.81,2.63,-68.02,37.02,41.13)])
    return place(x,y,z),place(u,v,w),mm

def panel(g,a,b,c,d,m,thick=.014):
    p=[Vector(k) for k in (a,b,c,d)]
    w=(p[1]-p[0]).cross(p[3]-p[0]).normalized()*thick
    g.poly([tuple(v) for v in p]+[tuple(v+w) for v in p],[(2,1,0),(3,2,0),(4,5,6),(4,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def beam(g,p,q,w,h,m,b=.003,section=(0,0,1)):
    # Octagonal extrusion with flat centre and light-catching chamfers.
    a=Vector(p);d=Vector(q);e=(d-a).normalized();n=Vector(section)
    if abs(e.dot(n))>.97:n=Vector((1,0,0))
    x=e.cross(n).normalized();y=e.cross(x)
    w*=.5;h*=.5;b=min(b,.72*w,.72*h)
    cross=[(-w+b,-h),(w-b,-h),(w,-h+b),(w,h-b),(w-b,h),(-w+b,h),(-w,h-b),(-w,-h+b)]
    g.poly([tuple(o+x*i+y*j) for o in (a,d) for i,j in cross],
           [(i,(i+1)%8,8+(i+1)%8,i+8) for i in range(8)]+[tuple(range(8,16)),tuple(reversed(range(8)))],m)
def satin(g,a,b,depth,c,r,m,n=12):
    a=Vector(a);b=Vector(b);w=(b-a).normalized()
    mid=a+(b-a)*depth
    g.rod(mid-.5*c*w,mid+.5*c*w,r,m,n)
def rosette(g,F,wax,ink,tone,full):
    # F(u,v,z) maps normalised artwork coordinates to a tapered sheet in space.
    # Openwork: single ribbons leave areas of transparent glass between petals.
    layer=0
    def band(curve,width,material,bias=0,n=13):
        nonlocal layer
        layer+=1
        pts=[];faces=[]
        for j in range(n+1):
            u=j/n
            x,y=curve(u); x0,y0=curve(u-.001);x1,y1=curve(u+.001)
            dx=x1-x0;dy=y1-y0
            ar=3.55
            a=.52*(width(u) if callable(width) else width)/(sqrt(dx*dx+dy*dy*ar*ar)+1e-9)
            for s in [-1,1]:pts.append(F(x-ar*dy*a*s,y+dx*a*s/ar,bias+layer*.000016))
            if j:faces.append((j*2-2,j*2-1,j*2+1,j*2))
        g.poly(pts,faces,material)
    def oval(x,y,w,h,width,m,bias=0,n=28):
        band(lambda k:(x+w*cos(2*pi*k),y+h*sin(2*pi*k)),width,m,bias,n)
    # Rescale the ornament in plan so a single engraved lotus faces 
    # outwards. Reverse-facing petals reveal the trace of the preceding bloom.
    def petal(x0,y0,xt,yt,w,lean,base):
        dx=xt-x0;dy=yt-y0
        d=sqrt(dx*dx+dy*dy*16)
        def curve(t,k):
            f=sin(pi*t)
            b=(w*k+lean*t)*f
            return x0+dx*t+4*dy/d*b,y0+dy*t-dx/(4*d)*b
        for side in (-1,1):
            band(lambda t:curve(t,side),lambda t:.007+.025*sin(pi*t)**2,base,.003,29 if full else 15)
            if full:
                band(lambda t:curve(t,side*.872),lambda t:.003+.018*sin(pi*t)**2,ink,.0022,28)
                band(lambda t:curve(t,side*1.08),.004,tone,.0032,25)
                band(lambda t:curve(.02+t*.95,side*.64),lambda t:.002+.038*sin(pi*t)**2,base,.0034,22)
                for v in range(1,6):
                    band(lambda t:curve(.044+v*.031+t*(.83-.029*v),side*.088*v),lambda t:.0017+.0027*sin(pi*t)**2,tone if v%2 else ink,.0025,22)
        if full:
            band(lambda t:curve(t,0),.004,tone,.004,26)
    petal(0,.328,0,.732,.172,0,wax)
    for s in (-1,1):
        petal(.035*s,.316,.458*s,.667,.112,.075*s,wax)
        petal(.021*s,.308,.723*s,.553,.118,.04*s,tone)
        petal(.031*s,.289,.76*s,.396,.111,-.048*s,wax)
        petal(.055*s,.271,.566*s,.232,.078,.029*s,ink)
        if full:
            # A double line, shrouds and a chain of gold dots at the tip.
            for sign in (-1,1):
                band(lambda t:(s*(.687+.179*t),.033+.0049*sign+.19*t),.004,tone,.002)
                band(lambda t:(s*(.135+.671*t),.806-.091*sin(pi*t)**2+.008*sign),.005,wax,.0014,29)
                band(lambda t:(s*(.038+.709*t),.855-.091*sin(pi*t)**2+.007*sign),.003,tone,.001,29)
            for j in range(13):
                f=j/12
                oval(s*(.121+.635*f),.829-.091*sin(pi*f)**2,.011,.0036,.008,tone,.0044,12)
            # Half spiral terminating either side of the stem.
            for z in [0,.041]:
                def roll(t):
                    v=2*pi*1.5*t
                    return s*(.329+.189*(1-t)*sin(v)),.164-z+.049*(1-t)*cos(v)
                band(roll,lambda t:.012-.008*t,ink if z>0 else tone,.005 if z>0 else .002,38)
            band(lambda t:(s*(.72+.079*sin(t*pi)),.037+.154*t),.011,ink,.003)
            for i in range(7):
                f=i/7
                oval(s*(.08+.53*f),.934,.022,.008,.011,tone,.0044,14)
            band(lambda t:(s*(.067+.442*t),.734+.043*cos(t*pi)),.007,ink,.004,24)
            band(lambda t:(s*(.071+.375*t),.747+.047*cos(t*pi)),.004,wax,.004,24)
        band(lambda t:(s*(.059*sin(t*2.21)),.082+t*.215),.029,ink,.001,24)
    oval(0,.298,.126,.023,.022,tone,.005,32)
    oval(0,.298,.089,.013,.011,wax,.006,32)
    for j in (-1,0,1):
        oval(j*.039,.298,.012,.004,.009,ink,.007,12)

def enhance(sc):
    prev=next(o for o in sc.objects if o.name.startswith('遗址保护塔 | 跨越'))
    # Preserve foundation, bowl and spire geometry, replace the closed balcony
    # solids and opaque rings with an open structure from z=10.7 m to 77.43 m.
    import bmesh
    bm=bmesh.new();bm.from_mesh(prev.data)
    drop=[]
    for face in bm.faces:
        lo=min(v.co.z for v in face.verts);hi=max(v.co.z for v in face.verts)
        if lo>=10.69 and hi<77.425:drop.append(face)
    bmesh.ops.delete(bm,geom=drop,context='FACES')
    bm.to_mesh(prev.data);bm.free();prev.data.update()
    # Core preserved. Small ring caps at floor height belong to the new deck.
    prev.name='遗址保护塔 | 架空塔座、筒芯与塔刹'
    steel=mat('塔翼 | 拉丝铝合金','afc5c7',21,.255,.67)
    lite=mat('塔翼 | 银白氟碳','d7dad0',21,.28,.49)
    shin=mat('塔翼 | 不锈钢连接件','b3cbcb',23,.165,.78)
    zinc=mat('塔翼 | 钛灰主梁','53646c',22,.34,.72)
    seal=mat('塔翼 | 胶缝','161d20',22,.61,.016)
    dark=mat('塔翼 | 楼板','313e46',22,.48,.185)
    edge=mat('塔翼 | 青绿断面','55a598',21,.163,.35)
    warm=mat('塔翼 | 灯槽','ffc684',24,.45,.11,2.1)
    pearl=mat('塔翼 | 白光灯','d0ecf6',24,.3,.12,1.75)
    core=mat('塔翼 | 竖向内照','ffa94c',12,.36,.12,2.41)
    foil=mat('塔翼 | 桂金彩釉','efad57',24,.33,.30,.73)
    white=mat('塔翼 | 蚀刻莲瓣','e6dcc0',24,.4,.17,.83)
    pen=mat('塔翼 | 孔雀青釉','65c4be',24,.43,.26,.68)
    panes=[]
    for i,hue in enumerate(('669da6','749ca6','6c939c','67939a','789fa7')):
        mm=mat('塔翼 | 超白夹胶 %02d'%(i+1),hue,7,.065+i*.009,.012)
        bs=mm.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(.91,.977,.988,1)
        bs.inputs['IOR'].default_value=1.51
        bs.inputs['Transmission Weight'].default_value=.962
        panes.append(mm)
    for j in range(9):
        r=8.42-.5*j;z=10.7+j*7.416
        g=Geo();wing=Geo();art=Geo();glass=Geo()
        ring(g,z-.048,r+.05,.26,zinc)
        ring(g,z+.212,r-.12,.12,dark)
        ring(g,z+.31,r+.11,.048,warm)
        ring(g,z+.381,r+.014,.082,steel)
        for k in range(8):
            a=pi*k/4
            hot=(j==4 and k in (2,3,4))
            mid=(j in (3,4,5) and k in (2,3,4))
            def p(d,y,h):
                return radial(a,d,z+h,y)
            def post(m,h):
                return p((r-h*.5/7.416),T*(r-h*.5/7.416)*m,h)
            def win(m,h):
                return p((r-h*.5/7.416)+.034,T*(r-h*.5/7.416)*m,h)
            # Primary post and threaded diagonals inside the glazing
            a0=post(-1,0);a1=post(-1,7.416)
            g.tube([a0,a1],.127,steel,14)
            for s in [-1,1]:
                b0=post(s*.932,.39);b1=post(-s*.932,7.41)
                q0=tuple(Vector(b0)+Vector(radial(a,-.187+s*.066,0)))
                q1=tuple(Vector(b1)+Vector(radial(a,-.187+s*.066,0)))
                g.tube([q0,q1],.044 if s>0 else .055,lite,10)
                if mid:
                    for i in [.08,.92]:
                        satin(g,q0,q1,i,.374,.081,shin)
                        satin(g,q0,q1,i,.293,.084,zinc)
            for m in (-.5,0,.5):
                beam(g,post(m,.35),post(m,7.4),.06,.104,steel,.006,radial(a,1,0))
            for l in range(4):
                v=-1+l*.5
                for ii in range(3):
                    h=.36+ii*2.34
                    panel(glass,win(v+.004,h+.014),win(v+.496,h+.014),win(v+.496,h+2.34),win(v+.004,h+2.34),panes[(2*l+ii+k+j)%5])
                    if l==0:
                        beam(g,post(-1,h),post(1,h),.092,.064,steel)
            for l in (-1,1):
                R=4.0-.194*j
                g.box(p(R,.605*l,3.59),(.205,.58,6.32),core,a)
                g.box(p(R+.013,1.177*l,3.59),(.228,.069,6.32),warm,a)
                x0=r-.78
                beam(g,p(x0,1.57*l,.42),p(x0-.37,1.57*l,6.99),.091,.094,zinc)
                if mid:
                    # Internal louvres in the annular space.
                    for h0 in range(9):
                        y0=l*(.187+h0*.118)
                        beam(g,p(R+.17,y0,.468),p(R+.17,y0,6.97),.029,.036,steel if h0%2 else zinc)
                    for h0 in [.42,.65,1.28,5.93,6.3,6.98]:
                        beam(g,p(R+.176,.105*l,h0),p(R+.176,1.38*l,h0),.053,.03,shin)
                    # Floor below, panel seams and slots for recessed light.
                    for z0 in range(5 if l<0 else 0):
                        d0=r-.32-z0*.405
                        beam(g,p(d0,-d0*T,-.065),p(d0,d0*T,-.065),.029,.037,seal)
                        beam(g,p(d0+.025,-d0*T,-.06),p(d0+.025,d0*T,-.06),.012,.024,shin)
                    for x0 in range(1,5):
                        y0=l*.221*x0
                        beam(g,p(r-.14,(r-.14)*T*y0,-.061),p(r-2.63,(r-2.63)*T*y0,-.061),.028,.029,zinc)
                    for x0 in range(4 if l<0 else 0):
                        h0=.007+x0*.043
                        beam(g,p(r+.052,-r*T,h0),p(r+.052,r*T,h0),.017,.013,steel)
                    # Fastener and gasket below each floor mullion.
                    q0=post(l*.5,.25)
                    q1=post(l*.5,7.416)
                    for h0 in (.065,.37,.68,.955):
                        satin(g,q0,q1,h0,.152,.073,zinc,12)
                        satin(g,q0,q1,h0,.108,.075,shin,12)
                    for h0 in ((.101,.17) if l<0 else ()):
                        beam(g,p(r+.068,-r*T,h0),p(r+.068,r*T,h0),.021,.023,seal)
            if mid:
                for h0 in (.23,.254,.339,.368):
                    beam(g,p(r+.13,-(r+.13)*T,h0),p(r+.13,(r+.13)*T,h0),.02,.026,shin)
                for h0 in [0,.09,.17,.24,.43]:
                    g.rod(p(r,-r*T,h0),p(r,-r*T,h0+.042),.183 if h0 in (.09,.24) else .161,shin if h0>.22 else zinc,20)
                for h0 in (0,3.3,6.98):
                    b=post(-1,h0);f=post(-1,h0+.25)
                    for val,rad,mm in [(0,.14,zinc),(.14,.15,shin),(.35,.147,steel),(.65,.15,shin),(.84,.14,zinc)]:
                        satin(g,b,f,val,.05,rad,mm,20)
            for h in (.56,1.44):
                b=r-.64
                g.rod(p(b,-b*T,h),p(b,b*T,h),.038,steel,8)
            # Tapered wing. Outer profile rises gently at each knuckle.
            def F(q,t,offset=0):
                d=r+.05+2.31*t
                h=.465-.434*t+.183*t*abs(q)**2.8
                return p(d,T*d*q,h+offset)
            def G(q,t):
                return F(q,t,.86-.715*t)
            count=6 if j<3 else 5 if j<6 else 4
            for n in range(count):
                q=-1+2*n/count;w=2/count
                b=q+.002;c=q+w-.002
                # Interior of each underside is individually etched.
                m=panes[(j+k+n)%5]
                panel(glass,F(b,.009),F(c,.009),F(c,.986),F(b,.986),m)
                panel(glass,G(b,.012),G(c,.012),G(c,.986),G(b,.986),panes[(j+n+2*k)%5])
                panel(glass,F(b,.989),F(c,.989),G(c,.989),G(b,.989),panes[1])
                beam(wing,F(q,.002,.046),F(q,1,.046),.079,.084,steel)
                beam(wing,G(q,.002),G(q,1),.044,.041,steel)
                beam(wing,F(b,1,.021),F(c,1,.021),.054,.065,shin,.008)
                beam(wing,F(b,.999,.142),F(c,.999,.142),.043,.036,steel)
                beam(wing,F(b,.992,.073),F(c,.992,.073),.021,.023,pearl)
                if mid:
                    beam(wing,F(b,.991,.069),F(c,.991,.069),.016,.072,edge)
                    beam(wing,F(b,.978,-.004),F(c,.978,-.004),.018,.012,edge)
                    beam(wing,F(b,.01,.001),F(c,.01,.001),.031,.029,warm)
                    beam(wing,F(q,.003,-.009),F(q,.989,-.009),.111,.017,seal)
                    beam(wing,F(q,.007,-.026),F(q,.997,-.026),.091,.025,shin,.007)
                    beam(wing,F(q,.015,-.036),F(q,.993,-.036),.024,.009,seal,.002)
                    beam(wing,F(b,.77,.25),F(c,.77,.25),.028,.034,steel)
                    beam(wing,F(b,.2,.513),F(c,.2,.513),.031,.03,steel)
                    va,vb,vc,vd=(Vector(v) for v in (F(b,.009),F(c,.009),F(c,.986),F(b,.986)))
                    def local(u,t,h):
                        x=.5+.49*u
                        pos=(va+x*(vb-va)+t*(vc-vb)) if t<x else (va+t*(vd-va)+x*(vc-vd))
                        return (pos.x,pos.y,pos.z-.002-.61*h)
                    rosette(art,local,white,pen,foil,j==4 and k==3)
                    if hot:
                        # Lateral seam, edge mask and gasket cap.
                        beam(wing,F(b,.98,.019),F(c,.98,.019),.022,.067,zinc)
                        beam(wing,F(b,.984,-.011),F(c,.984,-.011),.025,.01,shin)
                        for side in (-1,1):
                            q0=q+.5*w*(1+side*.948)
                            beam(wing,F(q0,.02,-.016),F(q0,.98,-.016),.008,.011,edge,.002)
                        beam(wing,F(q,.006,-.025),F(q,.115,-.025),.077,.012,zinc,.002)
                        for t0 in (.04,.895,.936):
                            o=F(q,t0,-.033)
                            wing.box(o,(.036,.071,.014),steel,a)
                    if hot:
                        for s in (-1,1):
                            y=q+.5*w*(1+s*.807)
                            for t0 in (.097,.88):
                                o=Vector(F(y,t0,-.022))
                                n0=Vector(radial(a,.19,1))
                                for lo,hi,r0,ma,ns in [(-.024,-.008,.051,seal,20),(-.032,-.024,.046,shin,20),(-.043,-.032,.026,zinc,6),(-.047,-.043,.019,shin,6)]:
                                    wing.rod(o+n0*lo,o+n0*hi,r0,ma,ns)
                                wing.rod(o,Vector(F(q if s<0 else q+w,t0,.123)),.017,shin,10)
                        for i in range(9):
                            d=.07+i*.109
                            pos=Vector(F(q,d,-.049))
                            axis=Vector(radial(a,.19,1))
                            wing.rod(pos,pos+.013*axis,.012,shin,10)
                # Cross-ties at the top of the wing.
                if n%2==0:
                    pa=Vector(G(q,.9));pb=Vector(post(q,3.39))
                    wing.tube([tuple(pa),tuple(pb)],.021,shin,9)
                    for u in [.06,.94]:satin(wing,pa,pb,u,.212,.043,steel,8)
                if n==0:
                    pa=post(-1,3.3);pb=G(-1,.93)
                    wing.tube([pa,pb],.088,lite,14)
                    for t0 in [.047,.9]:
                        satin(wing,pa,pb,t0,.315,.126,zinc,14)
                        satin(wing,pa,pb,t0,.245,.131,shin,14)
        for gg,title in [(g,'八角层架与斜撑'),(glass,'分片玻璃'),(wing,'挑翼与紧固件'),(art,'莲纹蚀刻')]:
            if gg.v:gg.build('保护塔 | %02d层 · %s'%(j+1,title))
    # Native Cycles highlights. Metal uses material families 21–24.
    for h,x,y,power,size,col in [(38.7,11,-4,157,1.5,(.47,.72,1.)),(40.12,5.7,-1.7,127,1.3,(1.,.59,.24)),(39.92,7.41,.89,38,.82,(.68,.91,1.))]:
        point('塔翼 | 藏灯',place(x,y,h),col,power,size)
