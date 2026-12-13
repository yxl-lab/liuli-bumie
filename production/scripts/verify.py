"""Decode every delivered frame, inspect sample timing, retain contact sheets and audio meter."""
from pathlib import Path
import struct,os,subprocess as sp,sys,json,re
from PIL import Image,ImageDraw
import numpy as np
os.chdir(Path(__file__).resolve().parent.parent)
ff=os.environ['FF'];p=Path(sys.argv[1] if len(sys.argv)>1 else 'deliverables/琉璃不灭.mp4')
def unpack(a,fmt):return struct.unpack('>'+fmt,a)
def boxes(f,lo,hi):
    while lo+8<=hi:
        f.seek(lo);n,name=unpack(f.read(8),'I4s');header=8
        if n==1:n=unpack(f.read(8),'Q')[0];header=16
        if n==0:n=hi-lo
        assert lo+n<=hi and n>=header
        yield name.decode('latin1'),lo+header,lo+n
        lo+=n
def atom(f,lo,hi,name):return next((u,v) for k,u,v in boxes(f,lo,hi) if k==name)
out={'file':str(p),'bytes':p.stat().st_size}
with p.open('rb') as f:
    for typ,start,end in boxes(f,*atom(f,0,p.stat().st_size,'moov')):
        if typ!='trak':continue
        m=atom(f,start,end,'mdia')
        f.seek(atom(f,*m,'hdlr')[0]+8);kind=f.read(4).decode('ascii')
        f.seek(atom(f,*m,'mdhd')[0]);version=f.read(1)[0];f.read(19 if version else 11)
        ts,duration=unpack(f.read(12 if version else 8),'IQ' if version else 'II')
        tab=atom(f,*atom(f,*m,'minf'),'stbl')
        f.seek(atom(f,*tab,'stts')[0]+4);n=unpack(f.read(4),'I')[0];stts=[unpack(f.read(8),'II') for _ in range(n)]
        f.seek(atom(f,*tab,'stsd')[0]+12);codec=f.read(4).decode('ascii')
        if kind=='soun' and 'soun' in out:kind='ambience'
        out[kind]={'codec':codec,'timescale':ts,'raw_track_duration':duration/ts,'time_to_sample':stts}
        if kind=='vide':
            f.read(24);width,height=unpack(f.read(4),'HH')
            out[kind].update(width=width,height=height,fps=ts/stts[0][1])
            assert (width,height)==(3840,2160) and ts%24==0 and stts==[(3600,ts//24)] and duration==150*ts
        elif kind in ['soun','ambience']:
            assert ts==48000 and codec=='mp4a' and abs(duration-150*ts)<=1024
assert 'ambience' in out and not any(isinstance(v,dict) and v.get('codec')=='tx3g' for v in out.values())
log=open('qa/decode.log','w')
proc=sp.Popen([ff,'-xerror','-hwaccel','videotoolbox','-threads','3','-nostdin','-nostats','-hide_banner','-i',str(p),'-map','0:v:0','-an','-vf','scale=320:180:flags=fast_bilinear','-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE,stderr=log)
# Two 4 x 9 contact sheets. Check both sides of each new cut.
times=[
  2, 6, 10, 12, 14.95, 15, 18, 22, 24.5, 27, 29, 31.5,
  33.5, 34.95, 35, 36.3, 38.35, 39.2, 40.1, 41.95, 42, 43,
  45.5, 47.95, 48, 50, 52.2, 53.95, 54, 57, 60, 62.95,
  63, 66.25, 70, 73.95,
  74, 77, 79.95, 80, 83, 85.95, 86, 88.5, 91.95, 92, 94.25,
  97.95, 98, 102, 103.95, 104, 108.95, 109, 112, 114.5,
  117.95, 118, 121.5, 122.95, 123, 126, 129, 132, 134.95,
  135, 137, 139, 141, 144, 147, 149.95]
selection=[round(t*24) for t in times]
assert len(selection)==len(set(selection))==72 and max(selection)<3600
sheets=[Image.new('RGB',(1280,180*9)) for _ in range(2)]
light=[];motion=[];prev=None
while True:
    data=proc.stdout.read(320*180*3)
    if not data:break
    n=len(light);raw=np.frombuffer(data,'uint8').reshape(180,320,3);a=raw[::2,::2].astype('f');light.append(float(a.mean()))
    motion.append(0 if prev is None else float(abs(a-prev).mean()));prev=a
    if n in selection:
        j=selection.index(n);im=Image.frombytes('RGB',(320,180),data)
        ImageDraw.Draw(im).text((8,8),'%05.2fs'%(n/24),fill='white',stroke_width=1,stroke_fill='black')
        sheets[j//36].paste(im,((j%4)*320,(j%36)//4*180))
assert proc.wait()==0 and len(light)==3600
log.close()
for j,im in enumerate(sheets):im.save('qa/film%d.jpg'%(j+1),quality=93)
out['frames_decoded']=len(light);out['seconds']=len(light)/24
out['lowest_nonfade_levels']=[(round(int(x)/24,3),round(light[x],1)) for x in np.argsort(light[35:-44])[:8]+35]
out['largest_mean_absolute_changes']=[(round(int(x)/24,3),round(motion[x],2)) for x in np.argsort(motion)[-12:][::-1]]
out['unchanged_frames_after_first_second']=sum(x==0 for x in motion[24:-48])
out['cut_metrics']=[dict(at_seconds=t,frame0=t*24,
    rgb_mean_before_after=[round(light[t*24-1],3),round(light[t*24],3)],
    mean_abs_change=round(motion[t*24],3))
    for t in [15,35,42,48,54,80,86,92,98,104,109,123,135,139]]
np.savetxt('qa/light_motion.csv',np.stack((np.arange(len(light)),light,motion),axis=1),fmt=['%d','%.4f','%.4f'],delimiter=',',header='frame0,RGB_mean,mean_abs_delta')
a=sp.run([ff,'-hide_banner','-v','info','-nostats','-xerror','-i',str(p),'-map','0:a:0','-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode()
Path('qa/audio_final.log').write_text(a)
assert '48000 Hz, stereo' in a
out['audio_summary']=a[a.rfind('Summary:'):].strip()
Path('qa/final.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False))
