"""V6, contact-space animation for shots 02/03. Seconds are zero based.
The short and long arcs use re-timed CMU 115_01 wrist-height ratios,
measured by the reference team. Rotations and all poses are authored
here on the existing hand and sleeve rig. No change to camera tracks.
"""
import bpy, math
import numpy as np
from mathutils import Matrix as M, Vector as V, Euler, Quaternion
T=M.Translation
def R(x,y,z):return Euler((x,y,z)).to_matrix().to_4x4()
def ease(t,a,b):
    x=max(0.,min(1.,(t-a)/(b-a)))
    return x*x*x*(10+x*(6*x-15))
def beat(t,a,b,c):return ease(t,a,b)*(1-ease(t,b,c))
def lift(t):
    # Monotone cubic interpolation through the observed lift.
    times=[0.,.3,.5,.7,.9,1.1,1.3,1.5]
    y=[0.,.086,.279,.538,.794,.942,.986,1.]
    slopes=[(b-a)/(d-c) for a,b,c,d in zip(y,y[1:],times,times[1:])]
    deriv=[0.]+[2*a*b/(a+b) for a,b in zip(slopes,slopes[1:])]+[0.]
    if t<=0:return 0.
    for k,b in enumerate(times[1:]):
        if t<b:
            h=b-times[k];x=(t-times[k])/h
            return y[k]+x*x*(3-2*x)*(y[k+1]-y[k])+h*x*(1-x)*((1-x)*deriv[k]-x*deriv[k+1])
    return 1.
def motion(t,site,B):
    if site:
        # Lift over lip, thumb pressure, settle. The brick stays seated
        # throughout both releases, including the later removal of staging.
        arc=beat(t,35.55,36.98,37.77)
        seat=ease(t,37.05,37.76)
        align=beat(t,36.,36.86,37.53)
        B1=T((-.026*align,.004*align,.025*arc)) @ B @ R(.024*arc,-.019*align,.013*arc)
        prop=B1.lerp(T((-7.57,-1.24,3.2))@R(0,0,-math.pi/2),seat)
        push=beat(t,36.95,37.69,38.61)
        lead=beat(t,35.6,36.58,37.48)
        relax=beat(t,38.21,38.98,40.45)
        torso=T((-.008*push+.006*relax,-.049*push-.006*lead+.015*relax,.009*lead+.011*push-.013*relax)) @ R(.03*push-.017*relax,-.026*push,.024*lead-.017*push)
        return prop,torso,push+.23*lead,relax
    f=lift((t-29.035)/1.115)
    g=ease(t,30.02,32.17)
    roll=beat(t,28.98,29.71,30.79)
    catch=beat(t,30.45,30.84,31.31)
    prop=T((.013*f+.048*g-.004*roll,-.033*f-.089*g+.008*roll,.9775+.159*f+.122*g+.005*catch)) @ R(-.056*f-.086*g,.019*f+.017*roll+.011*g,-.053*f-.063*g)
    prop=prop.lerp(B,ease(t,31.12,32.14))
    prep=beat(t,27.94,28.73,29.48)
    drive=beat(t,28.68,29.98,31.35)
    settle=beat(t,30.17,30.91,31.74)
    torso=T((-.012*prep+.011*drive,-.013*prep+.011*drive,-.018*prep+.023*drive-.006*settle))@R(.036*prep-.032*drive,.023*prep-.016*drive,-.026*prep+.034*drive)
    return prop,torso,prep+.6*drive,settle

def point(mat,target,axis,origin):
    q=axis.rotation_difference(target-origin)
    return T(origin) @ (q @ mat.to_quaternion()).to_matrix().to_4x4()
def solve(pb,k,hand,load,relax,site,press=0):
    side=1 if k=='L' else -1
    c,u,v,w=[pb[n+'.'+k] for n in ('clavicle','upper','fore','hand')]
    scap=V((.002*side*load,-.01*load,.006*load-.005*relax))
    shoulder=u.head+scap
    wrist=hand.translation
    axis=(wrist-shoulder).normalized()
    shoulder+=axis*max(0.,(wrist-shoulder).length-.588)
    dist=(wrist-shoulder).length
    pole=v.head-u.head
    pole=(pole-axis*pole.dot(axis)).normalized()
    pole=Quaternion(axis,side*(.125*load-.092*relax)) @ pole
    if press>0:
        target=-hand.col[1].xyz
        target=(target-axis*target.dot(axis)).normalized()
        ang=math.atan2(axis.dot(pole.cross(target)),pole.dot(target))
        pole=Quaternion(axis,press*.493*ang)@pole
    a,b=u.bone.length,v.bone.length
    along=(a*a-b*b+dist*dist)/(2*dist)
    elbow=shoulder+axis*along+pole*math.sqrt(max(0.,a*a-along*along))
    cl=point(c.matrix,shoulder,c.vector,c.head)
    # Slide the shoulder girdle over the rib cage while following
    # the humerus. Keep the acromion and upper arm coincident.
    cl.translation+=shoulder-(cl@V((0,c.bone.length,0)))
    up=point(u.matrix,elbow,u.vector,shoulder)
    fore=point(v.matrix,wrist,v.vector,elbow)
    out=[]
    for p,mat,parent in [(c,cl,c.parent.matrix),(u,up,cl),(v,fore,up),(w,hand,fore)]:
        b=p.bone
        bas=b.convert_local_to_pose(mat,b.matrix_local,parent_matrix=parent,parent_matrix_local=b.parent.matrix_local,invert=True)
        loc,q,scale=bas.decompose()
        if q.dot(p.rotation_quaternion)<0:q.negate()
        out.append((p,loc,q))
    return out

def handshape(body,k,site):
    ob=next(o for o in body.children if '屈指与虎口 · '+k in o.name)
    if not ob.data.shape_keys:ob.shape_key_add(name='Basis',from_mix=False)
    pad=ob.shape_key_add(name='指腹 · 承压',from_mix=False)
    a=np.empty(len(pad.data)*3,'f');pad.data.foreach_get('co',a)
    v=a.reshape(-1,3);side=1 if k=='L' else -1
    x=(v[:,0]*side-.179)*1000+(233 if site else 228)
    y=-(v[:,1]+.683)*1000
    z=(v[:,2]+.036)*1000
    # Flatten the sides of each knuckle and bulge the pad, fading
    # displacement to zero at the contact plane. Keep nail beds fixed.
    mask=np.clip((y-33)/23,0,1)*np.clip((y-54)/8,0,1)*np.clip((69-y)/6,0,1)*np.exp(-((x-158)/27)**2)
    ctr=np.array([26.,4.,-20.,-40.])
    d=z-ctr[abs(z[:,None]-ctr[None,:]).argmin(1)]
    v[:,2]+=.00064*np.tanh(d/4)*mask
    v[:,0]+=side*.0017*np.exp(-((x-205)/12)**2-((y+29)/23)**2-((z-4)/26)**2)
    pad.data.foreach_set('co',a)
    return pad

def enhance(sc,idx):
    if idx not in (2,3):return
    bpy.context.window.scene=sc
    site=idx==3
    rig=next(o for o in sc.objects if o.type=='ARMATURE' and o.name.startswith('琉璃工匠'))
    if rig.get('weight6'):return
    tile=next(o for o in sc.objects if o.name.startswith('白象驮莲 | 窑成'))
    body=rig.parent;pb=rig.pose.bones
    start,end=(840,1008) if site else (528,839)
    old=sc.frame_current
    frames=[];hist={};gravity={};folds={}
    bob=next(o for o in sc.objects if '量垂 · 线坠' in o.name) if site else None
    bob_motion=[]
    for ob in body.children:
        if '连袖' not in ob.name:continue
        side='L' if '· L' in ob.name else 'R'
        for key in ob.data.shape_keys.key_blocks[1:]:
            bone=('upper' if 'upper' in key.name else 'fore')+'.'+side
            folds[bone,0 if '横' in key.name else 2]=key
    assert len(folds)==8
    for f in range(start,end+1):
        sc.frame_set(f+1);t=f/24
        if bob:bob_motion.append((bob.location.copy(),bob.rotation_euler.copy()))
        W=rig.matrix_world.copy();B=tile.matrix_world.copy()
        prop,extra,load,relax=motion(t,site,B)
        poses=[];digits=[];fabric=[]
        for k in 'LR':
            grip=B.inverted() @ W @ pb['hand.'+k].matrix
            qs={p.name:p.rotation_quaternion.copy() for p in pb if p.name.startswith('f') and not p.name.startswith('fore') and p.name.endswith(k)}
            hist[f,k]=(grip,qs)
            if site and k=='L' and 37.65<t<40.55:
                # Let the support hand carry briefly after the guiding
                # hand comes away. Time warp both flexion and wrist.
                age=3.6*ease(t,37.65,38.12)*(1-ease(t,39.41,40.55))
                a=int(age);x=age-a
                p0,q0=hist[f-a,k];p1,q1=hist[f-a-1,k]
                grip=p0.lerp(p1,x)
                qs={n:q0[n].slerp(q1[n],x) for n in qs}
                digits=[(pb[n],qs[n]) for n in qs]
            press=0.
            if site and 36.47<t<39.71:
                # Rock the hand onto the thumb. First clear the ceramic
                # edge with the four fingers, then curl them on the open
                # side while the thumb supports the settling piece.
                sign=1 if k=='R' else -1
                tt=t-(.103 if k=='L' else 0.)
                release=t-(.339 if k=='L' else 0.)
                x=ease(tt,36.52,37.36)
                fade=1-ease(release,37.99,38.79)
                press=x*fade
                pivot=V((sign*.121,-.059,0))
                grip=T((0,(.01015-.00083*ease(release,37.746,37.89))*press+.00151*beat(tt,36.686,36.848,37.096),0))@T(pivot)@R(0,0,-sign*.901*press)@T(-pivot)@grip
                unhook=beat(tt,36.60,36.86,37.04)
                digits=[(p,q) for p,q in digits if not p.name.endswith(k)]
                for name,q in qs.items():
                    p=pb[name]
                    n=int(name[1]);joint=int(name[3])
                    if n==0:
                        if k=='L':digits.append((p,q))
                        continue
                    angle=(1.515 if joint==1 else .86)*ease(tt-.012*n,36.98,37.35)*fade-(.16 if joint==1 else .31)*unhook
                    # A final two degrees at the right ring finger keeps
                    # its nail away from the raised border of the arch.
                    if name=='f3.1.R':
                        angle+=.038*ease(t,37.31,37.66)*(1-ease(t,37.84,38.10))
                    b=p.bone.matrix_local.to_quaternion()
                    q=b.inverted()@Quaternion((0,0,1),sign*angle)@b@q
                    digits.append((p,q))
            hand=(W@extra).inverted()@prop@grip
            pose=solve(pb,k,hand,load,relax,site,press)
            poses+=pose
            # Follow actual bone world space, with underdamped cuff lag.
            A=pb['chest'].matrix.copy()
            for p,loc,q in pose[:3]:
                b=p.bone
                A=b.convert_local_to_pose(T(loc)@q.to_matrix().to_4x4(),b.matrix_local,parent_matrix=A,parent_matrix_local=b.parent.matrix_local)
                if p==pose[0][0]:continue
                d=(W@extra@A@b.matrix_local.inverted()).inverted().to_3x3() @ V((0,0,-1.))
                for dim in (0,2):
                    shape=folds[p.name,dim]
                    v,vel=gravity.get(shape,(d[dim],0.))
                    vel=.54*vel+.25*(d[dim]-v)
                    gravity[shape]=(v+vel,vel)
                    fabric.append((shape,v+vel))
        frames.append((f+1,prop,body.matrix_basis@extra,poses,digits,fabric))
    pads={k:handshape(body,k,site) for k in 'LR'}
    for f,prop,base,poses,digits,fabric in frames:
        t=(f-1)/24
        for obj,mat in ((tile,prop),(body,base)):
            obj.location=mat.translation
            obj.rotation_euler=mat.to_euler('XYZ',obj.rotation_euler)
            for path in ('location','rotation_euler'):obj.keyframe_insert(data_path=path,frame=f)
        for p,loc,q in poses:
            p.location=loc;p.rotation_quaternion=q;p.scale=(1,1,1)
            for path in ('location','rotation_quaternion','scale'):p.keyframe_insert(data_path=path,frame=f,group=p.name)
        for p,q in digits:
            p.rotation_quaternion=q;p.keyframe_insert(data_path='rotation_quaternion',frame=f,group=p.name)
        for shape,val in fabric:
            shape.value=val;shape.keyframe_insert(data_path='value',frame=f)
        for k,pad in pads.items():
            if site:pad.value=(.54+.46*ease(t,36.6,37.56))*(1-ease(t-(.35 if k=='L' else 0),37.77,38.24))
            else:pad.value=ease(t-(.15 if k=='R' else 0),28.33,28.79)*(1-.46*ease(t,30.1,31.84))
            pad.keyframe_insert(data_path='value',frame=f)
    if bob:
        # Respond to the assistant's actual spool motion with the small-angle
        # pendulum equation. Blend back to pre-existing keys before the cut.
        anchor=np.array([tuple(loc) for loc,rot in bob_motion])
        accel=np.gradient(np.gradient(anchor,axis=0),axis=0)*576
        state=np.zeros(2);speed=state.copy()
        for i,(loc,rot) in enumerate(bob_motion):
            t=(start+i)/24
            force=-np.mean(accel[max(0,i-2):i+3,:2],axis=0)
            for _ in range(4):
                speed+=((force-9.81*state)/.569-1.75*speed)/96
                state+=speed/96
            gain=ease(t,35,35.75)*(1-ease(t,40.85,42))
            rot.x+=gain*(state[1]-.58*rot.x)
            rot.y+=gain*(-state[0]-.58*rot.y)
            bob.rotation_euler=rot
            bob.keyframe_insert(data_path='rotation_euler',frame=start+i+1)
    rig['weight6']='CMU 115_01 wrist timing, asymmetric release, no arm stretch'
    sc.frame_set(old)
    print('V6 pose baked',rig.name,len(frames),flush=True)
