"""Camera negative, 24 fps. Time returned by oldtime controls lighting, flame and wind."""
from pathlib import Path
import numpy as np
import stabilize6 as S
CUTS=(0,15,35,42,48,54,80,86,92,98,106,112,117,123,139,150)
def fly(t):
    # Hermite interpolation of the crane speed; enter at real time.
    u=(t-63)/17
    return 51+17*u-12.35*u*u+6.35*u*u*u
def oldtime(t):
    if t<42:return t
    if t<54:return 42+.075*(t-42)
    if t<63:return t-12
    if t<80:return fly(t)
    if t<106:return t-18
    if t<123:return t-18
    return t-35
def cam(eye,target,lens,stop,focus=0):
    d=np.subtract(target,eye)
    return np.r_[eye,np.arctan2(np.linalg.norm(d[:2]),-d[2]),0,np.arctan2(-d[0],d[1]),lens,np.linalg.norm(d)+focus,stop]
def insert(t):
    def fade(x):
        return .5*x+.5*x*x*(3.-2.*x)
    if t<48:
        u=fade((t-42)/6)
        return cam((-7.934-.39*u,-1.61+.50*u,3.17+.11*u),(-7.639,-1.284+.057*u,3.222-.023*u),74.-13*u,10.7-.8*u)
    if t<54:
        u=fade((t-48)/6)
        return cam((-8.42-2.38*u,-.9-1.36*u,3.17+.09*u),(-7.59,-1.20+.723*u,3.258+.43*u),60-20*u,8.2)
    if t<112:
        u=fade((t-106)/6)
        return cam((-8.06-.57*u,-2.34-.69*u,44.80-.95*u),(-7.567,-3.042,44.46+.06*u),62.-7*u,7.8)
    if t<117:
        u=fade((t-112)/5)
        return cam((-8.445+.31*u,-1.89+1.06*u,44.64-.26*u),(-7.637,-1.52+1.1*u,44.34),72.-9*u,10.6)
    u=fade((t-117)/6)
    return cam((-7.14-3.12*u*u,-2.018+2.9*u,43.014-.51*u),(-6.181,-1.54+.31*u,43.056+.156*u),64.-20*u,7.3)
def compose():
    files=np.load(Path(__file__).resolve().parents[1]/'assets/cameras6.npz')
    a=np.concatenate((files['1'],files['2'],files['3'],files['5'][96:]))
    assert a.shape==(2760,9)
    def shot(t):
        if 42<=t<54 or 106<=t<123:return insert(t)
        if 39.25<t<42:
            x=(t-39.25)/2.75
            t=39.25+2.75*(x-.435*x*x)
        f=oldtime(t)*24
        # End within the crane shot. Extrapolate the last subframe on its own tangent.
        if 1487<f<1488:return a[1487]+(f-1487)*(a[1487]-a[1486])
        j=int(f+1.e-7);y=max(0,f-j)
        return a[j] if not y or j+1>=len(a) else a[j]*(1-y)+y*a[j+1]
    b=np.stack([shot(i/24) for i in range(3600)])
    t=np.arange(3600)/24
    b[:,6]*=1+.14*S._gate(60,67.8,t)[:,0]-.21*S._gate(68.2,74.45,t)[:,0]+.07*(t>=80)
    b[54*24:80*24]=S._filter(b[54*24:80*24],3.65)
    S.CUTS=CUTS
    assert np.isfinite(b).all() and (b[:,6:]>0).all()
    return b
def patch(stream='tmp/shot3.bin'):
    import struct
    b=compose()
    with open(stream,'r+b') as out:
        n,k,m,start,end=struct.unpack('5i',out.read(20))
        a=b[start:end,:];r,u,d=S._axes(a)
        arr=np.c_[a[:,:3],a[:,6],r,a[:,7],u,[oldtime(j/24) for j in range(start,end)],d,np.full(end-start,3.)].astype('f')
        for j,p in enumerate(arr):
            out.seek(20+(n+m)*32+j*(k+1)*64)
            out.write(p.tobytes())
        a[:,8].astype('f').tofile(stream+'.iris')
if __name__=='__main__':patch()
