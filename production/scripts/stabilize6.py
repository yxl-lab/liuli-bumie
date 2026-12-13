"""Liuli V6. Bake the V5 camera rails in Blender 5.3, without a dependency on render caches.
Times below are integer 24fps picture indices, Blender starts at 1. The 4s
architectural dissolve is a single rail. Never filter across an editorial cut.
"""
import numpy as np
CUTS=(0,15,35,62,68,74,80,104,115)
CHANNELS=(('location',3),('rotation_euler',3),('lens',1),('dof.focus_distance',1),('dof.aperture_fstop',1))
def _curves(c):
    for path,n in CHANNELS:
        ob=c if n==3 else c.data
        a=ob.animation_data
        curves=a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
        for i in range(n):
            yield next(f for f in curves if f.data_path==path and f.array_index==i)
def _source(sc):
    t=range(sc.frame_start,sc.frame_end+1)
    return np.array([[c.evaluate(i) for i in t] for c in _curves(sc.camera)]).T
def _filter(p,sig):
    # Odd extension preserves the framing of both end points without introducing
    # a false stop. Both ends are intentional edits, not zero-velocity poses.
    r=min(len(p)-1,int(np.ceil(sig*4)))
    w=np.exp(-.5*(np.arange(-r,r+1)/sig)**2)
    w=w/w.sum()
    a=np.pad(p,((r,r),(0,0)),mode='reflect',reflect_type='odd')
    return np.stack([np.convolve(col,w,'valid') for col in a.T],axis=1)
def _axes(p):
    x=p[:,3];z=p[:,5]
    co,si=np.cos(z),np.sin(z);c,s=np.cos(x),np.sin(x)
    return np.c_[co,si,x*0],np.c_[-si*c,co*c,s],np.c_[-si*s,co*s,-c]
def _gate(a,b,x):
    h=np.clip((x-a)/(b-a),0.,1.)
    return (h*h*h*(10-15*h+6*h*h))[:,None]
def _retime(c,k):
    # Measure travel on the focal plane at centre and four off-axis landmarks.
    r,u,f=_axes(c)
    travel=0
    for x,y in [(0,0),(.29,.16),(-.29,-.16),(.29,-.16),(-.29,.16)]:
        q=c[:,:3]+c[:,7,None]*(f+(x*r+y*u)*36/c[:,6,None])
        d=q[:-1]-c[1:,:3]
        uv=np.c_[(d*r[1:]).sum(1),(d*u[1:]).sum(1)]*c[1:,6,None]/(36*(d*f[1:]).sum(1)[:,None])
        travel+=np.linalg.norm(uv-[x,y],axis=1)
    rate=travel/np.mean(travel)
    arc=np.r_[0,np.cumsum((1-k)+k*rate)]
    return np.stack([np.interp(np.linspace(0,arc[-1],len(arc)),arc,col) for col in c.T],1)
def solve(a):
    assert a.shape==(2760,9)
    out=[]
    for start,end,width in zip(CUTS,CUTS[1:],(3.4,4.6,5.8,5.3,6.6,4.2,8.6,6.8)):
        src=a[start*24:end*24].copy()
        src[:,5]=np.unwrap(src[:,5])
        sec=np.arange(len(src))/24+start
        c=_filter(src,width)
        if start==15:
            w=_gate(30,34,sec)
            c=c*(1-w)+_filter(src,2.3)*w
        if start==35:
            w=_gate(35.12,37.3,sec)
            c=c*w+_filter(src,2.5)*(1-w)
            # Ease the join from scaffold to orbital crane around 42s.
            w=_gate(39,41.8,sec)*(1-_gate(42.4,47,sec))
            c=c*(1-w)+_filter(src,8.8)*w
        if start==104:
            w=_gate(104.55,106.8,sec)
            c=c*w+_filter(src,3.6)*(1-w)
        if start in (0,15,35,104):
            # Honour the calibrated target depth at close range. Reproject it on
            # the new optical axis, releasing the target as the crane recedes.
            w={0:np.ones((len(sec),1)),15:_gate(29,33,sec),35:1-_gate(35.75,37.1,sec),104:1-_gate(105,106.6,sec)}[start][:,0]
            P=src[:,:3]+src[:,7,None]*_axes(src)[2]
            depth=((P-c[:,:3])*_axes(c)[2]).sum(1)
            c[:,7]+=w*(depth-c[:,7])
        if start==62:
            # The eave is static here, so optical speed can be levelled without
            # slipping against the craftsman's hands, bell or lamp cues.
            c=_filter(_retime(c,.77),3.7)
        if start==104:
            c=_filter(_retime(c,.26),2.8)
        c[[0,-1]]=src[[0,-1]]
        out.append(c)
    a=np.vstack(out)
    assert np.isfinite(a).all() and (a[:,6:]>0).all()
    return a
def _tile(s,frames):
    # Read only the 12 exposed samples at the match cut. The tile is a root
    # transform. The cuffs/armature may be replaced without changing this rail.
    from mathutils import Euler
    obj=next(o for o in s.objects if o.name.startswith("白象驮莲 | 窑成"))
    assert obj.parent is None and obj.rotation_mode=='XYZ'
    d=obj.animation_data
    fc=d.action.layers[0].strips[0].channelbag(d.action_slot).fcurves
    curves=[next(k for k in fc if k.data_path==path and k.array_index==i)
            for path in ('location','rotation_euler') for i in range(3)]
    q=[]
    for t in frames:
        vals=[k.evaluate(int(t)) for k in curves]
        M=np.eye(4);M[:3,3]=vals[:3];M[:3,:3]=Euler(vals[3:],'XYZ').to_matrix()
        q.append(M)
    return np.stack(q)
def match(rail,tiles):
    # Track the centre of the ear in object space. Independent scalar curves
    # on the camera and the brick used to reverse the image on the last frames.
    # Ease into (and out of) the cut in the tile's frame, preserving the exact
    # two calibrated pictures. Release the lock before the actor changes grip.
    j=np.arange(12,dtype=float)
    for intro,T in enumerate(tiles):
        c=rail[840:852] if intro else rail[828:840][::-1]
        r,u,f=_axes(c)
        axis=c[0,:3]+f[0]*c[0,7]
        q=(T@np.linalg.solve(T[0],np.r_[axis,1]))[:,:3]
        d=((q-c[:,:3])*f).sum(1)
        if intro:
            pos=np.c_[.139*(1-np.exp(-(j/4.9)**2)),-.006*(j/9)**2]
            dz=.016*j*np.tanh(j/3.65)
            weight=1-_gate(4,11,j)
        else:
            pos=np.c_[.0295*(j/11)**1.3,.033*(j/11)**1.35]
            dz=.00865*j*np.tanh(j/4.4)
            weight=1-_gate(6,11,j)
        depth=c[0,7]+dz
        aligned=q-depth[:,None]*(f+(pos[:,:1]*r+pos[:,1:]*u)*(61/c[:,6,None]))
        c[1:,:3]+=weight[1:]*(aligned-c[:,:3])[1:]
        c[1:,7]+=weight[1:,0]*(depth-d)[1:]
    return rail
def _bake(sc,a):
    # Retain the existing actions, slots, camera data and editable F-curves.
    # Use explicit slopes so neighbouring cuts never enter a tangent estimate.
    t=np.arange(sc.frame_start,sc.frame_end+1)
    cuts=np.isin(t,np.array(CUTS[1:-1])*24)
    b=a[t-1]
    for fc,y in zip(_curves(sc.camera),b.T):
        kp=fc.keyframe_points
        kp.clear()
        kp.add(len(t))
        d=np.diff(y)
        slopes=(np.r_[d[0],d]+np.r_[d,d[-1]])*.5
        for j in np.where(cuts[:-1])[0]:
            slopes[j]=d[j-1];slopes[j+1]=d[j+1]
        for p,is_cut in zip(kp,cuts):
            p.interpolation='CONSTANT' if is_cut else 'BEZIER'
            p.handle_left_type=p.handle_right_type='FREE'
        for field,step in [('co',0),('handle_left',-1/3),('handle_right',1/3)]:
            kp.foreach_set(field,np.c_[t+step,y+slopes*step].astype('f').ravel())
        fc.update()
    sc.frame_set(sc.frame_current)
def run():
    import bpy
    scenes=[next(sc for sc in bpy.data.scenes if sc.name.startswith('%02d'%i)) for i in [1,2,3,5]]
    if all(s.camera.get('liuli_motion_v6') for s in scenes):return
    assert not any(s.camera.get('liuli_motion_v6') for s in scenes),'Partially applied V6 stabilization'
    rail=solve(np.concatenate([_source(s)[96 if i==3 else 0:] for i,s in enumerate(scenes)]))
    match(rail,[_tile(scenes[1],range(840,828,-1)),_tile(scenes[2],range(841,853))])
    for s in scenes:
        _bake(s,rail)
        assert np.array_equal(_source(s),rail[s.frame_start-1:s.frame_end].astype('f'))
        s.camera['liuli_motion_v6']=True
    assert np.array_equal(_source(scenes[2])[-96:],_source(scenes[3])[:96])
    print('V6 camera verification | 2760 distinct frames | 96 shared | 8 isolated spans',flush=True)
    return rail
