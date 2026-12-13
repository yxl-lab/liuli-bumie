"""Keep the eye line locked to the same area of the brick across the lighting cut."""
import numpy as np
from pathlib import Path
def match(a,spline,S,cam):
    tr=np.load(Path(__file__).resolve().parents[1]/'assets/follow8.npy')
    # x,y,z in the carried brick, then x and z of the ray (y is recovered),
    # focus depth, lens in mm, and working stop. Match in object space.
    keys=[
        [787,.017,-.077,-.013,-.19,.04,.49,49,9.],
        [804,.017,-.080,-.009,-.18,.047,.367,55.3,10.2],
        [820,.025,-.087,.001,-.135,.038,.259,58.6,13.8],
        [832,.032,-.090,.006,-.101,.017,.200,60.,16.4],
        [839.5,.0337,-.0906,.0072,-.094,.013,.188,60.,17.2],
        [847,.032,-.089,.008,-.129,.037,.210,57.5,15.3],
        [856,.022,-.085,.010,-.191,.041,.273,52.,12.],
        [864,.021,-.081,.012,-.249,-.017,.340,45.2,9.1],
        [872,.034,-.072,.019,-.371,-.16,.373,40.,7.3],
        [884,.045,-.026,.037,-.651,-.35,.50,35.4,6.],
    ]
    t=np.arange(787,885)
    vals=spline(keys,t)
    y=S._gate(789,813,t)[:,0]*(1-S._gate(860,877,t)[:,0])
    for j,row,w in zip(t,vals,y):
        m=tr[j-768];r=m[:3,:3]
        target=m[:3,3]+r@row[:3]
        x,z,d,l,f=row[3:];ray=r@np.array([x,np.sqrt(1-x*x-z*z),z])
        new=cam(target-ray*d,target,l,f)
        a[j]=a[j]*(1-w)+new*w
    # Counter the last few degrees of wrist roll before the two shots meet.
    # Rebuild XYZ Euler angles from a basis transported in the tile's plane.
    r,u,f=S._axes(a)
    for j in range(811,840):
        m=tr[j-768][:3,:3]
        w=S._gate(811,836,np.array([float(j)]))[0,0]
        theta=np.arctan2(-r[j]@m[:,2],u[j]@m[:,2])*w
        R=np.cos(theta)*r[j]+np.sin(theta)*u[j]
        U=np.cos(theta)*u[j]-np.sin(theta)*r[j]
        a[j,3:6]=np.arctan2(U[2],-f[j,2]),np.arcsin(-R[2]),np.arctan2(R[1],R[0])
