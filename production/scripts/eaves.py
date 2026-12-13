"""Detail insert built in-place on the sixth floor. Units in metres.
The material studies inform the choice of ceramic types. Ornament, placement,
bell profile and lantern joinery are artistic interpretations.
"""
from kit import *
import bmesh
from tower import lathe,torus
import tower as T
R=5.42
E=7.57
H=45.70
W=E*tan(pi/8)
def replacepart(o,func):
    o.data=o.data.copy();bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if func(f.calc_center_median())],context='FACES')
    bm.to_mesh(o.data);bm.free();o.data.update()
def detailglaze(name,color,rough=.22):
    m=mat('六层精作 | '+name,color,13,rough)
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Coat Weight'].default_value=.69
    bs.inputs['Coat Roughness'].default_value=.147
    bs.inputs['Coat IOR'].default_value=1.51
    return m
def roof():
    deep=detailglaze('厚釉','154d49');cyan=detailglaze('孔雀蓝','26716b')
    green=detailglaze('铜绿釉','337361');lip=detailglaze('薄釉棱','629377')
    olive=detailglaze('松石','37695c');gold=detailglaze('赭黄','be883e')
    shade=detailglaze('瓦垄阴角','123833',.29);wood=mat('檐木 | 朱褐','773421',2,.39)
    g=Geo();n=round(2*W/.137)
    def edge(x,t):
        a=5.20+2.37*t
        return Vector((x*a/E,-a,H-1.31*(1-max(0,1-t)**1.8)+.65*abs(x/W)**3.5*t*t))
    def at(x,z,d):return (x,-E-d,z)
    def cord(x,z,r,d,w,m,num=32):
        g.tube([at(x+r*cos(i*tau/num),z+r*sin(i*tau/num),d) for i in range(num+1)],w,m,8)
    rng=random.Random(158)
    for i in range(n):
        x=(2*i/n-1)*W
        material=rng.choice([green,cyan,green,olive])
        z=edge(x,1).z-.029
        # Conic half-pipes, shingled in direction of rain, with raised overlaps.
        for l in range(7):
            end=1.-l/7
            start=max(0.,end-1./7-.011)
            p=[];f=[]
            for j,(dt,inc) in enumerate([(0,-.006),(.36,-.004),(.78,.0004),(.945,.0026),(.988,.002),(1,-.001),(1,-.009)]):
                q=start+(end-start)*dt
                b=edge(x,q);radius=.0515+inc-(.007*(1-q))
                for k in range(13):
                    a=-.22+(pi+.44)*k/12
                    p.append(tuple(b+Vector((radius*cos(a),0,.012+radius*sin(a)))))
                    if j and k:
                        v=len(p)-1;f.append((v-14,v-13,v,v-1))
            g.poly(p,f,material,True)
            q=edge(x,end)
            g.tube([q+Vector((radius*cos(a),0,.012+radius*sin(a))) for a in [v*pi/12 for v in range(13)]],.0029,deep,6)
        # Raised, rounded rims around the face of each green glazed end tile.
        g.tube([at(x,z+off,d) for d,off in [(-.096,.031),(-.032,.03),(-.005,.028),(.024,.022),(.043,.014),(.058,.004),(.064,0)]],[.044,.051,.055,.055,.058,.061,.062],material,34)
        g.rod(at(x,z,.061),at(x,z,.078),.062,deep,56,.060)
        g.rod(at(x,z,.078),at(x,z,.079),.053,shade,36)
        cord(x,z,.057,.078,.0056,material,40)
        cord(x,z,.049,.079,.0019,lip)
        cord(x,z,.044,.079,.0027,green)
        for k in range(16):
            a=tau*(k+.5)/16
            g.ball(at(x+.052*cos(a),z+.052*sin(a),.081),.0019,lip,7,4)
        # A coiled dragon and a pearl. Taper the clay strokes at both ends.
        def relief(pts,r,m):
            path=[at(x+a*.001,z+b*.001,.080+c*.001) for a,b,c in pts]
            g.tube(path,[.001*q for q in r],m,8)
        body=[(36*cos(.92+t)*exp(-.092*t),36*sin(.92+t)*exp(-.092*t),2.6) for t in [k*.175 for k in range(36)]]
        g.tube([at(x+a*.001,z+b*.001,.082)for a,b,d in body],[.002+.004*sin(pi*k/38)**.6 for k in range(36)],green,9)
        relief([(15,17,1),(4,10,3),(-14,9,5),(-26,2,6),(-18,-5,7),(-4,-5,4),(9,-14,3),(23,-18,2)],[2,5,6,5,4,6,5,1],cyan)
        relief([(-1,13,4),(-6,24,2),(-19,25,3),(-25,20,1)],[5,3,2,1],lip)
        relief([(-6,15,3),(-19,16,4),(-28,10,3)],[4,2,1],green)
        relief([(-17,-10,2),(-8,-15,3),(-17,-22,2),(-25,-20,1)],[2,3,2,1],olive)
        for a,b,r,m in [(-9,7,4,lip),(-11,7,2,deep),(-20,3,3,green),(18,12,7,gold)]:
            g.ball(at(x+a*.001,z+b*.001,.091),r*.001,m,12,7)
        for k in range(15):
            a,b,_=body[2*k+3]
            g.ball(at(x+a*.001,z+b*.001,.087),(.0025,.002,.003),olive if k%2 else cyan,7,4)
        # Suspended drip piece, pierced tip and molded double edge.
        x+=W/n;z=edge(x,1).z
        pts=[(-.067,-.042),(-.059,-.097),(-.042,-.115),(-.021,-.126),(0,-.159),(.021,-.126),(.042,-.115),(.059,-.097),(.067,-.042)]
        P=[at(x+u,z+off,d) for d in [.055,.071] for u,off in pts]
        F=[tuple(reversed(range(9))),tuple(range(9,18))]+[(k,k+9,(k+1)%9+9,(k+1)%9) for k in range(9)]
        g.poly(P,F,deep)
        g.tube(P[9:],.006,cyan,9)
        for s in [-1,1]:
            for decay,mm in [(1.,green),(.76,lip)]:
                g.tube([at(x+s*u*decay*.001,z-off*.001,.079) for u,off in [(0,146),(8,129),(18,115),(37,103),(42,88),(36,74),(23,76),(19,87),(24,91)]],[.003,.005,.005,.005,.005,.004,.004,.003,.001],mm,7)
        g.ball(at(x,z-.102,.081),(.008,.007,.021),gold,23,12)
    for d,h,r,m in [(.008,-.175,.021,gold),(.018,-.208,.014,wood),(.014,-.235,.011,T.gilt)]:
        g.tube([edge(W*j/48,1)+Vector((0,-.08-d,h)) for j in range(-48,49)],r,m,12)
    o=g.build('6层 | 西檐·盘龙衔珠勾头、如意滴水与搭接筒瓦');o.rotation_euler.z=-pi/2
    sister=link(bpy.data.objects.new('6层 | 西南檐·盘龙勾头、滴水与筒瓦',o.data));sister.rotation_euler.z=-pi/4
def bell(o):
    bronze=mat('铎 | 锡青铜','936440',15,.33,.72)
    patina=mat('铎 | 绿锈','406758',15,.53,.44)
    rim=mat('铎 | 磨亮的口沿','c6924e',15,.24,.83)
    black=mat('铎 | 阴刻','3a2d28',15,.5,.55)
    g=Geo()
    lathe(g,0,0,[(.026,-.061),(.041,-.064),(.063,-.073),(.088,-.087),(.101,-.106),(.107,-.137),(.108,-.206),(.111,-.254),(.118,-.289),(.132,-.321),(.147,-.341),(.152,-.351),(.153,-.357),(.15,-.361),(.138,-.36),(.133,-.351),(.124,-.333),(.113,-.317),(.098,-.277),(.095,-.247),(.088,-.14),(.076,-.101),(.012,-.083)][::-1],bronze,96)
    for r,z,w,m in [(.149,-.355,.0041,rim),(.136,-.323,.0045,rim),(.129,-.311,.0031,black),(.122,-.29,.004,patina),(.115,-.268,.003,bronze),(.111,-.257,.003,rim),(.108,-.171,.003,black),(.11,-.163,.0035,rim),(.107,-.131,.004,patina),(.105,-.12,.003,rim),(.101,-.104,.003,bronze),(.059,-.072,.003,rim)]:
        torus(g,0,0,z,r,w,m,64)
    for i in range(24):
        a=i*tau/24;u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0))
        def ring(r,x,z):return tuple(u*r+v*x+Vector((0,0,z)))
        for r,z in [(.108,-.147),(.117,-.278)]:g.ball(ring(r,0,z),.0047,rim,10,5)
        if i%2:continue
        for side in [-1,1]:
            P=[ring(.1095,side*x,z) for x,z in [(0,-.176),(.01,-.19),(.022,-.199),(.022,-.212),(.012,-.223),(0,-.251)]]
            g.tube(P,[.002,.0035,.0042,.0041,.003,.002],bronze,8)
            g.tube([ring(.11,side*(.016+.008*cos(j*.29)),-.222+.012*sin(j*.29)) for j in range(15)],.0027,patina,7)
        g.ball(ring(.112,0,-.21),(.007,.007,.014),rim,10,7)
    for z,r in [(-.055,.028),(-.008,.031)]:
        g.tube([(.029*cos(j*tau/36),0,z+r*sin(j*tau/36)) for j in range(37)],.0078,rim,12)
    g.rod((0,0,-.37),(0,0,-.079),.008,black,16)
    g.ball((0,0,-.326),(.043,.043,.048),black,28,16)
    g.rod((0,0,-.463),(0,0,-.348),.0047,rim,14)
    # Cast, ridged wind catcher, curved tip.
    for side in [-1,1]:
        g.poly([(0,.006*side,-.418),(-.072,0,-.517),(-.043,0,-.545),(0,.007*side,-.638),(.043,0,-.545),(.072,0,-.517),(0,.017*side,-.517)],[(u,(u+1)%6,6) for u in range(6)],bronze)
        for s in [-1,1]:
            g.tube([(0,.008*side,-.428),(s*.066,.003*side,-.517),(s*.041,.003*side,-.544),(0,.009*side,-.633)],.0026,rim,7)
        g.ball((0,.016*side,-.52),(.015,.004,.022),patina,18,10)
    n=g.build('铎·新铸');o.data=n.data;bpy.data.objects.remove(n,do_unlink=True)
def lamp():
    g=Geo();x=R*tan(pi/8)*.676;y=-R-.64;z=43.05
    m=mat('灯盏 | 紫铜包边','7f4930',15,.36,.68)
    bright=mat('灯盏 | 鎏铜','c48e4d',15,.247,.71)
    shade=mat('灯盏 | 云母透片','ffcf91',16,.45,0,1.32)
    dark=mat('灯盏 | 深铜','472c21',15,.43,.58)
    g.rod((x,y,z+.193),(x,y,44.253),.011,m,18)
    lathe(g,x,y,[(r,z+h)for r,h in [(.012,-.231),(.054,-.21),(.069,-.186),(.111,-.17),(.138,-.154),(.147,-.14),(.141,-.13),(.108,-.123)]],m,64)
    lathe(g,x,y,[(.126,z-.134),(.126,z+.135)],shade,12)
    lathe(g,x,y,[(r,z+h) for r,h in [(.164,.12),(.164,.127),(.157,.134),(.147,.139),(.122,.147),(.081,.169),(.053,.194),(.036,.226),(.02,.248)]],m,48)
    for h,r in [(-.218,.04),(-.184,.078),(-.153,.134),(-.134,.145),(-.119,.129),(-.092,.128),(.093,.129),(.116,.13),(.126,.163),(.148,.123),(.185,.061),(.227,.037)]:
        torus(g,x,y,z+h,r,.0036,bright,64)
    for i in range(12):
        def point(a,r,h):return (x+cos((a+i)*pi/6)*r,y+sin((a+i)*pi/6)*r,z+h)
        g.rod(point(0,.128,-.131),point(0,.128,.132),.0049,dark,10)
        g.rod(point(0,.131,-.131),point(0,.131,.132),.0022,bright,8)
        for sign in [-1,1]:
            g.tube([point(a,.128,sign*h)for a,h in [(0,.092),(.28,.092),(.5,.074),(.72,.092),(1,.092)]],.0026,m,9)
            for j in range(3):
                g.tube([point(j/3+a,.13,sign*h) for a,h in [(0,.104),(.167,.095),(.333,.104),(.167,.114),(0,.104)]],.00195,m,7)
        g.tube([point(0,r,h) for r,h in [(.164,.128),(.12,.15),(.08,.17),(.052,.201),(.032,.231)]],.0034,bright,9)
        g.ball(point(.5,.103,-.177),.0054,bright,12,7)
    ob=g.build('6层 | 西檐·灯窗·云母、铜胎与绞边');ob.rotation_euler.z=-pi/2
    for a in [pi,5*pi/4,3*pi/2]:
        n=link(bpy.data.objects.new('6层 | 近灯·卷口与云母',ob.data));n.rotation_euler.z=a+pi/2
        if a!=pi and a!=3*pi/2:continue
        n.location=T.radial(a,0,0,-2*x)
    n=link(bpy.data.objects.new('6层 | 转角灯·卷口与云母',ob.data));n.rotation_euler.z=5*pi/4+pi/2;n.location=T.radial(5*pi/4,0,0,-2*x)
    light=point_light('六层灯 | 烛心反照',(-6.24,-x,z),(1.,.54,.19),0.,.14)
    for t,w in [(74.,0.),(75.66,0.),(76,29.),(76.7,16.),(77.5,20.),(84,24.)]:
        light.data.energy=w;light.data.keyframe_insert(data_path='energy',frame=round(t*24)+1)
    bs=shade.node_tree.nodes.get('Principled BSDF')
    for t,power in [(75,0),(75.72,0),(76.2,3.1),(77,2.05),(84,2.28)]:
        a=bs.inputs['Emission Strength'];a.default_value=power;a.keyframe_insert(data_path='default_value',frame=round(t*24)+1)
point_light=point
def enhance(sc):
    T.palette();flags=[]
    for o in list(sc.objects):
        if o.name.startswith('6层 |') and any(abs(o.rotation_euler.z-a)<.01 for a in (1.5*pi,1.75*pi,2.*pi)):
            if '筒瓦' in o.name and o.rotation_euler.z<6:
                replacepart(o,lambda p:p.y<-E-.022 and p.z>44.19+.59*abs(p.x/W)**3.5 and abs(p.x)<W-.002)
                flags.append('edge')
            elif '琉璃栏' in o.name:
                replacepart(o,lambda p:(abs(p.x-R*tan(pi/8)*.676)<.20 and o.rotation_euler.z<6 or abs(p.x+R*tan(pi/8)*.676)<.20) and abs(p.y+R+.64)<.20 and abs(p.z-43.05)<.56)
                flags.append('lamp')
        if o.name.startswith('风铎') and (o.location-Vector((-E,-W,44.835))).length<.04:
            bell(o);flags.append('bell')
    assert len(flags)==6,flags
    roof();lamp()
