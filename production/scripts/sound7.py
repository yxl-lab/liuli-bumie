"""琉璃不灭 · 150 s / 24 fps / 48 kHz stereo
Run 'source env.sh; python3 -B scripts/sound7.py' in the project root.
The locked 115-second source is regenerated locally if the previous cut has
already been removed. No speech model or external audio assets are required.
"""
import os, sys, hashlib, json, subprocess, re, tempfile
from pathlib import Path
import sound as s
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ.setdefault('FF', s.ff)
Q=Path('qa/sound7')
Q.mkdir(exist_ok=True,parents=True)
Path('tmp').mkdir(exist_ok=True)
SR=s.SR
FPS=24
LENGTH=150
OLD=Path('tmp/optional-reference')
SOURCE='3ef0b62d5de3813c6c6ecca9c3e5e14b0ec9967b17dbdde637e77282f0343353'

def sha(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def run(script):
    subprocess.run([sys.executable,'-B',script],check=True)

def original():
    src=OLD/'assets/foley.wav'
    if src.exists() and sha(src)==SOURCE:
        return wavfile.read(src)
    # Recreate the approved source procedurally. Avoid shipping a second
    # 21 MB intermediate or requiring access to any earlier project folder.
    with tempfile.TemporaryDirectory(dir='tmp') as t:
        p=Path(t)/'original.wav'
        subprocess.run([sys.executable,'-B','scripts/sound.py',str(p)],check=True)
        if sha(p)!=SOURCE:
            print('Warning: local DSP library differs from reference. Check source before delivery.')
        return wavfile.read(p)

def air(d,low,pan,width):
    for lo,hi,db,step,spread in [(43,174,0,1.20,.55),(180,540,-4.9,.97,.78),
                               (550,1770,-10,.64,.89),(1800,6400,-18,.44,.97)]:
        curve=[(x,y+db) for x,y in low]
        s.bed(lo,hi,curve,pan,width*spread,.31,step)
    s.finish('air',0,d,1.5,.03,-13,3300,[(.033,.32),(.085,-.19)])

def sparrow(t,p,h,v):
    s.trill(t,[(0,.77*h),(.067,.85*h),(.154,1.17*h),(.215,.9*h)],p,v)
    s.trill(t+.237,[(0,.98*h),(.053,1.17*h),(.135,.81*h)],p-.03,v-1)
    s.trill(t+.432,[(0,1.16*h),(.052,1.08*h),(.16,.78*h),(.235,.70*h)],p-.06,v-4)

def glazed_brick(d):
    # The preceding bell and the last touch of the mason's sleeve carry
    # into the detail. Two short knocks recede towards the scaffolding.
    air(d,[(0,-35),(1.65,-37),(4.2,-40),(7,-36),(9.5,-37.5),(d,-34)],
        [(0,-.23),(5,-.08),(d,.13)],.86)
    s.rub(.76,.61,-.34,-31,420)
    for a,h,v,p in [(1.86,141,-29,-.58),(2.29,157,-33,-.62),(4.74,194,-37,-.76)]:
        s.hit(a,h,p,v,s.WOOD,1.81)
        s.hit(a+.026,h*1.8,p*.76,v-9,s.WOOD,1.57)
    s.finish('scaffold',0,d,1.34,.021,-7.6,4950,[(.011,.33),(.023,-.21),(.063,.16)])
    # The white elephant recalls the quiet upper partials of the museum.
    s.texture(.02,d-.08,(98.07,146.83,196.00,293.72),-30.5,.13,.00034)
    s.reson(2.71,4.85,880,s.GLASS,-32,.26,.065,.001,1.61)
    s.reson(5.72,4.56,1174.66,s.GLASS,-35,-.31,.12,.0009,1.5)
    s.event(5.46,3.94,381,3210,-34,.17,.77,.84,.19)
    s.chime(8.13,983,.34,-30,1.12,.59)
    s.chime(8.74,981,.37,-36,.78,.73)
    sparrow(10.23,-.67,2183,-39)
    s.finish('ceramic',0,d,2.6,.032,-6.8,6000,[(.034,.26),(.097,-.13)])

def reveal(d):
    # Momentary dip beneath the close eave, followed by a low bell in
    # the open courtyard. The existing higher bronze answers at 71.82 s.
    air(d,[(0,-34),(.77,-40),(1.21,-42),(2.37,-35),(4.56,-34),(d,-38)],
        [(0,-.13),(2,.19),(d,0)],1.)
    s.event(.39,2.89,43,236,-25,.04,.71,.58,.095)
    s.event(.87,3.6,315,2540,-32,-.14,.69,.71,.12)
    s.bronze(1.12,98.,-.14,-21.9,1.05)
    s.texture(.5,d-.5,(146.75,220.16,293.62,440.32,587.33),-28.5,-.13,.00034)
    s.chime(3.76,1174,.63,-31,1.17,.56)
    s.chime(4.34,1322,.49,-36,.84,.71)
    s.finish('open_court',0,d,3.93,.059,-4.1,5210,[(.064,.29),(.097,-.16),(.174,.26)])

def night(d):
    # The miniature scene is heard from beneath the bells. A much closer
    # flame and a water reflection prepare the cut to the river.
    air(d,[(0,-34),(3.7,-36),(7.5,-39),(11.5,-39.5),(15.5,-36),(d,-35)],
        [(0,.12),(6,-.23),(d,-.06)],1.)
    s.texture(0,12.4,(73.45,146.78,219.93,294.13,440.02),-29,-.24,.00033)
    s.texture(6.13,d-6.14,(97.95,146.85,196.03,293.67,392.06),-30,.24,.00026)
    for a,h,p,v,k,f in [(1.06,880,-.34,-25,1.43,.18),(1.49,879,-.31,-31,1.05,.22),
                        (2.43,1174,.58,-33,1.12,.56),(5.25,1177,-.3,-34,.99,.68),
                        (10.14,1322,.62,-35,.89,.68),(14.15,981,-.48,-31,1.16,.74)]:
        s.chime(a,h,p,v,k,f)
    s.reson(7.46,5.5,587.33,s.GLASS,-31,.25,.046,.0005,1.82)
    s.finish('lit_eaves',0,d,3.2,.035,-5.8,5800,[(.026,.34),(.053,-.11),(.142,.24)])
    # Irregular, quiet chirrups, a few wick ticks and the wash below.
    for i in range(16):
        a,h,p=s.U(.18,d-.66),s.U(3850,4740),s.U(-.78,.78)
        for j in range(s.rng.integers(3,6)):
            n=s.U(.028,.046)
            t=s.clock(n)
            y=np.sin(s.twopi*h*(t+.000031*np.sin(t*119)))*np.sin(np.pi*t/n)**1.8
            s.out(a+j*.052,y,p,s.U(-59,-51))
    for a in [4.17,4.52,5.42,6.69,6.73,9.21,10.62,11.76,11.86,12.11,13.66]:
        s.event(a,.058,s.U(352,800),6600,s.U(-44,-37),s.U(.07,.31),.0004,.007)
        s.event(a+.003,.125,111,880,-46,.17,.0025,.021,.27)
    s.bed(148,940,[(0,-63),(8,-52),(d,-43)],-.23,.81,.34,.64)
    s.bed(920,5770,[(0,-68),(8,-59),(d,-49)],-.16,.89,.48,.36)
    for a,v,p in [(8.01,-38,-.44),(12.38,-36,.21),(15.51,-32,-.64),(16.74,-34,-.37)]:
        s.event(a,1.22,371,3210,v,p,.15,.24,.56)
        s.event(a+.16,.89,74,224,v-3,p,.06,.23,.29)
    s.finish('night_detail',0,d,1.14,.023,-11,5300,[(.031,.25),(.064,-.21)])

def generate():
    rate,src=original()
    assert rate==SR and src.shape==(115*SR,2) and src.dtype==np.int16
    master=np.zeros((LENGTH*SR,2),dtype=np.int16)
    # Each bridge includes two extra handles. Only its exact picture
    # duration is inserted. Outside the handles the underlying PCM is intact.
    prev=offset=0
    stats=[]
    for index,(scene,at,insert,fade,target) in enumerate([
        (glazed_brick,42.,12,.79,-27.0),
        (reveal,50.19,6,1.62,-23.7),
        (night,87.94,17,1.21,-26.8)]):
        a=s.frames(at)
        n=s.frames(fade)
        k=s.frames(insert)
        d=insert+fade
        start=a+offset
        master[prev+offset:start]=src[prev:a]
        s.reset(d,230715+index)
        scene(d)
        bridge=s.filt(s.mix,31,17800,2)
        bridge*=s.gain(target-s.db(s.rms(bridge)))
        ang=(np.pi*.5)*(.5-.5*np.cos(np.linspace(0,np.pi,n,dtype='f')[:,None]))
        x0,x1=np.cos(ang),np.sin(ang)
        old=src[a:a+n].astype('f')/32767
        bridge[:n]=x0*old+x1*bridge[:n]
        bridge[-n:]=x1*old+x0*bridge[-n:]
        assert np.isfinite(bridge).all() and np.max(abs(bridge))<.83
        master[start:start+k+n]=np.rint(bridge*32767).astype('int16')
        stats.append(dict(scene=scene.__name__,start=start/SR,end=(start+k+n)/SR,
                          duration_added=insert,fade_seconds=fade,
                          rms=round(float(s.db(s.rms(bridge))),2),
                          peak=round(float(s.db(np.max(abs(bridge)))),2)))
        prev=a+n
        offset+=k
    master[prev+offset:]=src[prev:]
    assert offset==35*SR
    for a,b,shift in [(0,42,0),(43,50,12),(52,87,18),(90,115,35)]:
        assert np.array_equal(src[a*SR:b*SR],master[(a+shift)*SR:(b+shift)*SR])
    wavfile.write('assets/foley.wav',SR,master)
    return stats

def audit(bridges=None):
    report=dict(duration=LENGTH,sample_rate=SR,frames=FPS*LENGTH,samples=LENGTH*SR,
                patches=bridges,reference_sha256=SOURCE,files={})
    filepaths=['assets/'+name+'.wav' for name in ['mix','voice','bed','foley']]
    filepaths+=['dubbing/narration.wav','dubbing/beeps.wav']
    for p in filepaths:
        rate,w=wavfile.read(p,mmap=True)
        assert rate==SR and len(w)==SR*LENGTH and w.dtype==np.int16
        assert w.ndim==(2 if p.startswith('assets') else 1)
        errors=[]
        for j in range(0,len(w),SR):
            sec=w[j:j+SR].astype('f')/32768
            errors.append(round(float(s.db(s.rms(sec))),2))
        report['files'][p]=dict(sha256=sha(p),rms_dbfs=errors)
        if 'beeps' not in p:
            result=subprocess.run([s.ff,'-nostdin','-hide_banner','-nostats','-i',p,'-af',
                'ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True)
            summary=result.stderr.decode().split('Summary:')[-1]
            stats={name:float(re.search(r'\b'+key+r':\s*([-0-9.]+)',summary)[1]) for name,key in
                   [('LUFS','I'),('LRA','LRA'),('dBTP','Peak')]}
            assert stats['dBTP']<=-1.0
            report['files'][p].update(stats)
            print(p,stats)
    mix,vo,bed,fx,dry,beeps=[wavfile.read(p,mmap=True)[1] for p in filepaths]
    residual=0
    for a in range(0,len(mix),SR):
        cut=slice(a,a+SR)
        residual=max(residual,int(np.max(abs(mix[cut].astype('i')-vo[cut]-bed[cut]))))
    assert residual<=1
    report['stem_sum_max_error_pcm16']=residual
    # Confirm each gap is silent on the dry narration only.
    assert not np.any(dry[42*SR:74*SR]) and not np.any(dry[106*SR:123*SR])
    old=OLD/'dubbing/narration.wav'
    if old.exists():
        raw=wavfile.read(old,mmap=True)[1]
        for a,b,shift in [(0,42,0),(42,52,12),(52,88,18),(88,115,35)]:
            assert np.array_equal(raw[a*SR:b*SR],dry[(a+shift)*SR:(b+shift)*SR])
        report['dry_voice_old_pcm_identical']=True
    rows=json.loads(Path('assets/subs/cues.json').read_text())
    assert len(rows)==17 and rows[7]['start']==1786 and rows[11]['start']==2959
    use=['none.png']*3600
    for line in rows:
        use[line['start']:line['end']]=[line['file']]*(line['end']-line['start'])
    for i,name in enumerate(use):
        link=Path('tmp/subframes')/f'{i:04}.png'
        assert link.is_file() and link.samefile(Path('assets/subs')/name)
    report.update(captions=len(rows),caption_frames=sum(name!='none.png' for name in use))
    (Q/'audio.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('PASS:', report['samples'], 'samples per channel,', report['frames'],'picture frames')
if __name__=='__main__':
    run('dubbing/edit.py')
    run('dubbing/cues.py')
    run('dubbing/verify.py')
    run('scripts/captions.py')
    bridges=generate()
    print(bridges)
    run('scripts/mix.py')
    audit(bridges)
