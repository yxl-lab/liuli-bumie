"""Original river foreground, SI metres. Built for 24 fps. Coordinates are
in the same river system as grounds.py. This is an artistic boat type, not
a record of a particular boat or a dated tree from the site.
"""
from math import *
from random import Random
from kit import Geo, mat, empty, point, Vector
from grounds import span, loft, river, S

def M(name,hexstr,*p):return mat('渡口 | '+name,hexstr,*p)
def key(o,t):
    for a in ('location','rotation_euler'):o.keyframe_insert(a,frame=1+round(24*t))

def boat(parent):
    rng=Random(1431)
    skiff=empty('01 乌篷 · 逐流与横摇',parent)
    # Local x points to the bow, negative y is starboard.
    warm=M('桐油','703b23',2,.36)
    edge=M('榆木','a16d40',2,.43)
    wood=M('舷板','512e24',2,.56)
    deep=M('沥青','251a16',2,.74)
    bamboo=M('篾','c18f5c',2,.64)
    brass=M('铜环','bd8f55',3,.31,.64)
    linen=M('苎麻','aa8354',4,.83)
    mats=[M('乌篷'+str(i),s,4,.74) for i,s in enumerate(['574539','6b5041','534638','4b3929','76604a'])]
    deck=[M('船板'+str(i),s,2,.58) for i,s in enumerate(['724e39','754731','533121','5a372a','5c4132'])]
    glow=M('风灯','ffbb65',11,.46,0,8.7)
    amber=M('灯芯','ffdb8e',11,.46,0,13.5)
    g=Geo()
    def H(a):return .445+.37*a**4+.22*max(a,0)**7
    def W(a):return 1.17*(1-.86*abs(a)**3.1)-.04*a
    def plank(a,h,s,r=1):
        return (5*a*(1+.1*h),s*(W(a)*r)*(1+.325*h-.34*h*h),H(a)+h)
    for s in S:
        for j in range(6):
            loft(g,[[plank(a,(j-6)*.15+b,s) for a in span(-1,1,40)] for b in [0,.144]],
                 [deep,deep,wood,warm,wood,warm][j],True,s>0)
        for h,thick,m in [(-.36,.024,deep),(-.18,.031,deep),(-.155,.019,edge),(-.02,.054,wood),(.015,.033,warm)]:
            g.tube([plank(a,h,s) for a in span(-1,1,48)],thick,m,7)
        for a in span(-.896,.89,27):
            c=plank(a,-.08,s,1.005)
            g.ball(c,.015,brass,6,4)
        g.tube([(5*s,0,H(s)+.025),(4.89*s,0,H(s)-.29),(4.56*s,0,H(s)-.91)],[.064,.092,.071],deep,8)
        for j in range(6):
            loft(g,[[plank(s,(j-6)*.15+b,d) for d in S] for b in [0,.15]],wood)
    for v in span(-.986,.986,50):
        g.box((v*5,0,H(v)-.095),(.193,W(v)*1.96,.068),rng.choice(deck),(0,-atan((H(v+.02)-H(v-.02))/.2),0))
    for x in [-4.23,-2.27,2.14,4.23]:
        g.box((x,0,H(x/5)+.061),(.19,W(x/5)*2.1,.141),wood)
        if abs(x)>4:
            for s in S:g.rod((x,s*.34,.51),(x,s*.34,.88),.043,deep,8)
    g.build('02 船身 · 挂板与舷口',skiff)
    # Three overlapping fore-and-aft woven covers with raised hoop ribs.
    g=Geo()
    for j in range(3):
        x0=-2.19+1.41*j
        r=1.012+.048*(1-abs(j-1))
        def rib(x,a,b=0):return (x,(r+b)*sin(a),.558+(1.50+b+.072*(j==1))*cos(a))
        a=span(-1.57,1.57,52)
        for k,(u,v) in enumerate(zip(a,a[1:])):
            loft(g,[[rib(x,b) for x in [x0,x0+1.433]] for b in [u,v]],rng.choice(mats),True)
            g.rod(rib(x0,u,.008),rib(x0+1.433,u,.008),.009,deep if k%4 else wood,4)
        for x in span(x0,x0+1.433,7):
            rim=x==x0 or x>x0+1.4
            g.tube([rib(x,u,.021) for u in a],.039 if rim else .011,wood if rim else deep,6)
            if rim:g.tube([rib(x-.019,u,.034) for u in a],.014,edge,5)
        for side in S:
            for ang in [1.44,1.09,.64]:
                g.rod(rib(x0,side*ang,.032),rib(x0+1.433,side*ang,.032),.021,deep,6)
        if j!=1:
            # A short woven valance with visible ties and rolled lower edge.
            X=x0 if j==0 else x0+1.433
            for u in span(-.78,.78,28):
                g.rod((X,u,1.522),(X,u,rib(X,asin(u/r))[2]),.027,mats[3],5)
            g.rod((X,-.786,1.515),(X,.786,1.515),.056,warm,10)
            for s in S:
                g.rod((X,s*.68,1.49),(X,s*.68,1.743),.019,linen,6)
                g.box((X,s*.72,.736),(.09,.55,.56),wood)
    for s in S:
        for z in [.491,.601]:g.box((-.043,s*1.041,z),(4.45,.098,.104),warm)
        for x in span(-2.19,2.061,7):
            g.rod((x,s*1.078,.438),(x,s*1.059,.904),.032,wood,7)
            for z in [.55,.58,.61]:g.rod((x,s*1.092,z),(x,s*1.092,z+.027),.038,linen,6)
    g.build('03 乌篷 · 三道竹梁与押条',skiff)
    # Cargo baskets, bamboo fenders, line tub and a coil.
    g=Geo()
    for x,y,z,h,r in [(2.17,.54,.393,.65,.27),(2.75,.45,.415,.53,.264),(3.47,-.43,.477,.392,.26),(-2.165,.58,.415,.41,.231)]:
        g.rod((x,y,z),(x,y,z+h),r*.83,wood,14,r)
        for j in range(15):
            a=j/15
            g.rod((x,y,z+h*a),(x,y,z+h*(a+.037)),r*(.85+.17*a),linen if j%3 else bamboo,14)
        for a in span(0,tau,10)[:-1]:
            g.rod((x+.85*r*cos(a),y+.85*r*sin(a),z),(x+1.03*r*cos(a),y+1.03*r*sin(a),z+h),.015,wood,5)
    g.tube([(3.017+(.1+a*.005)*cos(a),-.18+(.069+.004*a)*sin(a),.446+.012*cos(a*.3)) for a in span(0,tau*5,118)],.016,linen,6)
    g.build('04 箩筐 · 麻绳与篾篓',skiff)
    g=Geo()
    g.tube([(3.21,-.229,.489),(3.18,-.223,1.954),(3.24,-.208,2.259),(3.47,-.179,2.419),(3.743,-.146,2.374),(3.93,-.13,2.181)],
           [.046,.031,.029,.024,.021,.016],wood,8)
    g.rod((3.93,-.13,2.181),(3.93,-.13,2.061),.009,deep,6)
    g.build('05 船头 · 挑灯竹竿',skiff)
    ck=empty('06 风灯 · 微摆',skiff);ck.location=(3.93,-.13,2.068)
    g=Geo()
    g.rod((0,0,-.461),(0,0,-.016),.163,glow,10,.159)
    g.ball((0,0,-.232),(.167,.167,.187),amber,14,8)
    for z in [-.487,-.045]:
        g.rod((0,0,z),(0,0,z+.054),.195,deep,10)
        g.rod((0,0,z+.014),(0,0,z+.032),.197,brass,10)
    for a in span(0,tau,10)[:-1]:
        g.rod((.17*cos(a),.17*sin(a),-.467),(.17*cos(a),.17*sin(a),-.025),.009,deep,6)
    g.rod((0,0,-.48),(0,0,-.634),.029,warm,7,.007)
    g.build('07 灯芯 · 十棱纸罩',ck)
    o=point('秦淮 · 灯罩内火',(.0,-.25,-.233),(1,.523,.216),35,.146);o.parent=ck
    o=point('秦淮 · 船舱漫反射',(2.409,-.51,1.391),(1,.444,.21),16,.288);o.parent=skiff
    # Ferryman. Both wrists and the upper body rock around the same pivot
    # as the sweep. The coat tails overlap the hips while his feet stay set.
    indigo=M('旧青布','384048',4,.78)
    blue=M('短褂','5c625f',4,.82)
    skin=M('舟子','a66c46',5,.69)
    hair=M('发','281e1d',4,.63)
    g=Geo()
    for s in S:
        g.ball((-2.936+s*.22,.11+s*.14,.511),(.14,.079,.065),hair,10,6)
        g.tube([(-2.937+s*.22,.11+s*.14,.506),(-2.873+s*.18,.132+s*.114,.892),(-2.994+s*.093,.083+s*.075,1.266)],[.071,.109,.151],indigo,10)
    g.rod((-3.02,.083,.98),(-2.977,.064,1.433),.312,blue,14,.183)
    g.rod((-3.662,-.467,.47),(-3.662,-.467,.889),.061,edge,8)
    g.build('08 舟人 · 扎脚与橹座',skiff)
    sweep=empty('09 舟人 · 摇橹',skiff);sweep.location=(-3.662,-.467,.859)
    g=Geo()
    def arm(x):return (-3.662+x,-.467+.236*x,.859+.613*x)
    g.rod(arm(-2.44),arm(1.36),.054,edge,9,.031)
    g.rod(arm(-1.51),arm(-2.266),.069,wood,9,.112)
    g.rod(arm(1.332),arm(1.41),.047,warm,8)
    g.tube([(-2.99,.071,1.184),(-2.949,.043,1.372),(-2.851,.015,1.627),(-2.795,.025,1.815)],[.22,.192,.218,.166],blue,14)
    g.rod((-2.961,.064,1.319),(-2.942,.038,1.412),.218,deep,14)
    g.rod((-2.817,.035,1.754),(-2.766,.032,1.965),.087,skin,9)
    g.ball((-2.755,.013,1.985),(.115,.115,.163),skin,12,8)
    g.ball((-2.791,.031,2.046),(.117,.125,.133),hair,12,7)
    g.ball((-2.651,-.036,1.992),(.023,.026,.039),skin,6,4)
    g.rod((-2.735,.018,2.041),(-2.774,.036,2.259),.358,mats[4],23,.055)
    g.rod((-2.735,.018,2.027),(-2.735,.018,2.051),.359,edge,23)
    for a in span(0,tau,24)[:-1]:
        g.rod((-2.735+.347*cos(a),.018+.347*sin(a),2.042),(-2.774+.059*cos(a),.036+.059*sin(a),2.259),.007,wood,4)
    for s in S:
        wrist=arm(1.065+s*.262)
        g.tube([(-2.83,.162*s,1.753),(-2.841+.14*s,-.127+.144*s,1.443),wrist],[.125,.111,.074],blue,10)
        g.ball(wrist,(.057,.067,.057),skin,9,6)
        g.rod((-2.769,.078*s,1.975),(-2.704,.29*s,2.05),.009,linen,5)
    g.v=[(x+3.662,y+.467,z-.859) for x,y,z in g.v]
    g.build('10 舟人 · 斗笠、短褂与乌木橹',sweep)
    for t in span(35,105,420):
        q=t-97;tm=max(-14,q)
        skiff.location=(-93.6-.68*tm,143.5-.733*tm,-1.979+.018*sin(q*2.16)+.011*cos(q*3.94))
        skiff.rotation_euler=(.014*cos(q*2.5),.009*sin(q*2.17),atan2(-.733,-.68)+.014*sin(q*.867))
        ck.rotation_euler=(.072*sin(q*2.96),.058*sin(q*3.32),.16*cos(q*.84))
        sweep.rotation_euler=(0,.048*sin(q*4.29),.169*cos(q*2.145))
        for ob in [skiff,ck,sweep]:key(ob,t)

def build(sc,i):
    if i!=3:return
    parent=empty('外秦淮 · 归舟与江枫')
    boat(parent)
    bough(parent)

def bough(parent):
    """Riparian tree with a long lateral bough. Its terminal sprays make
    a changing near silhouette. Coordinates are fixed in the scene."""
    rng=Random(30491);u=rng.uniform
    bark=M('老干','332a23',2,.81)
    blades=[M('夜叶'+str(j),c,9,.75) for j,c in enumerate(['364331','2b3327','263627','505036','393c22','4b543e'])]
    g=Geo()
    def V(x,y,h):
        return Vector((x,y,14.763+.26*(x+134)-.208*(y-162)+.0037*max(0,-x-135)**2+h))
    def leaf(base,d,r):
        lateral=d.cross(Vector((0,u(.26,1.),u(.16,1.12)))).normalized()
        d=d.normalized()
        m=rng.choice(blades)
        # Folded lanceolate leaf, pointed tip with one slope each side.
        g.poly([base,base+r*(d*.54+lateral*.278),base+r*d+Vector((0,0,-.033)),base+r*(d*.43-lateral*.297),base+r*d*.414+Vector((0,0,.006))],
               [(0,1,4),(4,1,2),(2,3,4),(4,3,0)],m)
    def spray(x,y,h,a,r):
        start=V(x,y,h)
        x1=x+cos(a)*r;y1=y+sin(a)*r
        mid=V(x1,y1,h*u(.42,1.1))
        g.rod(start,mid,.024,bark,5,.01)
        for i in range(5):
            v=a+i*2.4
            base=start.lerp(mid,u(.33,1.))
            n=Vector((cos(v),sin(v),u(-.28,.57)))
            p=base+n*u(.199,.57)
            g.rod(base,p,.011,bark,4,.004)
            for k in range(4):
                angle=v+2.4*k
                q=Vector((cos(angle),sin(angle),u(-.6,.52)))
                org=base.lerp(p,.57+k*.14)
                for s in S:
                    d=(q*s+n*.46).normalized()
                    leaf(org,d,u(.129,.294))
            leaf(p,n,u(.166,.267))
    def twig(path,rs,repeat):
        stem=[V(*p) for p in path];g.tube(stem,rs,bark,7)
        for j in range(1,len(path)):
            x,y,h=path[j]
            angle=atan2(y-path[j-1][1],x-path[j-1][0])
            for k in range(repeat):
                spray(x,y,h,angle+u(-1.83,1.83),u(.49,1.28))
    # Tree roots rise out of the far abutment, safely clear of the channel.
    b1=[(-128.4,198.5,-.88),(-129.2,197.9,4.6),(-129.3,195.4,9.21),(-128.7,191.8,12.5),(-128.9,186,15.45),(-130,182,15.64),(-131,177,15.562)]
    b2=[(-132,173,2.47),(-133,169,1.276),(-135.55,166,1.291),(-136.61,163.4,.337),(-139.12,161.2,.847),(-139.73,158.9,1.116),(-141.98,157.76,.562),(-142.59,156.19,1.337)]
    g.tube([Vector(j) for j in b1]+[V(*j) for j in b2],[1.1,.91,.823,.78,.726,.672,.629,.585,.474,.373,.304,.241,.16,.069,.018],bark,10)
    twig([b2[1],(-133.13,166,1.33),(-133.97,164.4,.411),(-133.46,162,.488),(-134.22,161.2,.857)],[.24,.14,.093,.047,.019],4)
    twig([b2[2],(-138,166.91,.68),(-139.37,166.62,.426),(-141.581,166.033,.323),(-142.07,165.51,.098)],[.213,.163,.119,.055,.023],5)
    twig([b2[3],(-137.778,164.272,.128),(-139.674,163.54,.202),(-141.217,163.61,1.327),(-142.457,162.268,.722)],[.129,.091,.06,.031,.019],3)
    twig([b2[4],(-140.624,161.464,.828),(-141.776,160.977,.568),(-142.128,159.663,.286)],[.113,.071,.034,.014],4)
    twig([b2[5],(-138.388,158.44,1.542),(-137.459,157.17,.917),(-137.719,156.293,.725)],[.101,.047,.024,.012],3)
    twig([b2[6],(-143.5,158.53,.919),(-144.161,158.39,.437),(-145.18,158.481,.645)],[.071,.044,.025,.012],3)
    twig([b2[7],(-143.075,155.674,1.602),(-144.148,155.352,1.174)],[.034,.019,.011],2)
    # Two smaller lateral branchlets break up the canopy.
    twig([b2[2],(-139.1,168.73,1.82),(-142.54,167.2,1.398),(-143.3,166.41,.506),(-144.2,164.6,.039)]
         ,[.169,.133,.075,.039,.014],3)
    twig([b2[3],(-139.7,162.86,1.456),(-141.98,163.6,1.598),(-143.916,163.726,1.42),(-146.74,162.54,1.103),(-147.25,161.65,.415)]
         ,[.132,.096,.081,.074,.042,.021],3)
    twig([(-143.916,163.726,1.42),(-145.5,163.468,.76),(-146.345,162.23,.215)],[.05,.027,.011],3)
    twig([(-146.74,162.54,1.103),(-147.341,163.26,.87),(-148.178,162.91,.589)],[.035,.024,.011],3)
    for t in range(5):
        stem=Vector(b1[2+t])
        aa=1.2+t*1.95
        for j in range(4):
            q=aa+j*.24
            tip=stem+Vector((cos(q)*8,sin(q)*6+1.6,12-j*2.2))
            mid=stem.lerp(tip,.47)+Vector((.6,-.37,.38))
            g.tube([stem,mid,tip],[.257,.172,.085],bark,7)
            for k in range(2):
                g.ball(tip+Vector((u(-1.5,1.5),u(-1.5,1.5),u(-1.,1.))),(u(2,3.5),u(2.,4.2),u(1.5,2.64)),rng.choice(blades),9,6)
    g.build('秦淮 · 夜枝',parent)
