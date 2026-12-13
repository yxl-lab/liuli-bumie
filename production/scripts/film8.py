"""V8. A fixed focus reference for each eave, then an uninterrupted 41 s crane.
All times are seconds on a 24fps clock. Blender frame numbering starts at one."""
import numpy as np
import film7,stabilize6 as S
from film7 import cam
CUTS=(0,15,35,42,48,54,80,86,92,98,104,109,150)
def oldtime(t):
    if t<98:return film7.oldtime(t)
    # Evening ellipsis between lamp strike and night detail.
    if t<125:return 88.+(t-98)*(2./27.)
    return t-35.
def spline(keys,t):
    # Natural cubic with a nonuniform knot vector, no SciPy dependency in Blender.
    a=np.array(keys,dtype=float);x=a[:,0];v=a[:,1:]
    h=np.diff(x);b=np.diff(v,axis=0)/h[:,None]
    M=np.eye(len(a));rhs=np.zeros_like(v)
    for j in range(1,len(a)-1):
        p,q=h[j-1:j+1];M[j,j-1:j+2]=[p,2*(p+q),q];rhs[j]=6*(b[j]-b[j-1])
    z=np.linalg.solve(M,rhs)
    i=np.clip(np.searchsorted(x,t)-1,0,len(x)-2);p=h[i,None];u=(t-x[i])[:,None]/p
    return v[i]*(1-u)+v[i+1]*u+p*p/6*((1-u)*u*((u-2)*z[i]-(u+1)*z[i+1]))
def lift():
    # aim manually, staying on the west side of the tower. Clear the bank before
    # dropping to river level. As the city appears rise into the title framing.
    keys=[
    # sec   camera xyz           target xyz      focal   f/
    [109, -8.12,-1.80,42.92, -6.175,-1.505,43.10, 57,9.5],
    [111, -9.22,-1.34,42.85, -6.10,-1.37,43.17, 53,9.5],
    [113, -11.25,-.36,42.48, -5.91,-1.08,43.31, 48,9],
    [115, -15.55,1.85,42.01, -5.27,-.64,43.72, 44,8.5],
    [117, -23.8,6.60,41.55, -3.82,-.19,44.43, 42,8],
    [119, -38.45,16.9,41.0, -1.26,.81,45.24, 40,8],
    [121, -59.,41.,39.8, 2.6,3.2,45.3, 37.5,7.7],
    [123, -86.,82.,34., 9.,7.,42., 35.8,7.4],
    [125, -108.,130.,26., 17.,13.,36., 35.7,7.2],
    [127, -128.,166.,15.5, 24.,18.,31., 36.7,6.9],
    [130, -154.3,174.3,6.8, 29.6,24.9,26.8, 38.2,6.4],
    [132, -160.5,171.3,7.2, 29.8,27.5,27.1, 38.1,6.1],
    [135, -169.7,169.7,9.36, 31.8,31.8,31.6, 37.15,6.1],
    [139, -181.,173.,16.5, 34.,35.,36., 38.5,6.2],
    [143, -187.,178.,23.4, 35.,36.,37.5, 39.,6.3],
    [147, -196.,182.,31.1, 40.,43.,38., 40.4,6.3],
    [150, -201.,184.,36., 42.,46.,38., 41.2,6.3]]
    arr=spline(keys,np.arange(109*24,150*24)/24)
    a=np.stack([cam(p[:3],p[3:6],p[6],p[7]) for p in arr])
    return a
def ease(x):return x*(.60+.4*x*(3-2*x))
def compose():
    a=film7.compose()
    import ear8
    ear8.match(a,spline,S,cam)
    for j in range(80*24,109*24):
        t=j/24
        if t<86:
            x=ease((t-80)/6.)
            a[j]=cam((-8.125-.472*x,-.026-.347*x,44.476+.219*x),(-7.647,-.509-.112*x,44.353+.025*x),64.1-5*x,14.0)
        elif t<92:
            x=ease((t-86)/6)
            a[j]=cam((-8.99-.42*x,-1.819-1.665*x,44.235-.545*x),(-7.58,-3.048-.045*x,44.482+.015*x),59.-6*x,8.)
        elif t<98:
            x=ease((t-92)/6)
            a[j]=cam((-7.54-.245*x,-1.066-.592*x,43.145-.182*x),(-6.19,-1.54+.034*x,43.057+.035*x),54.-3*x,9.5)
        elif t<104:
            x=ease((t-98)/6)
            a[j]=cam((-8.44+.143*x,-1.653+.31*x,44.625-.196*x),(-7.64,-1.145+.082*x,44.347),69.-2*x,13.5)
        else:
            x=ease((t-104)/5)
            a[j]=cam((-8.278-.504*x,-2.634-.485*x,44.726-.80*x),(-7.567,-3.042,44.451+.06*x),60.-5*x,9.)
    a[109*24:]=lift()
    S.CUTS=CUTS
    assert np.isfinite(a).all() and np.min(a[:,6:])>0
    return a
def axes(a):
    x,y,z=a[:,3:6].T
    X,Y,Z=np.cos(x),np.cos(y),np.cos(z)
    h,k,l=np.sin(x),np.sin(y),np.sin(z)
    return np.c_[Z*Y,l*Y,-k],np.c_[Z*k*h-l*X,l*k*h+Z*X,Y*h],np.c_[-Z*k*X-l*h,-l*k*X+Z*h,-Y*X]
def patch(stream):
    import struct
    with open(stream,'r+b') as out:
        n,k,m,start,end=struct.unpack('5i',out.read(20))
        a=compose()[start:end];r,u,d=axes(a)
        arr=np.c_[a[:,:3],a[:,6],r,a[:,7],u,[oldtime(j/24) for j in range(start,end)],d,np.full(end-start,{0:1,360:2,840:3,3240:5}[start])].astype('f')
        for j,p in enumerate(arr):
            out.seek(20+(n+m)*32+j*(k+1)*64);out.write(p.tobytes())
        a[:,8].astype('f').tofile(stream+'.iris')
if __name__=='__main__':
    import sys
    for p in sys.argv[1:]:patch(p)
