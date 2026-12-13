def fit_pads(sc,i):
    """Taper grasping pads to a compressed grip. Coordinates in mm.
    Run once after rigging. No changes to hierarchy, topology or keys.
    """
    import numpy as np
    if i not in (2,3):return
    site=i==3
    def ease(x):
        t=np.clip(x,0.,1.)
        return t*t*(3-2*t)
    for ob in sc.objects:
        if not any(x in ob.name for x in ['屈指与虎口','甲床与纹理']):continue
        if ob.get('pressed4'):continue
        ob['pressed4']=True
        d=ob.data;raw=np.empty(len(d.vertices)*3,'f');d.vertices.foreach_get('co',raw);v=raw.reshape((-1,3)).astype(float)*1000
        side=1 if ' · L' in ob.name else -1
        x=abs((v[:,0]-179*side)*(-1 if site else 1)+(233 if site else 228)*side*(-1 if site else 1))
        y=(v[:,1]+596)*(-1 if site else 1)+(87 if not site else -87)

        z=v[:,2]+36
        # Open the web at the brick edge. A rounded shoulder preserves the
        # knuckle volume instead of flattening the fingers into a plane.
        pad=ease((189-x)/24)
        padside=np.exp(-((x-161.)/19.)**2)
        bend=ease((61.-np.abs(y))/21.)
        v[:,0]+=side*padside*bend*(2.8 if site else 5.3)
        fore=ease((-y-17)/26)*pad
        rear=ease((y-3)/27)*pad
        width=57.36 if site else 58.37
        # Shift the nail bed gently and press the soft part of the fingertip.
        move=(width-y+np.sqrt((width-y)**2+2.3**2))*.40
        # The pronounced ivory tusk is on the positive side, just below
        # the ring finger. Its contact patch has its own smooth falloff.
        if site:
            amp=(2.53 if side==1 else 1.86)*ease((85+y)/32)
        else:
            local=np.exp(-((x-135.)/19.)**2-((z+26.)/14.)**2)
            amp=(3.39+7.72*local if side>0 else 4.32)*ease((97+y)/31)
        v[:,1]+=(move*rear-amp*fore)*(-1 if site else 1)
        # Hide the cut boundary of the palm inside the tied sleeve.
        end=ease((v[:,1]+629.)/59.)*ease((x-183.)/27.)
        v[:,0]+=(179.*side-v[:,0])*end*.88
        v[:,2]+=(-53.-v[:,2])*end*.72
        d.vertices.foreach_set('co',(v*.001).astype('f').ravel());d.update()
