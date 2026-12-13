"""Audit motion *as supplied to Metal* against the Blender rail and the 4 s overlap."""
import struct,json,csv
from pathlib import Path
import numpy as np
import film8
S=film8.S
project=Path(__file__).resolve().parents[1]
out=project/'qa'
def load(i):
    p=project/f'tmp/shot{i}.bin'
    with p.open('rb') as f:n,k,m,s,e=struct.unpack('5i',f.read(20))
    a=np.memmap(p,dtype='<f4',mode='r',offset=20+32*(n+m),shape=(e-s,k+1,16))
    return np.array(a[:,0],float),np.fromfile(str(p)+'.iris','f')
def run():
    pos,stop=zip(*(load(i) for i in (1,2,3,5)))
    delta=abs(pos[2][-96:,:15]-pos[3][:96,:15]).max()
    assert delta<1.e-4
    p=np.concatenate((*pos[:3],pos[3][96:]))
    iris=np.concatenate((*stop[:3],stop[3][96:]))
    b=film8.compose()
    R,U,F=film8.axes(b)
    ref=np.c_[b[:,:3],b[:,6],R,b[:,7],U,[film8.oldtime(j/24) for j in range(3600)],F]
    err=np.abs(ref-p[:,:15]).max()
    assert len(p)==3600 and err<.0001 and np.max(abs(iris-b[:,8]))<.0001
    L=p[:,3]
    M=p[:,[4,5,6,8,9,10,12,13,14]].reshape(-1,3,3)
    orth=np.max(abs(M@M.transpose(0,2,1)-np.eye(3)))
    assert orth<1.e-5
    rows=[]
    for start,end in zip(film8.CUTS,film8.CUTS[1:]):
        sl=slice(24*start,24*end)
        d=p[sl]
        r,u,f=M[sl].transpose(1,0,2);foc=d[:,7:8];lens=d[:,3:4];eye=d[:,:3]
        dv=np.diff(eye,axis=0)
        angles=np.linalg.norm(np.diff(f,axis=0),axis=1)*180/np.pi
        acc=[]
        for x,y in ((0,0),(-.28,.17),(.28,.17),(-.28,-.17),(.28,-.17)):
            q=eye+foc*(f+(x*r+y*u)*36/lens)
            v=q[:-1]-eye[1:]
            z=(v*f[1:]).sum(1)
            uv=np.c_[(v*r[1:]).sum(1),(v*u[1:]).sum(1)]*lens[1:]/(36*z[:,None])
            acc.append(np.linalg.norm(np.diff(uv,axis=0),axis=1)*3840)
        accel=np.median(np.array(acc),axis=0)
        assert angles.max()<2.3 and np.linalg.norm(dv,axis=1).max()<3.1
        rows.append([start,end,round(np.linalg.norm(dv,axis=1).max(),6),round(angles.max(),6),round(abs(np.diff(lens[:,0])).max(),6),round(np.quantile(accel,.95),4),round(np.max(accel),4),round(start+(np.argmax(accel)+1)/24,3)])
    with open(out/'camera.csv','w') as f:
        w=csv.writer(f);w.writerow('in_s out_s step_m_max angle_deg_max focal_length_delta_mm_max projected_accel_p95_px projected_accel_peak_px peak_time_s'.split());w.writerows(rows)
    report=dict(sample_count=len(p),continuous_shots=len(rows),shared_overlap_frames=96,max_overlap_difference=float(delta),max_orthogonality_error=float(orth),max_rail_difference=float(err),max_aperture_difference=float(np.max(abs(iris-b[:,8]))))
    (out/'camera.json').write_text(json.dumps(report,indent=2))
    print(report)
if __name__=='__main__':run()
