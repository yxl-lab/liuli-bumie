"""Nine galleries and protective structure. Local X along the face, local -Y out."""
from kit import *
from camera import LEVELS
import interior
T=tan(pi/8);C=cos(pi/8)
def palette():
    global jade,pine,gilt,leaf,cream,verm,brass,walnut,void,stone,cel,tiles,bronze,wick,silk,patina,iron,mortar,flame
    jade=mat('碧瓦 | 水绿','2f5b52',13,.24)
    pine=mat('瓦沟 | 松绿','1c3535',13,.25)
    cel=mat('青釉 | 栏板','47786a',13,.24)
    gilt=mat('黄琉璃 | 琥珀','a6743f',13,.23)
    leaf=mat('黄釉 | 莲瓣','cd9f5d',1,.21)
    cream=mat('瓷白 | 压边','e8ddc5',13,.2)
    verm=mat('朱漆 | 檐柱','7c3724',2,.38)
    walnut=mat('檀 | 门','55251c',2,.45)
    void=mat('暗室','201617',2)
    stone=mat('麻石 | 须弥座','90877c')
    brass=mat('贴金 | 刹','d1a259',3,.21,.76)
    bronze=mat('铎 | 熟铜','90613a',3,.27,.65)
    patina=mat('铎 | 铜绿','385348',3,.33,.57)
    iron=mat('铁 | 索','45372d',3,.49,.62)
    mortar=mat('糯米灰缝','70625b')
    tiles=[mat('白瓷贴面 '+str(j),c,13,.26) for j,c in enumerate(['ded9c7','e6ddc9','eae3d2','e5ddcb','f2ebd9'])]
    silk=mat('灯窗 | 云母','ffa342',11,.37,0,2)
    wick=mat('光 | 灯油','ffca70',11,.2,0,9)
    flame=mat('灯影 | 室内','df8034',11,.24,0,.54)
def ring(g,z,r,h,material,rt=None):
    n=8
    P=[(rad*cos(tau*(i+.5)/8)/C,rad*sin(tau*(i+.5)/8)/C,zz) for zz,rad in [(z,r),(z+h,rt or r)] for i in range(n)]
    g.poly(P,[(i,(i+1)%8,8+(i+1)%8,i+8) for i in range(8)]+[tuple(range(8,16)),tuple(reversed(range(8)))],material)
def radial(a,r,z,u=0):
    return (r*cos(a)-u*sin(a),r*sin(a)+u*cos(a),z)
def repeat(g,name,skip=(),angles=range(8)):
    first=None
    for i in angles:
        if i in skip:continue
        if first is None:first=o=g.build(name)
        else:o=link(bpy.data.objects.new(name,first.data))
        o.rotation_euler.z=pi*.5+i*pi*.25
    return first
def lathe(g,x,y,points,m,n=32):
    p=[];f=[]
    for j,(r,z) in enumerate(points):
        for i in range(n):
            a=tau*i/n;p.append((x+cos(a)*r,y+sin(a)*r,z))
            if j:
                b=(j-1)*n+i;c=(j-1)*n+(i+1)%n;f.append((b,c,c+n,b+n))
    g.poly(p,f,m,True)
def torus(g,x,y,z,r,rad,m,n=32):
    lathe(g,x,y,[(r+rad*cos(i*tau/7),z+rad*sin(i*tau/7)) for i in range(8)],m,n)
def bellshape():
    g=Geo()
    lathe(g,0,0,[(.145,-.36),(.153,-.349),(.117,-.296),(.108,-.118),(.07,-.078),(.02,-.064),(.008,-.052)],bronze,16)
    for z,r in [(-.32,.134),(-.13,.112),(-.16,.112)]:torus(g,0,0,z,r,.008,patina,12)
    g.rod((0,0,-.47),(0,0,.035),.014,iron,6)
    g.ball((0,0,-.348),.042,bronze,8,5)
    g.poly([(0,0,-.43),(-.074,0,-.53),(0,0,-.648),(.074,0,-.53)],[(0,1,2,3)],bronze)
    return g
def bell(pos,scale=1):
    global nb,first_bell
    if nb==0:first_bell=o=bellshape().build('风铎 | 悬舌与风招')
    else:o=link(bpy.data.objects.new('风铎 | 悬舌与风招',first_bell.data))
    nb+=1;o.location=pos;o.scale=(scale,)*3
    t0=nb*.78
    for f in range(840,2540,9):
        t=f/24;val=.108*sin(t*4.6+t0)*(.59+.41*sin(.97*t+t0))
        o.rotation_euler=(val,.8*val+.043*sin(t*5.1+t0),t0);o.keyframe_insert(data_path='rotation_euler',frame=f+1)
def lamp(g,x,y,z):
    g.rod((x,y,z+.22),(x,y,z+.53),.016,bronze,6)
    lathe(g,x,y,[(.03,z-.24),(.145,z-.155),(.158,z-.13),(.11,z-.105)],bronze,8)
    lathe(g,x,y,[(.122,z-.126),(.122,z+.12)],silk,8)
    lathe(g,x,y,[(.165,z+.118),(.155,z+.14),(.03,z+.228)],bronze,8)
    g.ball((x,y-.123,z),(.036,.017,.076),wick,8,4)
    for a in range(4):
        p=x+.124*cos(a*pi/2+.785);q=y+.124*sin(a*pi/2+.785)
        g.rod((p,q,z-.137),(p,q,z+.143),.008,bronze,4)
def roof(j,r,top,porch=False):
    g=Geo();e=12.45 if porch else r+(2.15 if j<8 else 2.42)
    inside=.66 if j==8 else r-.22
    drop=1.95 if porch else 3.12 if j==8 else 1.31
    def xyz(u,t):
        a=inside+(e-inside)*t
        z=top-drop*(1-(1-t)**1.8)+(.79 if porch else .65)*abs(u)**3.5*t*t
        return Vector((a*T*u,-a,z))
    nu=round(e*2*T/.137);nv=9 if j==8 or porch else 5
    p=[xyz(2*i/nu-1,l/nv) for l in range(nv+1) for i in range(nu+1)]
    g.poly(p,[(a,a+1,a+nu+2,a+nu+1) for a in range(len(p)-nu-1) if a%(nu+1)!=nu],pine,True)
    for i in range(nu):
        u=2*i/nu-1;pts=[xyz(u,l/nv) for l in range(nv+1)]
        g.tube(pts,.049 if j!=8 else [.022+.031*l/nv for l in range(nv+1)],jade if i%7 else cel,5)
        end=pts[-1];q=end+Vector((0,-.07,-.029))
        g.rod(end,q,.058,cel,7);g.rod(q,q+Vector((0,-.017,0)),.033,jade,6)
        if i%2==0:
            g.tube([p-Vector((0,0,.196)) for p in pts],.062,verm,5)
    for dz,off,rr,material in [(-.105,0,.068,pine),(-.214,.023,.08,verm),(-.275,.09,.05,gilt),(-.41,.48,.11,pine)]:
        g.tube([xyz(u/10,1)+Vector((0,off,dz)) for u in range(-10,11)],rr,material,6)
    pp=[xyz(1,l/10)+Vector((0,0,.08)) for l in range(11)];v=pp[-1]
    pp.extend([v+Vector((.06,-.15,.12)),v+Vector((.08,-.195,.248)),v+Vector((.075,-.157,.33))])
    g.tube(pp,[.117]*11+[.093,.067,.015],cel,8)
    # Carved running ridges, end caps and tiered drip blades.
    for i in range(nu):
        q=xyz(2*(i+.5)/nu-1,1)
        g.poly([tuple(q+Vector((x,y,z))) for x,y,z in [(-.06,-.026,-.064),(.06,-.026,-.064),(.034,-.038,-.104),(0,-.052,-.169),(-.034,-.038,-.104)]],[(0,4,3,2,1)],jade if i%5 else cel)
    for step in range(4):
        g.tube([p+Vector((-.04*step,.017*step,.065+.036*step)) for p in pp[:11]],.045,jade if step!=2 else gilt,6)
    v=pp[10]
    for l in [7,8,9]:
        q=pp[l];g.ball(q+Vector((0,0,.113)),(.064,.084,.118),leaf,7,4)
    for i in range(8):
        bell(radial((i+.5)*pi/4,e/C,xyz(1,1).z-.205))
    # Interlocking per-face bracket shelves on horizontal lintels
    a=11.18 if porch else r+.14
    z=top-drop-.57;w=a*T
    for dz,depth,h,material in [(0,.22,.24,pine),(-.18,.12,.14,verm),(-.29,.06,.083,gilt),(.19,.21,.095,cel)]:
        g.box((0,-a-depth,z+dz),(2*w,.26,h),material)
    count=7 if w>2.65 else 5
    for u in range(count):
        x=(u*2/(count-1)-1)*(w-.15)
        for b in range(3):
            g.box((x,-a-.26*b,z+.04+b*.14),(.23+.27*b,.23,.118),[gilt,jade,verm][b])
            g.box((x,-a-.25*b-.19,z+.12+b*.145),(.141,.62,.136),[cel,gilt,jade][b])
            for side in [-1,1]:g.box((x+side*(.087+.124*b),-a-.26*b,z+.12+b*.14),(.109,.206,.088),leaf)
    repeat(g,('副阶' if porch else str(j+1)+'层')+' | 筒瓦、滴水、挑檐斗栱')
def arch(g,y,b,h,r,real,special=False):
    # Springing line h. Arched infill with recessed opening, dressed imposts and radial relief blocks.
    front=y-.035
    g.box((0,y,(b+h)/2),(2*r,.09,h-b),void if real else walnut)
    points=[(0,y-.047,h)]+[(r*cos(i*pi/32),y-.047,h+r*sin(i*pi/32)) for i in range(33)]
    g.poly(points,[(0,i+1,i+2) for i in range(32)],void if real else walnut)
    for u in range(-6,7):
        x=u*r/7;ht=h+sqrt(max(0,(r*.992)**2-x*x))
        g.box((x,y-.048,(ht+b)*.5),(r*.112,.02,ht-b),flame if real else walnut)
        g.box((x-.061*r,y-.068,(ht+b)*.5),(.023,.028,ht-b),walnut)
    for j in range(4):
        g.box((0,y-.08,b+(h-b)*(.1+.29*j)),(r*2,.052,.06),verm)
    for j in [-1,1]:
        for d,width,zmat in [(.04,.093,gilt),(.27,.37,jade),(.5,.083,leaf),(.58,.052,verm)]:
            g.box((j*(r+d),front-.045,(b+h)*.5),(width,.135,h-b),zmat)
        for z in [b+.084,b+.27,h-.15,h-.03]:
            g.box((j*(r+.29),front-.096,z),(.68,.23,.1),gilt if z<h-.035 else cel)
        for zz in range(6):
            z=b+.49+zz*(h-b-.83)/5
            if special and j==1:continue
            g.ball((j*(r+.27),front-.128,z),(.117,.05,.122),gilt,8,4)
            g.ball((j*(r+.27),front-.16,z),(.067,.032,.07),jade,7,4)
        if special:
            for sg in (-1,1):
                u=j*(r+.274+.211*sg)
                g.tube([(u+.017*cos(i*pi/12),front-.121,b+.19+i*(h-b-.23)/192) for i in range(193)],.022,cel,6)
                for i in range(70):
                    g.ball((u,front-.15,b+.21+(h-b-.26)*(i+.5)/70),(.017,.018,.021),gilt,8,4)
            for i in range(8):
                zz=3.2+(i-3)*.266
                if j==1 and i==3:continue
                xc=j*1.231
                for d in [-1,1]:
                    for off in (0,pi):
                        pts=[]
                        for k in range(21):
                            f=k/20;q=f*5.7+off
                            pts.append((xc+d*.1+.065*(1-f*.64)*cos(q),front-.171,zz+.088*(1-f*.6)*sin(q)))
                        g.tube(pts,[.017+.006*sin(k*pi/20) for k in range(21)],cel if off==0 else gilt,7)
                for k in range(8):
                    phi=tau*k/8;g.ball((xc+.061*cos(phi),front-.199,zz+.062*sin(phi)),(.045,.026,.021),leaf,9,5,(0,-phi,0))
                g.ball((xc,front-.211,zz),(.036,.033,.036),jade,10,6)
    n=20 if special else 13
    for i in range(n):
        al=i*pi/n;be=(i+.985)*pi/n;a=(al+be)*.5
        P=[(j*cos(t),yy,h+j*sin(t)) for yy in [front,front-.149] for t,j in [(al,r),(al,r+.54),(be,r+.54),(be,r)]]
        g.poly(P,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],jade if i%2 else cel)
        u=(r+.277)*cos(a);z=h+(r+.277)*sin(a)
        g.ball((u,front-.16,z),(.113,.067,.129),gilt,10,6)
        if not special:
            for k in range(5):
                b=k*tau/5;g.ball((u+.082*cos(b),front-.192,z+.082*sin(b)),(.056,.041,.035),leaf,6,3,(0,-b,0))
            g.ball((u,front-.226,z),(.053,.021,.054),jade,7,4)
        if special:
            for p in range(7):
                q=p*tau/7;g.ball((u+.109*cos(q),front-.193,z+.109*sin(q)),(.084,.035,.049),leaf,8,4,(0,-q,0))
            g.ball((u,front-.237,z),(.069,.042,.069),jade,8,4)
    for rad,rr,mm in [(r,.05,gilt),(r+.085,.029,leaf),(r+.49,.03,leaf),(r+.554,.062,gilt)]:
        g.tube([(rad*cos(i*pi/36),front-.175,h+rad*sin(i*pi/36)) for i in range(37)],rr,mm,7)
def gallery(j,r,z,high):
    # octagonal core and hand-laid porcelain running bond
    g=Geo();ring(g,z,r-.014,high-z,mortar)
    for dz,rad,h,m in [(0,.98,.148,pine),(.145,1.01,.09,leaf),(.23,.93,.079,jade),(.3,.83,.106,stone)]:
        if j:ring(g,z+dz,r+rad,h,m)
    g.build('%02d | 砖砌塔芯与平座'%(j+1))
    g=Geo();w=r*T;hh=.149;ww=.265
    nrow=ceil((high-z)/hh)
    for row in range(nrow):
        start=-w
        for l in range(ceil(2*w/ww)+1):
            end=min(w,start+(.5*ww if l==0 and row%2==0 else ww))
            if end-start<.008:break
            x=(end+start)*.5;y=-r+random.uniform(-.002,.002);ht=z+(row+.5)*hh
            g.poly([(start+.002,y,ht-hh*.485),(end-.002,y,ht-hh*.485),(end-.002,y,ht+hh*.485),(start+.002,y,ht+hh*.485)],[(0,1,2,3)],random.choice(tiles))
            start=end
    for a in [-1,1]:
        x=a*(w-.085)
        g.rod((x,-r,z),(x,-r,high),.114,verm,10)
        for h in [z+.44,high-.33,high-.15]:
            g.rod((x,-r,h),(x,-r,h+.09),.141,gilt,12)
    if j:
        R=r+.83;w1=R*T
        for dz,dep,hh,mt in [(.49,.145,.135,verm),(.97,.137,.092,verm),(1.19,.14,.085,verm),(1.245,.119,.026,gilt)]:
            g.box((0,-R,z+dz),(2*w1,dep,hh),mt)
        for i in range(9):
            x=(i/4-1)*w1
            g.box((x,-R,z+.845),(.123,.127,.951),verm)
            g.rod((x,-R,z+1.27),(x,-R,z+1.362),.094,jade,8,.04)
            g.ball((x,-R,z+1.382),(.053,.053,.079),gilt,7,4)
            if i<8:
                xx=x+w1/8;g.box((xx,-R,z+.732),(w1/4-.1,.07,.34),walnut)
                g.box((xx,-R-.04,z+.736),(.19,.043,.19),verm,(0,pi/4,0))
                g.box((xx,-R-.07,z+.736),(.093,.045,.093),gilt,(0,pi/4,0))
        for a in [-1,1]:
            x=a*(w*.676)
            g.box((x,-r-.063,z+2.26),(.34,.126,.76),walnut)
            for h in [-.39,.39]:g.box((x,-r-.116,z+2.26+h),(.54,.24,.088),gilt)
            for u in [-1,0,1]:g.box((x+.11*u,-r-.133,z+2.26),(.022,.026,.742),verm)
            lamp(g,x,-r-.64,high-.93)
    repeat(g,str(j+1)+'层 | 贴面、柱枋、琉璃栏与灯窗')
    for real in [False,True]:
        a=Geo();b=z+(.39 if j else .02)
        rr=.95 if not j else max(.53,.87-j*.042)
        h=4.225 if not j else min(high-rr-.45,b+1.96+(8-j)*.087)
        arch(a,-r-.005,b,h,rr,real,not j)
        repeat(a,str(j+1)+'层 | '+('透券' if real else '实券'),angles=range((j+int(not real))%2,8,2))
def crown():
    g=Geo()
    lathe(g,0,0,[(1.83,62.9),(1.94,63.27),(1.72,63.57),(1.42,63.68),(1.15,64.07),(1.11,64.53),(1.46,64.85),(1.56,65.05),(.53,65.74),(.29,75.1)],brass,48)
    for a in range(28):
        p=radial(a*tau/28,1.55,63.65);g.ball(p,(.36,.168,.46),gilt,12,7,(0,.47,a*tau/28))
    for a in range(9):
        z=65.43+1.063*a;r=1.64-.099*a
        lathe(g,0,0,[(.37,z-.29),(r-.22,z-.16),(r,z-.065),(r,z+.082),(r*.7,z+.19),(.306,z+.345)],bronze,40)
        torus(g,0,0,z,r,.073,brass)
    g.rod((0,0,74.16),(0,0,76.63),.235,brass,24,.113)
    for z,r in [(75.07,.71),(75.53,.38),(75.94,.31),(76.98,1.02)]:g.ball((0,0,z),r,brass,32,18)
    for i in range(8):
        a=(i+.5)*pi/4
        def path(t):return radial(a,.64+6.58*t**1.14,75.07-13.49*t-1.07*sin(t*pi))
        g.tube([path(u/32) for u in range(33)],.033,iron,6)
        for u in range(9):
            p=path(.11+u*.106);bell(p,.78);g.ball(p,.075,brass,8,5)
    g.build('塔刹 | 莲台、九相轮、八索、宝珠')
def terrace():
    g=Geo()
    for z,r,h in [(0,12.83,.17),(.17,12.67,.19),(.36,12.468,.853),(1.21,12.63,.131),(1.341,12.81,.159)]:
        ring(g,z,r,h,stone if z<1.21 else cream)
    for k in range(8):
        a=k*pi/4
        for j in range(10):
            g.box(radial(a,12.82+.15*j,.75-.075*j),(.41+.30*j,3.58,1.5-.15*j),stone,a)
        for s in [-1,1]:
            x=s*2.03
            g.box(radial(a,14.06,.94,x),(3.38,.37,.75),stone,(0,.471,a))
            for u in [2.4,3.27,4.14,5.01]:
                p=radial(a,12.49,2.03,s*u)
                g.box(p,(.193,.192,1.26),cream,a);g.ball((p[0],p[1],2.696),.136,cream,10,5)
            g.box(radial(a,12.49,2.27,s*3.71),(.18,2.76,.143),cream,a)
            g.box(radial(a,12.49,1.843,s*3.71),(.122,2.69,.585),stone,a)
    g.build('月台 | 八面踏道')
    g=Geo()
    for x in [-2.385,2.385,11.18*T]:
        for z,h,r,m in [(1.5,.205,.315,stone),(1.705,.142,.286,cream),(1.847,3.375,.186,verm),(5.216,.24,.25,gilt)]:
            g.rod((x,-11.18,z),(x,-11.18,z+h),r,m,16)
    repeat(g,'副阶 | 金柱')
    roof(0,7.355,7.93,True)
def installation(place):
    tile=interior.tile();place(tile);interior.install_hands(tile,38.9)
    bamboo=mat('竹 | 营建','a57748',2);twine=mat('麻 | 绞索','b3895d',4)
    g=Geo()
    for x in [-8.55,-10.4,-12.86]:
        for y in [-3.78,2.96]:
            g.rod((x,y,1),(x,y,7.46),.074,bamboo,14,.057)
            for j in range(16):
                z=1+j*.409;g.rod((x,y,z),(x,y,z+.034),.079,bamboo,12)
            for z in [2.08,4.68,5.48]:
                g.rod((x-.51,y-.104,z),(x+.52,y-.104,z),.062,bamboo,10)
                for j in range(6):torus(g,x,y,z+j*.021,.139,.014,twine,12)
        for z in [1.79,4.67,6.8]:g.rod((x,-3.95,z),(x,2.7,z),.076,bamboo,10)
    for y in [-3.74,2.95]:g.rod((-8,y,1.55),(-12.2,y,5.44),.066,bamboo,10)
    # clear the lens below the beam and strike staging once out of view
    g.box((-12.86,0,5.56),(.272,5.64,.336),walnut)
    o=g.build('营造 | 竹架、木梁、麻绳')
    import artisans
    artisans.site(o)
    for f,z in [(1172,0),(1201,-35)]:
        o.location.z=z;o.keyframe_insert(data_path='location',frame=f)
def modern():
    glass=mat('保护塔 | 夹层超白玻璃','3f5d66',7,.097,.29)
    steel=mat('保护塔 | 银色结构钢','abc0be',3,.25,.47)
    gray=mat('保护塔 | 蚀刻不锈钢','697e87',3,.28,.55)
    glow=mat('保护塔 | 温白内照','ffbf6f',12,.31,.21,1.34)
    strip=mat('保护塔 | 洗墙','e3e3d2',12,.24,.14,1.83)
    core=mat('保护塔 | 筒芯','716052',3,.33,.41)
    g=Geo()
    ring(g,0,15.22,.72,stone)
    for i in range(4):
        a=pi/4+i*pi/2
        for s in [-1,1]:
            g.rod(radial(a,13,.5,s*3.9),radial(a,5.15,16,s*1.75),.842,steel,20,.613)
            g.rod(radial(a,13,.5,s*3.9),radial(a,5.15,16,-s*1.75),.22,gray,16)
    for l in range(27):
        z=.72+l*.38;r=14.82-7.17*(l/27)**1.81
        ring(g,z,r,.131,steel);ring(g,z+.131,r-.133,.249,glass)
    ring(g,8.38,3.95,68.92,core,2.14)
    for j in range(9):
        z=10.7+j*7.416;r=8.42-j*.5
        ring(g,z,r+.24,.49,steel)
        ring(g,z+.39,r+.27,.088,strip)
        ring(g,z+.51,r-.07,6.92,glass,r-.55)
        for k in range(8):
            a=(k+.5)*pi/4;P=radial(a,r/C,z);Q=radial(a,(r-.5)/C,z+7.416)
            g.rod(P,Q,.162,steel,10);g.rod(radial(a,(r+.14)/C,z+.41),Q,.045,strip,6)
            g.rod(P,radial(a+pi/4,(r-.5)/C,z+7.416),.099,gray,6)
            g.rod(Q,radial(a+pi/4,r/C,z),.099,steel,6)
            for l in [1,2,3]:
                g.rod(radial(a+pi/8,r,z,r*T*(l-2)*.5),radial(a+pi/8,r-.5,z+7.416,(r-.5)*T*(l-2)*.5),.04,steel,6)
            g.rod(radial(a,r/C,z+2.72),radial(a,(r+2.27)/C,z),.09,steel,7)
            for u in [-.7,0,.7]:
                g.box(radial(a,3.99-j*.194,z+3.59,u),(.16,.49,5.67),glow,a)
            for u in range(12):
                p=u/6-1
                g.rod(radial(a+pi/8,r+2.33,z,(r+2.33)*T*p),radial(a+pi/8,r,z+1.26,r*T*p),.036,steel,6)
            for m in [.33,.66]:
                rr=r-.5*m;g.rod(radial(a,rr/C,z+7.42*m),radial(a+pi/4,rr/C,z+7.42*m),.057,steel,6)
        ring(g,z,r+2.32,1.24,glass,r)
        ring(g,z-.09,r+2.345,.09,steel)
    ring(g,77.43,5.97,.33,steel);ring(g,77.76,5.91,4.62,glass,.85)
    for k in range(16):
        a=k*pi/8;g.rod(radial(a,6.07,77.7),radial(a,.64,82.54),.082,steel)
    g.rod((0,0,81.8),(0,0,93.157),.58,glow,16,.032)
    for l in range(10):torus(g,0,0,82.41+.68*l,1.23-.098*l,.103,brass)
    g.build('遗址保护塔 | 跨越地宫、钢构与玻璃翼')
def daylight(today):
    d=bpy.data.lights.new('日月','SUN');sun=link(bpy.data.objects.new('西照 | 至入夜',d))
    sun.rotation_euler=(.4,-1.027,.2);d.angle=radians(2.8)
    sc=bpy.context.scene
    for t,pow,col,w in [(35,3.18,(1,.81,.62),(.38,.51,.61)),(66,3.18,(1,.81,.62),(.38,.51,.61)),(78,1.7,(1,.44,.213),(.213,.28,.43)),(87,.46,(.39,.54,1),(.036,.067,.14))]:
        d.energy=pow;d.color=col;sc.world.color=w
        for x in ['energy','color']:d.keyframe_insert(data_path=x,frame=t*24+1)
        sc.world.keyframe_insert(data_path='color',frame=t*24+1)
    if not today:
        for mt in [silk,wick,flame]:
            e=mt.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
            for t,v in [(71,0),(78,mt['radiance'])]:
                e.default_value=v;e.keyframe_insert(data_path='default_value',frame=t*24+1)
def build(today,place):
    global nb
    random.seed(1431);palette();daylight(today)
    if today:return modern()
    nb=0;terrace()
    for j in range(9):
        r=7.38-j*.392;z=LEVELS[j];top=LEVELS[j+1]
        gallery(j,r,z,top-(2.9 if j==8 else 1.72))
        roof(j,r,top if j!=8 else 64.16)
    crown();assert nb==152
    if place:installation(place);jamb();swifts()
def petal(g,x,y,z,angle,d,w,m):
    U=Vector((cos(angle),0,sin(angle)));V=Vector((-sin(angle),0,cos(angle)))
    p=Vector((x,y,z));vs=[];fs=[]
    for i in range(7):
        f=i/6.;r=w*(sin(pi*f)**.66+.03)
        for j in range(5):
            q=(j-2)*.5
            vs.append(p+f*d*U+q*r*V-Vector((0,d*(.073*f+.114*(1-q*q)*sin(pi*f)),0)))
            if j*i:
                h=i*5+j;fs.append((h-6,h-5,h,h-1))
    g.poly(vs,fs,m,True)
def jamb():
    g=Geo();x=1.24;y=-7.56
    # line of separately laid lotus / vine bricks, interrupted by the elephant
    for j in range(9):
        z=3.2+(j-5)*.249
        if j==5:continue
        g.box((x,y+.023,z),(.334,.047,.245),jade)
        for s in [-1,1]:
            for b in range(2):
                u0=x+s*(.166-.011*b)
                g.rod((u0,y-.004,z-.119),(u0,y-.004,z+.119),.005,gilt,8)
            g.tube([(x+.163*s,y-.008,z+.121*s),(x-.163*s,y-.008,z+.121*s)],.0055,gilt)
            g.tube([(x+s*(.098+.047*cos(i*.282)),y-.019,z+s*(.041+.055*sin(i*.282))) for i in range(18)],.0095,cel)
            petal(g,x+s*.084,y-.023,z-s*.024,.39+(pi if s<0 else 0),.078,.025,leaf)
            petal(g,x+s*.074,y-.023,z-s*.026,-.96+(pi if s<0 else 0),.092,.026,cel)
        for k in range(8):petal(g,x,y-.023,z,k*pi/4,.098,.034,leaf if j%2 else cream)
        g.ball((x,y-.039,z),(.036,.012,.036),gilt,18,9)
        g.ball((x,y-.05,z),(.023,.009,.023),jade,14,7)
        for k in range(7):g.ball((x+.027*cos(k*tau/7),y-.05,z+.027*sin(k*tau/7)),.0045,leaf,8,4)
    for u in [1.065,1.416]:
        for k in range(75):g.ball((u,-7.557,1.81+.029*k),.011,leaf,7,4)
    for u in [-.82,-.73]:
        for zz in range(15):
            t=1.845+zz*.158;g.ball((u,-7.478,t),.025,bronze,9,5)
    for z in [3.071,3.326]:
        g.box((x,y+.005,z),(.351,.046,.012),brass)
    o=g.build('西券 | 莲花、缠枝与象砖榫位');o.rotation_euler.z=-pi/2
def swifts():
    feather=mat('归燕 | 羽','20252b',0,.89)
    g=Geo();g.ball((0,0,0),(.15,.037,.037),feather,8,4)
    body=g.build('归燕 | 飞行')
    wings=[]
    for s in (-1,1):
        g=Geo();g.poly([(.105,0,0),(.104,.17*s,.026),(-.068,.385*s,0),(-.042,.167*s,-.014),(-.064,0,0),(-.25,.071*s,.019),(-.11,-.02*s,0)],[(0,1,3,4),(1,2,3),(4,5,6)],feather)
        wings.append(g.build('归燕 | 翼',body))
    for j in range(8):
        b=body if j==0 else link(bpy.data.objects.new('归燕 | 飞行',body.data))
        ws=wings if not j else [link(bpy.data.objects.new('归燕 | 翼',w.data),b) for w in wings]
        a0=random.uniform(-.31,.31);r=random.uniform(18,29)
        for i in range(76):
            t=47+i*.5;a=a0+(t-53)*.315+.014*j
            b.location=radial(a,r,52+j*.68+3*sin(t*.63+a0)+.34*(t-54))
            b.rotation_euler=(.37+.25*sin(.313*t+j),-.073*cos(.51*t),a+pi/2)
            b.keyframe_insert(data_path='location',frame=round(t*24)+1);b.keyframe_insert(data_path='rotation_euler',frame=round(t*24)+1)
        for a,w in enumerate(ws):
            for i in range(455):
                t=47+i/12;w.rotation_euler.x=(2*a-1)*(.18+.69*sin(25*t+j)*max(0,sin(t*1.97+j)))
                w.keyframe_insert(data_path='rotation_euler',frame=round(t*24)+1)
        for f,v in [(1090,0),(1118,1),(1980,1),(2000,0)]:
            b.scale=(v,)*3;b.keyframe_insert(data_path='scale',frame=f)
