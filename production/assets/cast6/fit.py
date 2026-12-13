"""Fit Dan Ulrich's CC0 L3 to the existing character wardrobe in mm."""
import numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parents[2]
d=np.load(root/'tmp/casting/GEO-body_male_realistic.npz')
v=d['v'].astype('d')*1000
t=d['t']
v[:,2]+=272-v[:,2].max()
t=t[v[t,2].min(axis=1)>-14]
ix,t=np.unique(t,return_inverse=True);t=t.reshape(-1,3).astype('i');v=v[ix]
x,y,z=v.T
def c(q):
 q=np.clip(q,0,1);return q*q*(3-2*q)
def fall(q):
 return np.exp(-q*q)
x*=.924+.016*fall((z-101)/37)
y[:]=y*.952-26
# nose bridge, eyelid and malar plane
y+=7.1*fall(x/16)*fall((z-135)/28)-1.9*fall((abs(x)-46)/15)*fall((z-137)/19)
z+=.8*fall((z-160)/22)+1.75*fall((z-92)/19)
# Compress at the collar. Preserve the ear helix and the new jaw.
a=c((53-z)/43)
x*=1-.41*a
y[:]=y*(1-a*.35)-11*a
z-=15*a
# Fit only the invisible interior of the wrap to hm08, by radial regression.
src=np.load(root/'assets/figure/hm08-craftsmen.npz')
u=src['young']*.64+src['elder']*.36
u[:,2]+=163-(src['cy']*.64+src['ce']*.36)[2]
u[:,1]-=15+11*c((u[:,2]-30)/105)
def radius(v):
 q=v-[0,-56,164];r=np.linalg.norm(q,axis=1)
 return q/r[:,None],r
vec,r=radius(v);v0,r0=radius(u[u[:,2]>68])
dd,idx=cKDTree(v0).query(vec,k=8)
w=1/(dd**2+.00018)
rr=(r0[idx]*w).sum(axis=1)/w.sum(axis=1)
mask=np.maximum(c((z-183)/23),c((y+48)/38)*c((z-82)/50))
v+=vec*((rr-1.6-r)*mask)[:,None]
# A slightly crooked septum. A scar at the right brow. A small lift at the left commissure.
x+=1.1*fall(x/18)*fall((z-139)/23)*c((-y-115)/22)
z+=1.1*fall((x+21)/9)*fall((z-94)/13)*c((-y-115)/22)
y+=.62*fall((x-41+.22*(z-176))/1.4)*fall((z-175)/7)*c((-y-115)/22)
print(v.min(0),v.max(0),len(v),len(t))
np.savez_compressed(root/'assets/cast6/master.npz',v=(v-[0,-32,82]).astype('f')*.001,t=t)
