"""Western eave ceramic profile, carved dragon, pearl, scallops and drip relief."""
from eaves import *
def replace(sc):
    bpy.context.window.scene=sc
    if sc.get("tiles5"):return
    old=[o for o in sc.objects if o.name.startswith("6层 |") and "盘龙" in o.name]
    assert len(old)==2,[o.name for o in old]
    folder=old[0].users_collection[0]
    for ob in old:bpy.data.objects.remove(ob,do_unlink=True)
    T.palette();roof()
    for ob in list(sc.collection.objects):
        if ob.name.startswith("6层 |") and "盘龙" in ob.name and folder!=sc.collection:
            folder.objects.link(ob);sc.collection.objects.unlink(ob)
    sc["tiles5"]=1
def roof():
    deep=detailglaze('厚釉','154d49');cyan=detailglaze('孔雀蓝','26716b')
    green=detailglaze('铜绿釉','337361');lip=detailglaze('薄釉棱','629377')
    olive=detailglaze('松石','37695c');gold=detailglaze('赭黄','be883e')
    shade=detailglaze('瓦垄阴角','123833',.29);wood=mat('檐木 | 朱褐','773421',2,.39)
    amber=detailglaze('凝蜜金边','b3782e',.18);bronze=detailglaze('深琥珀','96552b',.27)
    cream=detailglaze('玉白圆钉','c7ad78',.26);obsidian=detailglaze('点睛','231d15',.17)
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
        rich=(-1.46<=x<=2.40)
        trim=amber if i%7!=0 else bronze
        # Rounded ogee, clay fillets, band of vermilion and a run of gilt bosses.
        def cyl(t,r,m,r2=None):
            g.rod(at(x,z,t*.001),at(x,z,(t+1.5)*.001),r*.001,m,72,(r2 or r)*.001)
        def band(rad,w,y,color):
            cord(x,z,rad*.001,y*.001,w*.001,color,68)
        g.tube([at(x,z+off,d) for d,off in [(-.096,.031),(-.032,.03),(-.005,.028),(.024,.022),(.043,.014),(.058,.004),(.064,0)]],[.044,.051,.055,.055,.058,.061,.062],material,42)
        g.rod(at(x,z,.061),at(x,z,.078),.062,deep,68,.060)
        cyl(77,54,shade);band(57,5.5,77,material)
        band(60.2,1.18,81.1,trim)
        band(51,1.8,79.8,deep);band(49.3,1.03,80.4,trim)
        band(46.4,1.65,79,cyan)
        for k in range(26):
            a=tau*(k+.5)/26
            g.ball(at(x+.0545*cos(a),z+.0545*sin(a),.0818),(.00164,.00154,.00163),cream if k%2 else trim,8,5)
        def relief(knots,material,depth=84,steps=4):
            vv=[];radius=[]
            for j,(a,b) in enumerate(zip(knots,knots[1:])):
                aa=knots[max(0,j-1)];bb=knots[min(len(knots)-1,j+2)]
                for w in range(steps if rich else 2):
                    t=w/(steps if rich else 2)
                    u,v,r=[.5*(2*x0+(y-xp)*t+(2*xp-5*x0+4*y-yn)*t*t+(3*(x0-y)+yn-xp)*t*t*t) for xp,x0,y,yn in zip(aa,a,b,bb)]
                    vv.append(at(x+.001*u,z+.001*v,.001*(depth+.19*r)))
                    radius.append(.001*max(.33,r))
            u,v,r=knots[-1]
            vv.append(at(x+.001*u,z+.001*v,.001*(depth+.19*r)));radius.append(.001*r)
            g.tube(vv,radius,material,10 if rich else 7)
        # Dragon in profile, head, muzzle, eye, streaming crest, beard and claws.
        body=[(-7,14,8),(-19,16,7),(-25,9,6),(-24,0,5),(-14,-7,5),(12,-10,6.2),(22,-19,5.3),(20,-28,3.8),(7,-35,3.6),(-6,-34,2),(-11,-29,.5)]
        spiral=[(25,9,.5),(30,14,2.3),(25,24,3.8),(10,31,4),(-10,31,5),(-28,21,5.6),(-36,4,5.4),(-33,-12,4.6),(-25,-21,5.5),(-10,-24,5),(1,-20,2.7),(-6,-16,.5)]
        relief(spiral,green,81);relief(body,olive,82)
        relief([(-13,9,3),(-6,6,4.7),(4,4,3.3),(2,1,1.2),(-10,1,.4)],lip,84)
        relief([(-14,11,4),(-6,12,5.6),(4,11,3.7),(8,8,2),(10,12,.6)],green,86)
        relief([(0,15,1),(-8,22,2.9),(-16,23,1.6),(-23,29,.35)],trim,86)
        relief([(-9,20,2.45),(-4,26,1.6),(-6,30,.35)],trim,86)
        relief([(-9,15,1.2),(-19,21,3.3),(-31,20,1.1),(-28,24,.37)],cyan,87)
        relief([(-16,14,2.3),(-27,13,1.38),(-31,6,.7)],lip,88)
        relief([(4,12,1.2),(13,16,.9),(15,22,.7),(21,22,.32)],cream,86)
        relief([(-7,3,1.45),(-2,-2,1.2),(9,-5,.81),(13,-1,.3)],cream,86)
        relief([(-22,-3,2.65),(-19,-10,1.9),(-26,-14,2.4),(-23,-19,.39)],green,85)
        relief([(13,-11,2.6),(19,-16,2.8),(30,-13,2.4),(33,-7,.4)],lip,86)
        for a,b,r,m,dd in [(-6,14,3.34,cream,91),(-5.2,14.3,2,obsidian,93),(6,10,1.64,trim,90),(23,3,8.45,deep,81),(23,3,7.72,gold,85),(23,3,6.05,trim,89)]:
            g.ball(at(x+a*.001,z+b*.001,.001*dd),r*.001,m,20 if rich else 11,11 if rich else 6)
        if rich:
            # Graduated raised scales follow the curl instead of equidistant dots.
            for j in range(17):
                a=1.12+.211*j
                q=33.45+1.52*sin(3*a)
                u,v=q*cos(a),q*sin(a)
                relief([(u+b*cos(a)-c*sin(a),v+b*sin(a)+c*cos(a),rad) for b,c,rad in [(-3.9,-.57,.29),(-1.98,1.45,1.1),(.64,1.96,1.25),(3.9,-1.41,.35)]],lip,86.55,2)
            for a,b in [(-18,4),(-17,-9),(-12,-11),(-7,-12),(-2,-12),(3,-12),(8,-12),(13,-14),(18,-18)]:
                g.ball(at(x+a*.001,z+b*.001,.088),(.00175,.00135,.00155),trim,9,4)
        # Suspended drip piece, pierced tip and molded double edge.
        x+=W/n;z=edge(x,1).z
        pts=[(-.067,-.042),(-.059,-.097),(-.042,-.115),(-.021,-.126),(0,-.159),(.021,-.126),(.042,-.115),(.059,-.097),(.067,-.042)]
        P=[at(x+u,z+off,d) for d in [.055,.071] for u,off in pts]
        F=[tuple(reversed(range(9))),tuple(range(9,18))]+[(k,k+9,(k+1)%9+9,(k+1)%9) for k in range(9)]
        g.poly(P,F,deep)
        g.tube(P[9:],.006,cyan,9)
        for s in [-1,1]:
            for decay,mm in [(1.,green),(.76,trim)]:
                relief([(s*decay*u,-off,r) for u,off,r in [(0,146,2),(8,129,4),(18,115,4.5),(37,103,4.6),(42,88,4),(36,74,4),(23,76,4),(19,87,3),(24,91,1)]],mm,76)
            relief([(s*u,-off,r) for u,off,r in [(4,125,.5),(11,110,2.4),(16,94,3.1),(11,72,1.4),(1,61,.5)]],cyan,79)
        relief([(0,-132,.4),(0,-107,6.4),(0,-98,8.5),(0,-88,4),(0,-78,.5)],trim,80)
        g.ball(at(x,z-.066,.083),(.0034,.0034,.0033),cream,15,7)
    for d,h,r,m in [(.008,-.175,.021,gold),(.018,-.208,.014,wood),(.014,-.235,.011,T.gilt)]:
        g.tube([edge(W*j/48,1)+Vector((0,-.08-d,h)) for j in range(-48,49)],r,m,12)
    o=g.build('6层 | 西檐·盘龙衔珠勾头、如意滴水与搭接筒瓦');o.rotation_euler.z=-pi/2
    sister=link(bpy.data.objects.new('6层 | 西南檐·盘龙勾头、滴水与筒瓦',o.data));sister.rotation_euler.z=-pi/4
