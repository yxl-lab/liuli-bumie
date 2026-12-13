"""The two shot-specific artisans, grip and release. See CREDITS.md.
Bodies, hands and period clothing are local production meshes. Head and neck
use a head-only subset of the MakeHuman hm08 core mesh and morphs (CC0).
Rest space faces -Y. Distances in metres unless a helper explicitly uses mm.
"""
from pathlib import Path
from math import *
from mathutils import Vector, Matrix, Euler, Quaternion
import bpy,bmesh,numpy as np
from kit import Geo,link,mat
from interior import _loft,_anim,_track,_ease
V=Vector
T=Matrix.Translation
I=Matrix.Identity
ROOT=Path(__file__).resolve().parent.parent
def p4(v): return V([float(x) for x in v])
def cubic(x):
    f=np.clip(x,0,1)
    return f*f*(3-2*f)
def axisrot(origin,angles):
    return T(origin) @ Euler(angles).to_matrix().to_4x4() @ T(-origin)
def assign(d,v):
    d.vertices.foreach_set("co",v.astype('f').ravel());d.update()
def xyz(d):
    v=np.empty(len(d.vertices)*3,'f');d.vertices.foreach_get("co",v)
    return v.reshape(-1,3).astype(float)
def prune(mesh,remove):
    bm=bmesh.new();bm.from_mesh(mesh)
    vertices=[v for v in bm.verts if remove(v)]
    bmesh.ops.delete(bm,geom=vertices,context='VERTS')
    bm.to_mesh(mesh);bm.free();mesh.update()
def carve_clearance(sc):
    # The cast table insert cuts through the right cuff at pickup.
    # Move the complete wooden wedge as well as the positive cast.
    for ob in sc.objects:
        if ob.name.startswith('随案 · 斜置象纹印模'):
            ob.location.x+=.254;ob.location.y-=.366
        if ob.name.startswith('待施釉 · 素烧象砖'):
            ob.location.x-=.148;ob.location.y-=.062
        if ob.name.startswith('作案 · 榆木模'):
            v=xyz(ob.data);x,y,z=v.T
            shift=np.zeros_like(x,dtype=bool)
            for side in [-1.,1.]:
                shift|=(abs(abs(x-(.349+side*.176))-.0115)<.00001)&(y>.08)&(z>.829)
                shift|=(abs(abs(x-(.349+side*.131))-.024)<.00001)&(abs(y-.316)<.034)&(z>.857)
            assert shift.sum()==32,shift.sum()
            v[shift,0]+=.254;v[shift,1]-=.366
            assign(ob.data,v)
def trim_body(o,assistant=False):
    d=o.data
    # First skin region starts at the base of the neck. Keep shirt and belt.
    si=next(k for k,m in enumerate(d.materials) if m.name=='工匠·肤色')
    cut=next(p.vertices[0] for p in d.polygons if p.material_index==si)
    if assistant:
        # This background actor keeps his resting upper arms.
        mi=next(k for k,m in enumerate(d.materials) if m.name=='工匠·灰麻')
        lo=next(p.vertices[0] for p in d.polygons if p.material_index==mi and p.vertices[0]>cut)
        prune(d,lambda v:cut<=v.index<lo)
    else:prune(d,lambda v:v.index>=cut)
    v=xyz(d);x,y,z=v.T
    # Fitted drop shoulder and offset soft creases over the shoulder blades.
    k=cubic((z+.4)/.33)
    v[:,0]*=1.-.045*k
    v[:,1]+=k*(.005*np.sin(53*z+19*x)+.0024*np.sin(99*x-36*z))
    v[:,2]-=k*cubic((abs(x)-.067)/.16)*.014
    assign(d,v)
    return o

def tailor_body(o,site):
    """Replace the blockout with a joined cross-front coat and tucked sash."""
    cloth=mat('工匠·茶褐' if site else '工匠·玄青褐','806347' if site else '2e4049',4,.84)
    piping=mat('扎袖·熟茶' if site else '扎袖·靛青','504136' if site else '24343C',4,.85)
    cotton=mat('领托·素麻','A39178',4,.86)
    light=mat('衣·肩线褐' if site else '衣·肩线青','957962' if site else '485B60',4,.86)
    belt=mat('衣·麻带','39342D' if site else '242722',4,.85)
    fold=mat('衣·里襟色','6D523D' if site else '263139',4,.86)
    pants=mat('衣·夹裤','3E3833' if site else '31353B',4,.87)
    shoe=mat('衣·履','252422',4,.81)
    g=Geo()
    # Body profile in local space expressed by height, sectional radii,
    # section centre and fold amplitudes. Right-over-left pattern cut.
    p=[(-.86,.232,.192,.007,.88),(-.82,.237,.191,.014,.78),
       (-.76,.227,.187,.016,.95),(-.66,.215,.174,.013,.76),
       (-.541,.192,.146,.007,.75),(-.492,.177,.14,.005,.71),
       (-.464,.155,.135,.005,.36),(-.398,.162,.139,.004,.2),
       (-.37,.186,.152,-.002,.95),(-.346,.196,.158,-.004,1.),
       (-.318,.187,.154,-.01,.94),(-.228,.188,.159,-.016,.56),
       (-.142,.203,.169,-.019,.37),(-.076,.221,.158,-.02,.37),
       (-.056,.224,.152,-.02,.49),(-.023,.216,.133,-.022,.5),
       (.002,.173,.106,-.019,.32),(.02,.127,.089,-.019,.25),(.028,.087,.077,-.019,.18),(.031,.052,.063,-.019,.15)]
    def at(a,z,offset=0.):
        r,t,b,k=_track(z,p)
        u=z+.043*sin(a*2+z*3.4)+.008*cos(a*3.1-z*2.2)
        bias=a+.18*sin(z*8+a*2)+.12*cos(5*z+.7)
        crease=.044*cos(bias*12.)+.018*sin(bias*22.+5*z)
        dart=(.053*sin(u*111+1.6*sin(5*a+4*z))+.015*sin(u*153))*exp(-((z+.36)/.128)**2)
        fr=exp(-((z+.126)/.137)**2)*(.36+.64*max(0,sin(a)))
        shoulder=.024*sin(52*z+4*sin(a*3+.66))*fr
        R=1.+k*(crease+dart)+shoulder
        hem=.021*sin(a+2.17)*_ease((-z-.62)/.2)
        return np.array([(r*R+offset)*cos(a),b+(t*R+offset)*sin(a),z+hem])
    def band(seq,fn,m,n=96):
        for i,z in enumerate(seq):
            count=len(g.v);g.v.extend([fn(tau*j/n,z) for j in range(n)])
            if i:
                for j in range(n):
                    a=count+j;b=count+(j+1)%n
                    g.f.append((a-n,b-n,b,a));g.sm.append(True);g.ind.append(g.mats.setdefault(m,len(g.mats)))
    band(np.linspace(-.86,.031,132),at,cloth)
    # Inner collar and folded edge. The two lappets are strips on the
    # measured chest surface, so they stay attached as the torso tilts.
    band(np.linspace(0,1,12),lambda a,v:((.102-.018*v)*cos(a),-.024+(.095-.012*v)*sin(a),.003+.054*v+.009*sin(a)),piping)
    band(np.linspace(0,1,6),lambda a,v:((.085-.005*v)*cos(a),-.024+(.084-.007*v)*sin(a),.054+.009*v+.009*sin(a)),cotton)
    for side in (-1,1):
        def collar(f,w):
            z=.038-.413*f-.021*w
            a=-pi/2-side*(.946-1.916*f+.189*w+.044*sin(pi*f))
            return at(a,z,.004+.003*(side+1)+.006*cos(w*1.36))
        n=12
        for j,f in enumerate(np.linspace(0,.46 if side==1 else 1.,66)):
            ix=len(g.v)
            g.v.extend([collar(f,w) for w in np.linspace(-1,1,n+1)])
            if j:
                for k in range(n):
                    a=ix+k;b=a+1
                    face=(a-n-1,b-n-1,b,a)
                    g.f.append(face if side==1 else face[::-1]);g.sm.append(True)
                    m=cotton if k<2 else piping if k<4 else fold
                    g.ind.append(g.mats.setdefault(m,len(g.mats)))
        g.tube([collar(f,-.59) for f in np.linspace(0,.46 if side==1 else 1.,66)],.0017,light,6)
    for s in (-1,1):
        # Raised shoulder seam from the neckline down the upper back.
        g.tube([at(pi/2+s*(.52-.04*sin(z*11)),z,.0024) for z in np.linspace(-.351,.022,55)],.00155,light,5)
        g.tube([at(pi/2+s*(.518-.04*sin(z*11)),z,.0005) for z in np.linspace(-.351,.022,55)],.0026,fold,6)
    g.tube([at(pi/2,z,.0018) for z in np.linspace(-.349,.028,67)],.00237,fold,6)
    for h in (-.845,-.829):g.tube([at(a,h,.0014) for a in np.linspace(0,tau,110)],.00275,piping,7)
    # Belt around the pleated coat, tied slightly off centre.
    def tie(a,k):
        return ((.184+.003*cos(k*29))*cos(a),.002+(.155+.002*sin(k*15))*sin(a),-.471+.083*k+.006*sin(2*a)-.018*sin(3*a+.5)*k)
    band(np.linspace(0,1,26),tie,belt)
    for u in (.04,.12,.56,.91):
        g.tube([tie(a,u) for a in np.linspace(0,tau,134)],.003,piping,7)
    g.ball((.156,-.087,-.443),(.048,.034,.029),belt,28,14,(.3,.1,-.23))
    for s in (-1,1):
        _loft(g,[(160,-82,-434,26,16),(159,-116,-493,21,6),(154,-141,-544,28,8),(151+s*25,-146,-614,25,6),(162+s*29,-149,-681+34*s,24,5.1)],belt,1,32,.52,axis=(1,0,0))
        _loft(g,[(s*103,12,-1301,61,63),(s*102,8,-1241,62,62),(s*105,14,-1074,90,82),(s*99,-26,-957,86,85),(s*86,12,-749,91,96)],pants,1,36,.6,axis=(1,0,0))
        g.ball((s*.107,-.026,-1.266),(.067,.136,.051),shoe,27,12,(.01,.02,.08*s))
    temp=g.build('工匠 | 斜裁布褂')
    o.data=temp.data
    bpy.data.objects.remove(temp,do_unlink=True)

def portrait(o,kiln=False,assistant=False):
    """Head fit, ear relief, irises, wrapped cloth and flyaway hair."""
    age=.57 if kiln else .14 if assistant else .36
    g=Geo()
    skin=mat('工匠·肤色','9D6648',5,.62)
    inner=mat('颧骨·赭','995E42',5,.64)
    lip=mat('唇·赭红','8A4A38',5,.68)
    shade=mat('颌·须影','735140',5,.79)
    black=mat('发际·暖黑','1D1615',4,.82)
    hair=mat('束发·棕黑','291F1B',4,.63)
    gray=mat('发梢·栗褐','40342B',4,.79)
    sclera=mat('眼白·背光','C6A788',5,.35)
    iris=mat('眼·褐','321F18',3,.32)
    pupil=mat('瞳·墨','120D0A',3,.22)
    ash=mat('裹巾·洗蓝','2B3032' if not assistant else '3D332D',4,.84)
    shadow=mat('裹巾·背折','222628',4,.9)
    selvedge=mat('裹巾·经线','494544',4,.86)
    src=np.load(ROOT/'assets/figure/hm08-craftsmen.npz')
    vs=src['young']*(1-age)+src['elder']*age
    eye=src['cy']*(1-age)+src['ce']*age
    dz=163-eye[2]
    vs[:,2]+=dz;eye[2]+=dz
    # Fit a layered collar below the head, widening the base of the neck.
    vs[:,0]*=1.0+.06*cubic((76-vs[:,2])/60)
    vs[:,1]-=15+11*cubic((vs[:,2]-30)/105)
    eye[1]-=26
    vs[:,2]-=np.maximum(0,(46-vs[:,2]))*.23
    quads=src['quads']
    g.poly(vs*.001,quads,skin,True)
    centers=vs[quads].mean(axis=1)
    for j,(x,y,z) in enumerate(centers):
        X=abs(x);m=None
        if X<24 and 85<z<102 and y< -154:m=lip
        elif X>66 and z<178:m=inner
        elif 95<z<151 and X<43 and y< -150 and (X<17 and z<137):m=inner
        elif z<86 and z>54 and y< -110 and kiln:m=shade
        if m:g.ind[j]=g.mats.setdefault(m,len(g.mats))
    # Fit the skull with a real hairline under the head-wrap.
    x,y,z=vs.T
    fringe=190-2*np.sin(x*.08)-100*cubic((y+110)/140)-65*np.exp(-((y+105)/10)**2)*(abs(x)>58)
    active=np.where(np.all((z>fringe)[quads],axis=1))[0]
    q=vs.copy();q[:,0]*=1.044;q[:,1]=(q[:,1]+46)*1.04-46;q[:,2]=.99*z+5
    ids,ff=np.unique(quads[active],return_inverse=True)
    g.poly(q[ids]*.001,ff.reshape(-1,4),hair,True)
    def ball(pt,r,m,n=20,h=10,rot=0):
        g.ball([float(x)*.001 for x in pt],tuple(x*.001 for x in r),m,n,h,rot)
    def tube(seq,rr,m,n=7):
        g.tube([tuple(x*.001 for x in row) for row in seq],[r*.001 for r in rr] if isinstance(rr,list) else rr*.001,m,n)
    rng=np.random.default_rng(714+int(age*100))
    for s in (-1,1):
        ex,ey,ez=eye
        ball((ex*s,ey,ez),(14.5,15.45,14.1),sclera,34,20)
        ball((ex*s*.97,ey-14.52,ez-1.1),(5.85,1.39,5.85),iris,24,16)
        ball((ex*s*.97,ey-15.72,ez-1.1),(3.01,.63,3.15),pupil,22,12)
        # Brows hug the scanned contour instead of floating in front.
        arr=[]
        for n0 in range(15):
            w=n0/14;u=(10+46*w)*s;v=179+6*sin(pi*w)-4*w
            idx=(abs(x-u)<6)&(abs(z-v)<7)
            h=y[idx].min() if idx.any() else -149.
            arr.append((u,h+.4,v))
        tube(arr,[1.2+2.06*sin(pi*(j+1)/16) for j in range(15)],black)
        for j in range(35):
            n0=rng.integers(0,14);a,b=np.array(arr[n0]),np.array(arr[n0+1])
            c=a+(b-a)*rng.random()
            tube([c+[0,-.8,-1],c+[s*1,-1.5,1],c+[s*3,-1,3]],[.27,.44,.12],hair)
        for j in range(47):
            x0=66+rng.uniform(-2,2);y0=rng.uniform(-103,-78)
            tube([(x0*s,y0,190),((x0+4)*s,y0-2,170),((x0+3)*s,y0-4,150),((x0-1)*s,y0+3,rng.uniform(108,149))],[.65,.83,.69,.24],gray if j%10==1 else black,5)
        # Short untied nape strands follow a small arc around the back of each ear.
        for j in range(87):
            x0=rng.uniform(.1,.97);y0=sqrt(1-x0*x0)
            tube([(s*72*x0,56*y0-20,190),(s*72*x0,67*y0-23,162),(s*68*x0,68*y0-27,124),(s*54*x0,60*y0-30,92),(s*48*x0,57*y0-35,rng.uniform(73,95))],[.3,.69,.6,.52,.14],gray if j%9==4 else hair,5)
    # A wrapped scarf formed by a sequence of biased elliptical rings.
    def wrap(a,u):
        b=sin(a)
        gath=(.75+.25*cos(a-1.3))*min(1,max(0,(1.+b)*.9))
        r=1.002+.025*cos(u*22+2*a)+.019*sin(u*30-3*a)+gath*(.02*sin(a*11+u*3)+.017*cos(a*21-u*6))
        h=184.-16*b+84*u+6*cos(a+1.4)*sin(6*u-.52)+.8*cos(a*13+3*u)
        rx=85-15*u**3;ry=114-30*u**3
        return np.array([r*rx*cos(a),-62+u*4+r*ry*b,h])
    strip=[];links=[];n=116;k=45
    for j in range(k+1):
        for l in range(n):
            strip.append(wrap(tau*l/n,j/k)*.001)
            if j:
                a=(j-1)*n+l;b=(j-1)*n+(l+1)%n
                links.append((a,b,b+n,a+n))
    g.poly(strip,links,ash,True)
    for j,u in enumerate([0.,.029,.065,.36,.60,.87,.88]):
        tube([wrap(tau*l/n,u) for l in range(n+1)],2.15 if j in (0,2) else .74,selvedge if j==1 else shadow if j>3 else ash,9)
    _loft(g,[(0,-55,221,78,99),(0,-54,248,76,99),(0,-50,261,72,83),(0,-44,275,61,65),(3,-36,281,43,41),(1,-23,286,25,27)],ash,1,52,.46,axis=(1,0,0),step=4)
    ball((0,-18,291),(47,45,42),black,36,17)
    for j in range(-18,19):
        h=sqrt(max(.01,1-(j/19)**2))
        tube([(j*2.54,-18+46*h*sin(u*.145),291+42*h*cos(u*.145)) for u in range(-16,19)],1.55,gray if j%6==0 else hair)
    for h in (277,281,285):
        tube([(43*cos(u*.128),-18+44*sin(u*.128),h+3*sin(u*.128+2.4)) for u in range(51)],3,shadow)
    ball((-7,55,190),(36,29,24),shadow,22,12)
    for s in (-1,1):
        _loft(g,[(-6,47,197,20,10),(s*12,57,186,26,12),(s*28,55,157,26,7),
                  (s*43,47,123,22,6),(s*54,35,85,22,6),(s*59,43,45,19,5),(s*55,64,23,16,3.6)],ash,1,32,.51,axis=(1,0,0),step=4)
    # Pivot the head about the base of the skull.
    pivot=V((0,-.032,.082))
    g.v=[tuple(V(v)-pivot) for v in g.v]
    head=g.build('工匠 | 巾帻与头颈 · hm08',o)
    head['source']='MakeHuman hm08 · cropped head and neck · CC0 1.0'
    head['elder_mix']=age
    if kiln:
        seq=[(15.,.15,.08),(22.5,.15,.09),(25.9,.37,.016),(28.21,.46,.01),(29.6,.43,-.025),(31.56,.23,-.018),(34.96,.18,.14)]
    elif assistant:
        seq=[(35.,.01,.07),(37.,-.034,-.27),(38.1,-.114,-.31),(39.67,-.18,-.03),(42.,-.07,.025),(47.,-.11,-.12)]
    else:
        seq=[(35.,-.10,.065),(36.65,-.255,.054),(37.6,-.32,-.088),(38.51,-.295,-.11),(39.11,-.36,.015),(39.76,-.223,.085),(40.24,-.094,.022),(41.32,-.243,-.074),(43.,-.195,.024),(47.,-.245,-.08)]
    for f in range(round(24*seq[0][0]),round(24*seq[-1][0])+1,3):
        t=f/24;nod,turn=_track(t,seq)
        _anim(head,t,pivot,(nod,.024+.016*sin(2.58*t),turn))
    return head

def retarget(rt,site,ts):
    """Preserve the brick as a zero-slip socket while contact is active."""
    rt.animation_data_clear()
    if site:
        # Separate the thumbs from the relief before pulling the palms back.
        # Settle one forearm against the apron, the other beside the thigh.
        path=[(34,0,0,0,0,0,0),
              (37.91,0,0,0,0,0,0),(38.02,.005,-.005,.002,-.011,0,.01),
              (38.22,.038,-.035,.014,-.025,-.04,-.02),
              (38.45,.067,-.129,-.009,-.12,-.114,-.13),
              (38.78,.065,-.246,-.117,-.35,-.17,-.215),
              (39.16,.025,-.312,-.341,-.69,-.26,-.247),
              (39.53,-.019,-.340,-.592,-.94,-.25,-.143),
              (40.02,-.027,-.369,-.698,-1.08,-.18,-.09),
              (40.52,-.041,-.411,-.669,-.86,-.23,-.17),
              (41.10,-.028,-.464,-.712,-1.05,-.21,-.11),
              (42.06,.004,-.519,-.83,-1.29,-.16,-.09),
              (43.91,.027,-.571,-.963,-1.43,-.14,-.08),
              (47.,.026,-.565,-.951,-1.399,-.15,-.05)]
        pivot=V((ts*.235,-.088,-.017))
        for f in range(840,1129,2):
            t=f/24.;u=t+(.028 if ts>0 else -.176)
            x,y,z,rx,ry,rz=_track(u,path)
            # Slightly asymmetric rhythm as the hands drop.
            settle=_ease((u-38.65)/.87)
            rz+=settle*.09
            if ts<0:
                z+=.139*settle
                x-=.066*settle
                rx+=.39*settle
            a=Euler((rx,ts*ry,ts*rz))
            v=V((ts*x,y,z))+pivot-a.to_matrix()@pivot
            _anim(rt,t,v,a)
    else:
        path=[(15,.149,.321,.095,.025,.059),
              (22,.142,.31,.09,.1,.07),(24.18,.13,.296,.125,.11,.08),
              (25.44,.126,.273,.124,.03,.059),(26.42,.112,.212,.155,-.094,.109),
              (27.08,.096,.136,.146,-.113,.142),
              (27.57,.049,.058,.084,-.139,.11),(27.97,.024,.012,.02,-.06,.041),
              (28.27,.008,.004,.006,-.01,.008),(28.52,0,0,0,0,0),(35.1,0,0,0,0,0)]
        for f in range(15*24,35*24+1,3):
            t=f/24.;u=t+(.083 if ts>0 else -.092)
            x,y,z,rx,rz=_track(u,path)
            _anim(rt,t,(ts*x,y,z),(rx,0,-ts*rz))

def elbow_targets(o,h,t,site,side):
    """Analytic two segment reach. The pole follows the side of the chest."""
    sh=V((.179*side,-.005,-.053))
    v=h-sh
    # Advance clavicle on reach and roll shoulder toward the raised hand.
    reach=_ease((v.length-.477)/.201)
    sh+=v.normalized()*(reach*.073)
    sh.z+=_ease((v.z-.15)/.29)*.036
    sh.x+=.008*side*reach
    axis=h-sh;D=axis.length;axis.normalize()
    # Lower the elbow when the wrist rises. Spread slightly as it lowers.
    spread=.63 if site else .75
    pu=V((side*spread,.27,-.86))
    if not site:pu=V((side*.77,.77,-.63))
    pole=pu-axis*pu.dot(axis);pole.normalize()
    L=.323;R=.273
    scale=max(1.,D/(L+R-.003))
    l=L*scale;r=R*scale
    c=(D*D+l*l-r*r)/max(2*D,.00001)
    el=sh+axis*c+pole*sqrt(max(l*l-c*c,.000001))
    return sh,el,scale

def weight(d,name,w):
    vg=d.vertex_groups.new(name=name)
    # Quantising only weights, not poses, permits bulk RNA assignment.
    q=np.clip(np.rint(w*127),0,127).astype('i')
    for k in np.unique(q):
        if k:vg.add(np.where(q==k)[0].tolist(),float(k/127.),'REPLACE')
    return vg
def skinned(o,rig):
    m=o.modifiers.new('工匠 | 蒙皮','ARMATURE');m.object=rig
    m.use_vertex_groups=True;m.use_deform_preserve_volume=False
    o['deform4']=1
def sleeve(body,rig,side,site,arm):
    key=arm['key']
    cloth=mat('工匠·茶褐' if site else '工匠·玄青褐','806347' if site else '2e4049',4,.84)
    glint=mat('衣·肩线褐' if site else '衣·肩线青','957962' if site else '485B60',4,.86)
    cuff=mat('扎袖·熟茶' if site else '扎袖·靛青','504136' if site else '24343C',4,.85)
    rim=mat('扎袖·经线','8A7C62',4,.95)
    cotton=mat('内衬·本麻','A79375',4,.9)
    dark=mat('袖·暗缝','4D3C31' if site else '253037',4,.92)
    x0,_,z0=arm['s'];g=Geo();samp=72
    # Floor to cuff distance along upper arm and forearm in the bind pose.
    curve=[(-.096,.003),(-.087,.037),(-.066,.072),(-.038,.088),(0.,.097),
            (.043,.093),(.109,.090),(.17,.084),(.211,.085),(.27,.088),
            (.306,.087),(.336,.093),(.367,.089),(.405,.079),(.446,.078),
            (.472,.072),(.495,.076),(.505,.069),(.519,.057),
            (.53,.052),(.542,.056),(.547,.051),(.579,.045),
            (.582,.041),(.588,.042),(.595,.037),(.604,.038),(.607,.036)]
    def ring(s,a,jitter=0.):
        r=_track(s,curve)[0]
        k=_ease((s+.11)/.25)
        tight=1.-.74*_ease((s-.509)/.027)
        # Width variation and soft gathered folds follow the grain. Diagonal
        # wrinkles concentrate at the crook of the elbow and the tied cuff.
        wa=a+1.4*s+.11*sin(14*s+side*.3)
        freq=wa*8.0-9*s
        lengthwise=.063*sin(wa*8)+.023*sin(wa*13+1.5)+.017*cos(wa*18-6*s)
        u=s+.034*sin(a+1.8*s)+.009*sin(3*a+4*s)
        crease=.052*cos(u*119+1.39*sin(4*a-14*s))+.016*cos(u*214+sin(4*a-.1))
        b=.64*exp(-((s-.341)/.156)**2)+.95*exp(-((s-.472)/.067)**2)+.26
        R=r*(1.+tight*(.78*lengthwise+b*crease)*(.45+.55*k)) + jitter
        return (x0+R*cos(a)*(.92+.05*k),-s,z0+R*sin(a)*(1.03+.13*b)-.009*k*(1.-_ease((s-.454)/.125)))
    samples=np.unique(np.r_[np.linspace(-.096,.607,117),[s for s,r in curve],.536,.562,.566,.592])
    for j,s in enumerate(samples):
        v=[ring(s,tau*k/samp) for k in range(samp)]
        p=len(g.v);g.v.extend(v)
        m=cloth if s<.523 else glint if s<.536 else cuff if s<.584 else cotton
        if j:
            for k in range(samp):
                a=p+k;b=p+(k+1)%samp
                g.f.append((a-samp,b-samp,b,a));g.sm.append(True)
                g.ind.append(g.mats.setdefault(m,len(g.mats)))
    for s,r,m in [(.579,.0022,dark),(.576,.00135,rim),(.551,.0033,cuff),(.586,.0015,rim),(.537,.0014,rim)]:
        g.tube([ring(s,j*tau/samp,.001) for j in range(samp+1)],r,m,7)
    # Working seam, short running stitches, double folded hem.
    for da,rad,m in ((.016,.00148,dark),(-.032,.0019,glint)):
        g.tube([ring(s,side*.26+da-.26*s,.0008) for s in samples if -.04<s<.515],rad,m,6)
    for q in range(49):
        s=.006+q*.0104
        g.tube([ring(s+a,side*.26-.026-.26*(s+a),.002) for a in [0,.002,.0048]],.00053,rim,4)
    for k in range(32):
        a=tau*k/32
        g.tube([ring(.587,a+da,.0019) for da in [0,.051,.105]],.00053,cotton,5)
    # Turn the cuff back to its inner surface. A short wrist core seals
    # the sleeve behind the carpal joint instead of leaving a black hole.
    rn=48
    for i0,(dist,rz) in enumerate([(.599,.0354),(.587,.034),(.566,.032),(.552,.031),(.548,.03),(.54,.002)]):
        prev=len(g.v);g.v.extend([(x0+rz*cos(tau*j/rn),-dist,z0+rz*sin(tau*j/rn)) for j in range(rn)])
        if i0:
            for j in range(rn):
                a=prev+j;b=prev+(j+1)%rn
                g.f.append((a-rn,b-rn,b,a));g.sm.append(True)
                g.ind.append(g.mats.setdefault(cotton,len(g.mats)))
    skin=mat('工匠·肤色','9D6648',5,.62)
    g.ball((x0,-.575,z0),(.028,.065,.028),skin,36,24)
    g.ball((x0,-.596,z0),(.030,.041,.028),skin,36,24)
    v=g.build('工匠 | 连袖 · '+key,body)
    x,y,z=xyz(v.data).T;s=-y
    elbow=cubic((s-.205)/.23)
    upper=(1-elbow)
    weight(v,'upper.'+key,upper)
    weight(v,'fore.'+key,elbow)
    skinned(v,rig)
    return v

def handweights(o,rt,arm,rig,body,site,details):
    ts=arm['ts'];key=arm['key'];d=o.data
    if details:
        # Keep nail beds and joint wrinkles, remove V3's rigid sleeve.
        prune(d,lambda v:abs(v.co[1])>.078)
    else:
        # End the modeled wrist inside the linen cuff.
        prune(d,lambda v:abs(v.co[1])>.122)
    pos=xyz(d)
    v=pos*1000;x=v[:,0]*ts;y=v[:,1]*(1 if site else -1);z=v[:,2].copy()
    # Shape the four fingers individually. Round the nail-fold, narrow
    # little finger, keep the thumb silhouette and its hand-sculpted crease.
    rank=abs(z[None,:]-np.array([25,3,-18,-37])[:,None]).argmin(axis=0)
    grips=cubic((y-18)/31)
    slope=(x-169)*grips
    v[:,2]+=grips*np.choose(rank,[2.6,1.,-1.5,-3.])+.035*slope
    v[:,0]+=ts*grips*np.choose(rank,[-1.2,-.2,.8,1.8])
    if details:
        # Thin keratin and make the nail plate follow the knuckle.
        nails=(y>64)&(x<165)
        z0=np.choose(rank,[24,2,-19,-38])
        v[nails,2]=z0[nails]+(v[nails,2]-z0[nails])*.82
        v[nails,1]-=(.66 if site else -.66)
    v[:,1]+=grips*np.choose(rank,[-1.8,1.6,-.38,-2.45])*(1 if site else -1)
    pos=v*.001
    keep=arm['B']
    # The same object matrix is used by native Cycles and the stream exporter.
    out=pos @ np.array(keep.to_3x3()).T + np.array(keep.translation)
    assign(d,out)
    o.parent=body;o.matrix_parent_inverse=I(4);o.matrix_basis=I(4)
    name='甲床与纹理' if details else '屈指与虎口'
    o.name='工匠 | '+name+' · '+key
    # Blend radii at proximal joints with smooth partition of unity.
    thumb=cubic((181-x)/33)*cubic((-y-6)/23)
    thumb=np.maximum(thumb,cubic((-y-20)/32)*cubic((208-x)/32)*cubic((z+3)/14))
    flex=cubic((y-15)/32)
    base_weight=1.-thumb-flex
    weight(o,'hand.'+key,base_weight)
    for n in range(5):
        if n==0:
            b=thumb;tip=cubic((161-x)/21)
        else:
            b=flex*(rank==n-1);tip=cubic((180-x)/22)
        weight(o,'f%d.1.'%n+key,b*(1-tip))
        weight(o,'f%d.2.'%n+key,b*tip)
    skinned(o,rig)

def getbone(arm,name,a,b,parent=None):
    q=arm.edit_bones.new(name);q.head=a;q.tail=b
    if parent is not None:q.parent=arm.edit_bones[parent]
    return q

def bones(body,hands,site):
    nm='琉璃工匠 · 安装' if site else '琉璃工匠 · 取砖'
    arm=bpy.data.armatures.new(nm)
    rig=link(bpy.data.objects.new(nm,arm),body)
    rig.show_in_front=True;rig.data.display_type='OCTAHEDRAL'
    rig['about']='Baked analytic reach. Shoulder, elbow, wrist and two segments per digit. Edit in Pose Mode.'
    layer=bpy.context.view_layer;layer.update();layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    getbone(arm,'chest',(0,0,-.35),(0,0,-.06))
    l=[]
    for rt in hands:
        ts=1 if rt.name.startswith('右') else -1
        side=-ts if site else ts
        key='L' if side==1 else 'R'
        sh=V((side*.179,0,-.053));el=sh+V((0,-.323,0));wr=el+V((0,-.273,0))
        getbone(arm,'clavicle.'+key,(0,0,-.056),sh,'chest')
        getbone(arm,'upper.'+key,sh,el,'clavicle.'+key)
        getbone(arm,'fore.'+key,el,wr,'upper.'+key)
        anchor=V((ts*(.233 if site else .228),-.087 if site else .087,-.017))
        B=T(wr) @ Matrix.Rotation(pi if site else 0.,4,'Z') @ T(-anchor)
        palm=B@V((ts*.186,.021 if site else -.021,-.003))
        getbone(arm,'hand.'+key,wr,palm,'fore.'+key)
        tips=[]
        for n in range(5):
            def pf(x,y,z):
                return B@V((ts*x*.001,y*.001*(1 if site else -1),z*.001))
            if n==0:
                a,b,c=pf(196,-34,4),pf(152,-57,15),pf(120,-57,23)
            else:
                z=[28,6,-15,-34][n-1]
                a,b,c=pf(186,24,z),pf(175,52,z-2),pf([135,125,131,145][n-1],59,z-4)
            getbone(arm,'f%d.1.'%n+key,a,b,'hand.'+key)
            getbone(arm,'f%d.2.'%n+key,b,c,'f%d.1.'%n+key)
            tips.append((a,b,c))
        l.append(dict(rt=rt,ts=ts,key=key,side=side,s=sh,e=el,w=wr,B=B,anchor=anchor,tips=tips))
    bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    return rig,l

def reach_pose(obj,arm,site,t):
    """Solve FK transforms in torso space, allowing small scapular glide."""
    M=obj.matrix_world.inverted() @ arm['rt'].matrix_world
    wr=M@arm['anchor']
    side=arm['side'];key=arm['key'];ts=arm['ts']
    sh,el,sc=elbow_targets(obj,wr,t,site,side)
    R=(el-sh).normalized();U=(wr-el).normalized()
    q=V((0,-1,0)).rotation_difference(R)
    q2=R.rotation_difference(U) @ q
    # Nearly inextensible, with length correction only for an overextended pose.
    def stretch(start,end,rot):
        return T(start) @ rot.to_matrix().to_4x4() @ Matrix.Diagonal(V((1.,sc,1.,1.))) @ T(-end)
    clav=V((0,0,-.056))
    v=(sh-clav).normalized()
    a=(arm['s']-clav).rotation_difference(v)
    cl=T(clav) @ a.to_matrix().to_4x4() @ T(-clav)
    hand=M@arm['B'].inverted()
    out={'clavicle.'+key:cl,'upper.'+key:stretch(sh,arm['s'],q),'fore.'+key:stretch(el,arm['e'],q2),'hand.'+key:hand}
    for n,(a,b,c) in enumerate(arm['tips']):
        if site:
            u=t+(.028 if ts>0 else -.176)-.032*n
            openness=_ease((u-37.91)/.48)*(1.-.59*_ease((u-38.78)/.61))
            spread=_ease((u-38.1)/.43)*(1.-.8*_ease((u-39.17)/.82))
            pressure=_ease((u-36.54)/.78)*(1.-_ease((u-37.78)/.23))
        else:
            u=t+(.083 if ts>0 else -.092)-.031*n
            openness=.38+.62*_ease((u-25.87)/1.7)-_ease((u-27.85)/.55)
            spread=.5+.4*_ease((u-26.18)/.9)-.9*_ease((u-27.26)/1.08)
            pressure=_ease((u-28.37)/.53)*(1.-.48*_ease((u-31.48)/.63))
        # Base curl and separate distal curl. Oppose the thumb to the
        # index fingertip and fan the four remaining phalanges on release.
        sl=([0.,.137,.045,-.056,-.151][n])*spread
        if n==0:
            az=side*(.34*openness-.025*pressure)
            bz=side*(.14*openness-.012*pressure)
            x=.22*openness
        else:
            az=side*(.57*openness-.02*pressure)
            bz=side*(.76*openness-.012*pressure)
            x=0.
        pa=hand @ axisrot(a,(x-sl,sl*side,az))
        pb=pa @ axisrot(b,(0.,0.,bz))
        out['f%d.1.'%n+key]=pa
        out['f%d.2.'%n+key]=pb
    return out,sc,(el-sh).length,(wr-el).length

def animate_rig(sc,body,rig,arms,site):
    old=sc.frame_current
    prev={};report=[]
    for f in range(24*(35 if site else 22),24*(47 if site else 35)+1,2):
        t=f/24;sc.frame_set(min(f+1,sc.frame_end))
        goals={'chest':I(4)}
        for arm in arms:
            mats,scale,upper,fore=reach_pose(body,arm,site,t)
            goals.update(mats);report.append((t,scale,upper,fore))
        pose={n:goals[n]@rig.data.bones[n].matrix_local for n in goals}
        for name,p in pose.items():
            if name=='chest':continue
            pb=rig.pose.bones[name];b=pb.bone
            basis=b.convert_local_to_pose(p,b.matrix_local,parent_matrix=pose[b.parent.name],parent_matrix_local=b.parent.matrix_local,invert=True)
            loc,q,s=basis.decompose()
            if name in prev and q.dot(prev[name])<0:q.negate()
            prev[name]=q.copy()
            pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q
            if not name.startswith('f'):
                pb.location=loc;pb.scale=s
                for key in ['location','scale']:pb.keyframe_insert(data_path=key,frame=f+1,group=name)
            pb.keyframe_insert(data_path='rotation_quaternion',frame=f+1,group=name)
    sc.frame_set(old)
    print('FIGURE FK',rig.name,'sample count',len(report),'max scale',max(report,key=lambda r:r[1]),flush=True)

def enhance(sc,i):
    if i not in (2,3):return
    bpy.context.window.scene=sc
    site=i==3
    prefix='营建 | 工匠与幞巾' if site else '作坊 | 交领与围腰'
    figures=sorted([o for o in sc.objects if o.name.startswith(prefix)],key=lambda o:o.name)
    if not site:carve_clearance(sc)
    body=figures[0]
    if site:
        body.animation_data_clear()
        for f in range(35*24,47*24+1,3):
            t=f/24
            x,y,z,theta=_track(t,[(35,-8.544,-1.241,2.786,.011),(36.4,-8.389,-1.25,2.796,.04),(37.76,-8.175,-1.258,2.799,.061),(38.32,-8.127,-1.255,2.816,.073),(38.76,-8.188,-1.252,2.789,.024),(39.64,-8.321,-1.295,2.724,-.031),(40.45,-8.352,-1.304,2.717,.053),(41.3,-8.39,-1.325,2.712,.117),(47,-8.36,-1.287,2.719,.089)])
            _anim(body,t,(x,y,z),(-.017,.013,pi/2+theta))
    tailor_body(body,site)
    portrait(body,not site)
    if site:
        assistant=trim_body(figures[1],True)
        portrait(assistant,False,True)
    hands=[o for o in sc.objects if '虎口和腕袖' in o.name]
    assert len(hands)==2
    for key,color in [('工匠·指甲',(.393,.193,.113,1)),('工匠·半月',(.4,.218,.162,1)),('工匠·甲缘',(.48,.304,.194,1))]:
        m=bpy.data.materials.get(key)
        if m:
            m.diffuse_color=color;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=color
    for rt in hands:retarget(rt,site,1 if rt.name.startswith('右') else -1)
    rig,arms=bones(body,hands,site)
    for arm in arms:
        rt=arm['rt']
        for o in list(rt.children):
            handweights(o,rt,arm,rig,body,site,'指甲' in o.name)
        sleeve(body,rig,arm['side'],site,arm)
        rt.name='道具基准·随砖触点 '+arm['key']
    animate_rig(sc,body,rig,arms,site)
    nt=sum(len(o.data.vertices) for o in sc.objects if o.get('deform4',0))
    print('FIGURE4',sc.name,len(rig.data.bones),'bones',nt,'vertices',flush=True)
    assert 100000<nt<250000
