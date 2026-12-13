"""Check AAC alignment against 48 kHz WAV masters and soft subtitle round trip."""
import re,sys,os,json,subprocess as sp
from pathlib import Path
import numpy as np
from scipy.io import wavfile
os.chdir(Path(__file__).resolve().parents[1])
ff=os.environ['FF']; test=len(sys.argv)>1
film=sys.argv[1] if test else 'deliverables/琉璃不灭.mp4'
clean=sys.argv[2] if len(sys.argv)>2 else 'deliverables/琉璃不灭·可选字幕.mp4'
def extract(path,stream,args):
    return [ff,'-nostdin','-xerror','-v','error','-i',path,'-map','0:'+stream]+args+['-']
def parse(text):
    return [b.splitlines()[1:] for b in re.split(r'\n{2,}',text.strip().replace('\r',''))]
subs=sp.check_output(extract(clean,'s:0',['-f','srt'])).decode()
cues=parse(Path('dubbing/narration.srt').read_text())
assert len(cues)==17 and parse(subs)==cues,(parse(subs)[:2],cues[:2])
out={'captions_on_master':True,'subtitle_count':len(cues),'identical_captions_and_times':True}
for j,name in enumerate(['mix','foley']):
    rate,ref=wavfile.read('assets/'+name+'.wav',mmap=True)
    assert rate==48000 and ref.shape==(rate*150,2)
    # Compute sample-aligned correlation in one-second blocks. Avoid holding an
    # entire decoded stereo feature and several float copies in RAM.
    n=0
    peak=xy=xx=yy=0.
    cmd=extract(film,'a:'+str(j),['-ac','2','-ar','48000','-f','f32le'])
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        while data:=proc.stdout.read(rate*8):
            a=np.frombuffer(data,'<f4').reshape(-1,2)
            peak=max(peak,float(abs(a).max()))
            r=ref[n:n+len(a)].astype('f')/32768
            x=a[:len(r)]
            n+=len(a)
            xy+=float(np.sum(x*r,dtype=float))
            xx+=float(np.sum(x*x,dtype=float))
            yy+=float(np.sum(r*r,dtype=float))
        assert proc.wait()==0
    assert abs(n-len(ref))<=1024 and peak>0
    corr=float(xy/np.sqrt(xx*yy))
    peak=20*np.log10(peak)
    assert corr>.98 and peak<0,(name,corr,peak)
    out[name]=dict(decoded_samples_per_channel=n,sample_rate=rate,peak_dbfs=float(peak),zero_lag_correlation=corr)
print(json.dumps(out,indent=2))
if not test:Path('qa/audio_check.json').write_text(json.dumps(out,indent=2))
