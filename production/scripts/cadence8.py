"""Only for playback tests. Evaluate the six-second move at 24 or 60 Hz.
Analytic camera and light time. Subframe object matrices use the Blender samples.
There is no frame interpolation of the rendered pictures."""
from pathlib import Path
import os,sys,struct,subprocess as sp,numpy as np,json
import film8 as rail
folder=Path('deliverables')
def output(fps):
    return folder/('日檐·%dfps.mp4'%fps)
def tracks(src):
    with open(src,'rb') as f:n,k,m,s,e=struct.unpack('5i',f.read(20))
    assert s==840 and e==3336
    return np.memmap(src,dtype='<f4',mode='r+',offset=20+32*(n+m),shape=(e-s,k+1,16)),s
def render():
    name=Path('tmp/cadence.bin')
    iris=name.with_suffix('.bin.iris')
    # APFS copy-on-write protects the original mesh & the reference tracks.
    name.unlink(missing_ok=True)
    try:
        sp.run(['cp','-c','tmp/shot3.bin',str(name)],check=True)
        a,s=tracks(name)
        base=np.array(a[1920-s:2065-s])
        anchor=rail.compose()[1920:2064]
        for fps in [24,60]:
            count=6*fps
            t=np.arange(count)/fps
            x=rail.ease(t/6.)
            b=np.stack([rail.cam((-8.125-.472*u,-.026-.347*u,44.476+.219*u),(-7.647,-.509-.112*u,44.353+.025*u),64.1-5*u,14.0) for u in x])
            assert np.allclose(b[::fps//12],anchor[::2],rtol=0,atol=1.e-8)
            r,u,d=rail.axes(b)
            cameras=np.c_[b[:,:3],b[:,6],r,b[:,7],u,62+t,d,np.full(count,3)].astype('f')
            assert np.allclose(cameras[::fps//12],base[:144:2,0],rtol=0,atol=1.e-5)
            # Reuse a continuous block of the scratch file without crossing any edit.
            start=2616
            for i,j in enumerate(t*24):
                p=int(j)
                a[start-s+i,1:]=base[p,1:]+(base[p+1,1:]-base[p,1:])*(j-p)
                a[start-s+i,0]=cameras[i]
            a[start-s+count]=a[start-s+count-1]
            a.flush()
            np.full(len(a),14,'f').tofile(iris)
            env={**os.environ,'LIULI_FRAMES':','.join(str(i) for i in range(start,start+count))}
            w=1280;h=720
            tmp=Path('tmp/test%d.mp4'%fps)
            with sp.Popen(['tmp/liuli',str(name),str(w),str(h),str(start),str(start+count)],stdout=sp.PIPE,env=env) as p:
                sp.run([os.environ['FF'],'-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1280x720','-framerate',str(fps),'-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=nv12','-c:v','h264_videotoolbox','-b:v',str(fps*450000),'-g',str(fps),'-video_track_timescale','24000','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','faststart',str(tmp)],stdin=p.stdout,check=True)
                assert p.wait()==0
            tmp.replace(output(fps))
    finally:
        name.unlink(missing_ok=True);iris.unlink(missing_ok=True)
def inspect():
    out={};first=None
    from flow6 import motion,ref
    from PIL import Image
    sheet=Image.new('RGB',(960,360))
    for i,fps in enumerate((24,60)):
        data=sp.check_output([os.environ['FF'],'-nostdin','-v','error','-xerror','-threads','2','-i',str(output(fps)),'-an','-filter_threads','1','-vf','scale=320:180:flags=area','-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-'])
        seq=np.frombuffer(data,'u1').reshape(-1,180,320,3)
        assert len(seq)==fps*6
        for j,t in enumerate((0,3,5)):sheet.paste(Image.fromarray(seq[t*fps]),(320*j,180*i))
        lum=seq[:,:,:,1]
        old=ref(lum[0]);steps=[]
        for j in range(1,len(seq)):
            assert not np.array_equal(seq[j],seq[j-1])
            cur=ref(lum[j]);v=motion(old,cur)
            steps.append(np.nanmedian(np.linalg.norm(v[:,:2],axis=1))*4);old=cur
        common=seq[::fps//12].astype(float)
        if first is None:first=common
        delta=np.abs(common-first).mean((1,2,3))
        out[fps]=dict(frames=len(seq),identical=0,pixels_1280_estimated=float(np.nanmedian(steps)),shared_time_mad=float(np.median(delta)),shared_time_peak_mad=float(np.max(delta)))
    print(out,flush=True)
    sheet.save('qa/cadence.jpg',quality=95)
    Path('qa/cadence.json').write_text(json.dumps(out,indent=2))
    assert out[60]['shared_time_peak_mad']<3
if __name__=='__main__':
    if '--check' not in sys.argv:render()
    inspect()
