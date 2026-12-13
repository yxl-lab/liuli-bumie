"""Shot-specific acting. Keep V4 contact solves, add settling, drape and a second craftsman checking verticality."""
import bpy,numpy as np
from math import sin,cos,pi,tau,sqrt,exp
from mathutils import Vector as V,Euler,Matrix as M,Quaternion
from kit import Geo,mat,link
from interior import _anim,_track,_loft
from figure4 import xyz,assign,cubic,tailor_body,prune
Z=V((0,0,1))
def build(g,name,parent,source):
    o=g.build('营建 | '+name,parent)
    c=source.users_collection[0]
    if o.name not in c.objects:
        c.objects.link(o)
        for k in list(o.users_collection):
            if k!=c:k.objects.unlink(o)
    o['acting5']=True
    return o

def head_fit(o):
    # End the cropped neck inside the folded collar even when looking down.
    v=xyz(o.data)
    x,y,z=v[:4388].T
    bell=cubic((-z-.012)/.052)
    x*=1.-.20*bell
    y[:]=y*(1.-.32*bell)-.006*bell
    z-=.018*bell
    assign(o.data,v)

def soft_sleeves(sc,hero,rig,site):
    # Reduce periodic ridges; sculpt long tension lines above the elbow.
    hi={} 
    for sleeve in [o for o in hero.children if '连袖' in o.name]:
        side=1 if '· L' in sleeve.name else -1
        key='L' if side>0 else 'R'
        vs=xyz(sleeve.data)
        x,y,z=vs.T;s=-y
        cx=x-.179*side;cz=z+.053
        a=np.arctan2(cz,cx)
        d=cubic((s+.025)/.10)*cubic((.536-s)/.107)
        def bluff(v):
            return np.exp(-v*v)
        gathers=bluff((s-.327)/.085)
        # Smooth the fine repeating folds selectively, preserve cap, cuff and seams.
        linen=vs.copy()
        ring=72
        nr=0
        while (nr+1)*ring<len(s) and np.ptp(s[nr*ring:(nr+1)*ring])<1e-6:nr+=1
        assert nr>=110
        arr=linen[:nr*ring].reshape(nr,ring,3)
        for _ in range(8):
            arr[1:-1,:,[0,2]]=arr[1:-1,:,[0,2]]*.42+arr[:-2,:,[0,2]]*.29+arr[2:,:,[0,2]]*.29
        vs[:]+=((.8-.42*gathers)*d)[:,None]*(linen-vs)
        ca=.042*np.cos(a*5+3.7*s+side*.48)+.027*np.sin(a*7-4*s+side)
        ca+=gathers*(.051*np.sin(71*s-2*a)+.044*np.cos(39*s+1.6*a))
        shape=(-.068+.049*gathers+ca)*d
        x+=shape*cx;z+=shape*cz
        assign(sleeve.data,vs)
        sleeve.shape_key_add(name='Basis')
        # Two independent projected gravity vectors. Use the moving bone basis
        # from the previous frame to give the loose cloth a short settling lag.
        for seg,w in [('upper',1.-cubic((s-.237)/.179)),('fore',cubic((s-.237)/.179))]:
            for dim in [0,2]:
                o=sleeve.shape_key_add(name='垂褶 · '+seg+(' 横' if not dim else ' 纵'))
                o.slider_min=-1.;o.slider_max=1.
                high=vs.copy()
                high[:,dim]+=(.012+.017*gathers)*d*w
                o.data.foreach_set('co',high.astype('f').ravel());hi[key,seg,dim]=o
    return hi

def torso(sc,hero,site):
    rig=next(o for o in hero.children if o.type=='ARMATURE')
    head=next(o for o in hero.children if 'hm08' in o.name)
    head_fit(head)
    hi=soft_sleeves(sc,hero,rig,site)
    times=[(35,.085,-.046,0.),(36.4,.12,-.02,.045),(37.46,.208,.036,.067),(37.94,.269,.054,.038),(38.25,.249,.041,.02),(38.67,.143,-.024,-.033),(39.38,.053,-.088,-.151),(39.89,-.005,-.058,-.112),(40.72,.096,.026,.074),(41.4,.118,.014,.051),(43,.074,.017,.03),(47,.056,.015,.009)] if site else [(22,0.,0.,0.),(25.3,.02,-.012,.034),(27.3,.061,.035,.053),(28.75,.084,.048,.031),(29.31,.066,.022,.007),(30.6,.018,-.02,-.025),(31.47,-.019,-.05,-.038),(33.5,.01,-.024,.032),(35,0.,0.,.008)]
    # Sample prior keyframes first; pose the torso around the shoulder, then
    # compensate chest-space deformation with the exact inverse at every frame.
    first=841 if site else 529
    last=1129 if site else 840
    samples=[]
    gravity={}
    pb=rig.pose.bones['chest'];C=pb.bone.matrix_local
    pivot=V((0,-.006,-.054))
    for f in range(first,last+1):
        sc.frame_set(f);t=(f-1)/24
        base=hero.matrix_basis.copy()
        rx,ry,rz=_track(t,times)
        R=M.Translation(pivot)@Euler((rx,ry,rz)).to_matrix().to_4x4()@M.Translation(-pivot)
        B=C.inverted()@R.inverted()@C
        nod=head.rotation_euler.copy()
        nod.x-=.81*rx;nod.y-=.48*ry;nod.z-=.64*rz
        samples.append((f,base@R,B,nod))
        if f%2 or f==last:
            for (key,seg,dim),o in hi.items():
                h=rig.pose.bones[seg+'.'+key]
                w=(rig.matrix_world@h.matrix@h.bone.matrix_local.inverted()).to_3x3()
                target=(w.inverted()@-Z)[dim]
                g=gravity[o]=gravity.get(o,target)*.43+target*.57
                o.value=g;o.keyframe_insert(data_path='value',frame=f)
    pb.rotation_mode='QUATERNION'
    for f,A,B,nod in samples:
        hero.location=A.translation;hero.rotation_euler=A.to_euler()
        head.rotation_euler=nod
        pb.location=B.translation;pb.rotation_quaternion=B.to_quaternion()
        for obj,attrs in [(hero,['location','rotation_euler']),(head,['rotation_euler']),(pb,['location','rotation_quaternion'])]:
            for k in attrs:obj.keyframe_insert(data_path=k,frame=f)
    hero['acting5']='shoulder pivot + counter-rotation, sleeve lag from moving joint frame'
    if not site:return
    # Plant the shoes and calves on the platform after the last step.
    remove=set()
    for p in hero.data.polygons:
        if hero.data.materials[p.material_index].name in ('衣·夹裤','衣·履'):remove.update(p.vertices)
    prune(hero.data,lambda v:v.index in remove)
    legs(hero,False)
def legs(o,helper):
    g=Geo()
    cloth=mat('工匠·黛灰','373C3A',4,.86);sole=mat('步履·布底','211E19',4,.84)
    rim=mat('步履·包边','645343',4,.89)
    hip=1.078 if helper else -1.29
    start=-8.426 if helper else -8.41
    for side in [-1,1]:
        a=side*(-1 if helper else 1)
        h=hip+side*(.096 if helper else .105);u=start+a*(.073 if helper else .093)
        k=start+.080+a*.032
        _loft(g,[(u*1000,h*1000,1544,61,53),(u*1000,h*1000,1610,68,63),(u*1000,h*1000,1687,70,57),(u*1000,h*1000,1711,81,67),(u*1000,h*1000,1750,72,70),(k*1000,h*1000,1905,82,78),((k-.007)*1000,h*1000-side*10,1975,78,70),((start+.070)*1000,h*1000-side*32,2070,63,62),((start+.058)*1000,h*1000-side*38,2180,58,55)],cloth,1,40,.51,axis=(0,1,0))
        g.ball((u+.056,h,1.557),(.139,.062,.048),sole,28,14,(0,-.021,.13*side))
        g.ball((u+.057,h,1.514),(.148,.062,.014),rim,28,14,(0,0,.13*side))
        for k in range(5):
            q=1.60+.014*k
            g.tube([(u+.070*cos(v*.21),h+.066*sin(v*.21),q+.007*cos(v*.21+side*.9*k)) for v in range(31)],.0045,sole,6)
    feet=build(g,'扎腿、布鞋与台基',o.parent,o)
    if not helper:
        for f,x in [(841,-.32),(868,-.214),(880,-.110),(891,0.)]:
            feet.location.x=x;feet.keyframe_insert(data_path='location',frame=f)

def assistant(sc,body):
    parent=body.parent
    head=next(o for o in body.children if 'hm08' in o.name)
    head_fit(head)
    body.animation_data_clear();head.animation_data_clear()
    tailor_body(body,True)
    stone=mat('帮工 · 苍灰','57554a',4,.88);ink=mat('帮工 · 蓝灰','343B40',4,.89)
    piping=mat('帮工 · 缃色麻','9B8868',4,.86)
    light=mat('帮工 · 缝线','76694C',4,.84)
    for j,m in enumerate(body.data.materials):
        if m.name=='工匠·茶褐':body.data.materials[j]=stone
        if m.name=='扎袖·熟茶':body.data.materials[j]=ink
    remove=set()
    for p in body.data.polygons:
        if body.data.materials[p.material_index].name in ('衣·夹裤','衣·履'):remove.update(p.vertices)
    prune(body.data,lambda v:v.index in remove)
    v=xyz(body.data);x,y,z=v.T
    flare=cubic((-z-.509)/.35)
    x*=1.+.096*flare
    y[:]=y*(1.+.111*flare)-.021*flare
    assign(body.data,v)
    legs(body,True)
    skin=mat('帮工 · 肤色','9D6345',5,.59);nail=mat('帮工 · 甲','BC845D',5,.51)
    shin=mat('帮工 · 熟铜','ac7840',3,.39,.71)
    wood=mat('帮工 · 线轴','492715',2,.58)
    thread=mat('帮工 · 麻线','E9C38C',4,.86)
    def make(name,g):return build(g,'量垂 · '+name,parent,body)
    # Hold a short bob by its reel with the right hand. The other hand
    # is checking the guide lower down and behind the hanging line.
    fore=[];upper=[];hands=[]
    for side in (-1,1):
        label='右' if side<0 else '左'
        for j,table in enumerate([
            [(-59,12),(-42,65),(-4,90),(68,86),(161,78),(198,83),(221,81),(241,85),(275,80),(301,76),(331,64),(354,41),(369,10)],
            [(-56,13),(-42,57),(-18,73),(0,75),(24,74),(48,70),(73,75),(102,69),(125,70),(141,64),(166,60),(177,58),(187,49),(194,47),(202,45),(214,44),(226,41),(250,39),(258,37),(265,34),(268,29)]]):
            g=Geo()
            _loft(g,[(0,0,z,r,r*.959) for z,r in table],stone,1,48,.63,axis=(1,0,0),step=4)
            if j:
                for a,b,r,m in [(188,198,52,light),(198,210,50,ink),(210,247,47,ink),(247,262,42,piping),(262,274,39,piping)]:
                    _loft(g,[(0,0,a-2,r-6,r-6),(0,0,a,r,r),(0,0,(a+b)*.5,r+.5,r+.5),(0,0,b,r-.5,r-.5),(0,0,b+2,r-6,r-6)],m,1,32,.2,axis=(1,0,0),step=2)
                for z,r in [(209,50),(220,48),(239,47),(246,47),(262,41)]:
                    g.tube([(.001*r*cos(k*tau/34),.001*r*sin(k*tau/34),z*.001+.002*sin(k*.63)) for k in range(35)],.0011,light,6)
            o=make(label+('前臂' if j else '上臂'),g);o.rotation_mode='QUATERNION'
            (fore if j else upper).append(o)
        # Dorsal plane towards camera, thumb opposed, four individual knuckles.
        g=Geo()
        _loft(g,[(-38,0,-12,27,21),(-12,0,-4,24,22),(4,0,0,28,24),(24,1,3,32,23),(53,0,2,38,22),(70,0,2,37,17),(80,0,4,32,14),(84,0,4,23,10)],skin,1,36,0,axis=(0,0,1),step=5)
        for k in range(4):
            z=31-19.4*k
            root=68-2*k
            tip=[118,122,118,109][k]
            path=[(root,-4,z,11,11),(root+12,-5,z,10,11),(tip-14,-5,z+1,10,11),(tip-4,-2,z,9,10),(tip,7,z-1,8.8,9.3),(tip+1,22,z-4,8.4,8.4),(tip-6,33,z-9,7,8),(tip-16,35,z-11,7,8),(tip-22,33,z-12,3,4)]
            _loft(g,path,skin,1,16,0,axis=(0,0,1),step=4)
            g.ball((.001*(root+12),-.009,.001*z),(.012,.008,.009),skin,12,8)
            g.ball((.001*(tip-14),.041,.001*(z-11)),(.006,.002,.005),nail,14,8)
        _loft(g,[(21,5,19,16,13),(31,7,27,17,14),(55,17,36,12,14),(65,20,45,11,12),(78,21,49,11,10),(98,23,50,9,9),(104,20,48,6,6),(106,19,47,1,1)],skin,1,20,0,axis=(0,1,0))
        g.ball((.096,.021,.058),(.008,.005,.002),nail,14,8)
        if side>0:
            g.v=[(x,-y,z) for x,y,z in g.v];g.f=[f[::-1] for f in g.f]
        axisX=.092;axisY=-side*.016
        if side<0:
            g.rod((axisX,axisY,-.062),(axisX,axisY,.067),.015,wood,28)
            for z in [-.06,-.045,.061]:
                g.rod((axisX,axisY,z-.0025),(axisX,axisY,z+.0025),.021,shin,28)
            for n in range(7):
                z=-.057+n*.0018
                g.tube([(axisX+.016*cos(u*tau/24),axisY+.016*sin(u*tau/24),z) for u in range(25)],.00135,thread,6)
        else:
            # Carpenter's short wooden rule, gripped in the lower hand.
            g.box((axisX,axisY,-.027),(.025,.017,.284),wood)
            for n in range(16):
                g.box((axisX+.005,axisY-.009,-.156+.016*n),(.014,.001,.0016),piping)
        hands.append(make(label+('握线轴' if side<0 else '持短尺'),g))
    g=Geo()
    g.rod((0,0,0),(0,0,-.544),.00225,thread,8)
    for z,r,u,v,m in [(-.516,.006,-.540,.006,shin),(-.537,.010,-.552,.023,shin),(-.552,.024,-.564,.023,wood),(-.564,.024,-.615,.00045,shin)]:
        g.rod((0,0,z),(0,0,u),r,m,28,v)
    bob=make('线坠',g)
    points=[(35,-8.25,1.065,2.831,.070,-.194,3.010,-7.994),(36.76,-8.195,1.071,2.849,.168,-.126,3.104,-7.915),(37.44,-8.152,1.082,2.859,.218,-.112,3.144,-7.862),(37.92,-8.139,1.11,2.854,.252,-.043,3.149,-7.861),(38.65,-8.161,1.126,2.816,.244,.019,3.138,-7.864),(39.08,-8.183,1.125,2.784,.223,.009,3.127,-7.869),(39.84,-8.161,1.129,2.808,.244,-.062,3.147,-7.879),(40.58,-8.192,1.09,2.846,.179,-.161,3.034,-7.947),(41.54,-8.248,1.062,2.855,.110,-.314,2.845,-8.006),(43,-8.241,1.04,2.841,.140,-.234,2.822,-8.007),(47,-8.197,1.052,2.841,.151,-.272,2.862,-7.969)]
    looks=[(35,.008,.04),(36.82,-.256,-.109),(37.48,-.408,-.192),(37.971,-.384,-.214),(38.52,-.095,-.183),(39.02,.041,-.255),(39.44,-.031,-.43),(40.09,-.187,-.482),(40.82,-.062,-.222),(41.48,.064,-.167),(43,-.178,.12),(47,-.148,.045)]
    for f in range(840,1129,2):
        t=f/24
        x,y,z,lean,yaw,h,X=_track(t,points)
        _anim(body,t,(x,y,z),(lean,.037+.027*sin(2*t),pi/2+yaw))
        nod,turn=_track(t,looks)
        _anim(head,t,(0,-.032,.082),(nod,.047*sin(t*2.55),turn))
        for j,sign in enumerate([-1,1]):
            wr=V((X,.928+.031*cos(1.9*t),h)) if not j else V((X-.132,1.242+.044*sin(1.75*t),2.745+.035*sin(3*t)-.065*cos(1.12*t)))
            if j:
                # Keep the rule in front of the chest when the line comes down.
                # Pulling it back with the reel leaves no space for elbow flexion.
                u=max(0.,min(1.,(t-40.08)/1.22));u=u*u*(3.-2.*u)
                wr=wr.lerp(V((-7.942+.018*sin(t*2.2),1.296+.027*sin(1.3*t),2.52+.031*sin(2.5*t))),u)
            ang=Euler((.056*sign,-.45 if not j else .081,-.124 if not j else -.21))
            _anim(hands[j],t,wr,ang)
            if not j:
                off=ang.to_matrix()@V((.092,.016,-.06))
                v=sin((t-36.55)*4.05)*exp(-max(0,t-36.6)*.86)
                _anim(bob,t,wr+off,(.033*v,-.068*v+.04*sin(3.7*t)*exp(-((t-41.26)/1.2)**2),0.))
            shoulder=V((x,y,z))+body.rotation_euler.to_matrix()@V((sign*.179,-.021,-.057))
            axis=wr-shoulder;d=axis.length
            axis.normalize()
            pole=V((.14,.48*sign,-1.))
            pole=(pole-axis*pole.dot(axis)).normalized()
            along=(d*d+.315**2-.262**2)/(2*d)
            elbow=shoulder+axis*along+pole*sqrt(max(.00005,.315**2-along**2))
            for a,b,o in [(shoulder,elbow,upper[j]),(elbow,wr,fore[j])]:
                q=(b-a).to_track_quat('Z','Y')
                if q.dot(o.rotation_quaternion)<0:q.negate()
                o.location=a;o.rotation_quaternion=q
                o.keyframe_insert(data_path='location',frame=f+1)
                o.keyframe_insert(data_path='rotation_quaternion',frame=f+1)
    body['acting5']='paired IK, wooden measure, gravity bob'
def enhance(sc,i):
    if i not in (2,3):return
    old=sc.frame_current;bpy.context.window.scene=sc
    hero=next(o.parent for o in sc.objects if o.type=='ARMATURE' and o.name.startswith('琉璃工匠'))
    if hero.get('acting5'):return
    torso(sc,hero,i==3)
    if i==3:
        other=next(o for o in sc.objects if o.name.startswith('营建 | 工匠与幞巾') and o!=hero)
        assistant(sc,other)
    sc.frame_set(old)
