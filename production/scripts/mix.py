"""The Light That Never Died. Build the print master and identical two-track VSE split."""
import numpy as np,os,sys,json,subprocess as sp,csv
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import uniform_filter1d,maximum_filter1d
os.chdir(Path(__file__).resolve().parents[1])
N=150*48000;sr=48000
def load(path):
    fs,x=wavfile.read(path)
    assert fs==sr and len(x)==N
    return x.astype('f')/32768
def gain(db):return np.power(10.,np.asarray(db,dtype='f')/20)
def filt(x,f,kind='bandpass'):
    return sosfilt(butter(2,f,kind,fs=sr,output='sos'),x,axis=0).astype('f')
def save(name,a):
    wavfile.write('assets/'+name+'.wav',sr,np.rint(np.clip(a,-.999,.999)*32767).astype('int16'))
v=load('dubbing/narration.wav')
bed=load('assets/foley.wav')
# Suppress low thumps, preserve warmth and lift diction lightly.
v=filt(v,62,'highpass')
v+=.089*filt(v,[120,275])-.095*filt(v,[350,730])+.078*filt(v,[1880,3710])
# Soft voice levelling and a small stereo decay for the room.
e=uniform_filter1d(v*v,2400)
d=np.maximum(10*np.log10(e+1e-9)+17.3,0)*.39
v*=gain(.92-uniform_filter1d(d,1200))
rng=np.random.default_rng(3981)
rev=[]
for k in range(2):
    times=np.arange(35040)/sr
    impulse=np.where(times>.029,rng.normal(size=len(times))*np.exp(-times*10.5),0)
    impulse/=np.linalg.norm(impulse)
    impulse[1016+k*98]+=.365;impulse[1731-k*72]+=.28
    rev.append(fftconvolve(v,impulse.astype('f'))[:N])
voice=v[:,None]+.059*filt(np.stack(rev,1),[140,4530])
# Underscore moves before speech and rises back between cues, with independent
# mid-range space for the voice. Leave peaks for birds, kiln and bell.
timeline=list(csv.DictReader(open('dubbing/timeline.tsv'),delimiter='\t'))
g=np.zeros(15001,'f')
for row in timeline:
    a,b=float(row['in_s']),float(row['out_s'])
    ix=slice(max(0,round(a*100)-39),min(len(g),round(b*100)+69))
    g[ix]=np.maximum(g[ix],np.interp(np.arange(len(g))[ix]/100,[a-.39,a-.06,b+.14,b+.69],[0,1,1,0]))
g=uniform_filter1d(g,25)
duck=np.interp(np.arange(N,dtype='f')/480.,np.arange(len(g)),g).astype('f')[:,None]
bed-=.206*filt(bed,[420,4380])*duck
bed*=gain(-.35-6.62*duck)
# Stereo-linked lookahead peak control, same gain on both stems.
peak=np.max(abs(voice+bed),axis=1)
guard=maximum_filter1d(peak,1920)
lim=uniform_filter1d(np.minimum(1.,gain(-1.63)/(guard+1e-8)),720)
voice*=lim[:,None];bed*=lim[:,None]
save('voice',voice);save('bed',bed);save('mix',bed+voice)
meter={}
for bus in ('voice','bed','mix'):
    r=sp.run([os.environ['FF'],'-nostdin','-v','info','-nostats','-i','assets/'+bus+'.wav','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],check=True,capture_output=True)
    res=r.stderr.decode()
    meter[bus]=res[res.rfind('Summary:'):].split('[out#')[0].strip()
Path('qa/sound7').mkdir(exist_ok=True,parents=True)
Path('qa/sound7/mix.json').write_text(json.dumps(meter,indent=2))
print(meter)
