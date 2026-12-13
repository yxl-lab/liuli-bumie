"""Conform selected 24 kHz mono takes and 24 fps titles to the film."""
import argparse, csv
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, lfilter, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d

HERE = Path(__file__).resolve().parent
SR = 48000
FPS = 24


def stamp(t):
    s, ms = divmod(round(t * 1000), 1000)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def clean(text):
    return ''.join(c for c in text if c.isalnum())


def smooth_edges(a, fade_in=.004, fade_out=.018):
    i, j = round(SR * fade_in), round(SR * fade_out)
    a[:i] *= np.sin(np.linspace(0, np.pi/2, i)) ** 2
    a[-j:] *= np.cos(np.linspace(0, np.pi/2, j)) ** 2
    return a


def loudness(a):
    # BS.1770 K-weighting at 48 kHz with 400 ms windows.
    y = lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],
                [1.,-1.69065929318241,.73248077421585], a)
    y = lfilter([1.,-2.,1.], [1.,-1.99004745483398,.99007225036621], y)
    e = np.array([np.mean(y[i:i+19200]**2) for i in range(0, len(y)-19199, 4800)])
    e = e[e > 1.17e-7]
    return -.691 + 10*np.log10(e[e > e.mean()*.1].mean())


def voice(row, raw, rate=24000):
    end = round(rate*float(row['tail'])) if row.get('tail') else len(raw)
    raw = raw[round(rate*float(row['head'])):end]
    x = resample_poly(raw.astype('f8'), SR, rate)
    # The automation points are in absolute seconds within each take.
    if row['levels']:
        points = [tuple(map(float, p.split('/'))) for p in row['levels'].split(',')]
        x *= np.power(10., np.interp(np.arange(len(x))/SR, *zip(*points))/20.)
    # Changes are listed in unedited source time. Only silence or
    # unwanted inhalations are cut, with separate fades on each side.
    if row['cuts']:
        parts = [tuple(map(float, c.split('/'))) for c in row['cuts'].split(',')]
        for a,b in reversed(parts):
            i, j = round(a*SR), round(b*SR)
            assert 0<i<j<len(x)
            x = np.r_[smooth_edges(x[:i].copy(),.001,.015),
                      smooth_edges(x[j:].copy(),.012,.001)]
    smooth_edges(x)
    x = sosfiltfilt(butter(2,70,btype='highpass',fs=SR,output='sos'),x)
    x *= 10**((-20.+float(row['gain'])-loudness(x))/20.)
    # Ease only the stronger sibilants in the close voice. No pitch,
    # pace or reverb processing here. Room ambience lives in the mix.
    high = sosfiltfilt(butter(2,5200,btype='highpass',fs=SR,output='sos'),x)
    env = np.sqrt(np.maximum(0, uniform_filter1d(high*high,size=1040)))
    x -= high*np.clip((env-.014)*6.,0,.24)
    peak = maximum_filter1d(abs(x),size=1921)
    x *= uniform_filter1d(np.minimum(1., .66/np.maximum(peak,.00001)),size=961)
    return x


def live_take(path, row):
    sr,a = wavfile.read(path)
    if sr<16000 or sr>192000 or a.ndim not in (1,2):
        raise ValueError(f'{path}: expected PCM or floating point WAV, 16 to 192 kHz')
    if a.dtype.kind=='i': a=a.astype(float)/(1<<(8*a.dtype.itemsize-1))
    elif a.dtype.kind=='u': a=(a.astype(float)-128.)/128.
    if a.ndim==2:
        if a.shape[1]>2: raise ValueError('Supply mono or stereo WAV.')
        a=a.mean(axis=1)
    if len(a)<sr or not np.all(np.isfinite(a)) or np.max(np.abs(a))<0.001:
        raise ValueError(f'{path}: input is too short or silent')
    # Keep the performer’s timing. Each file already starts at the written cue.
    use=row.copy()
    use.update(head='0',tail='',cuts='',levels='')
    return voice(use,a,sr)


def conform(table, takes, target, live=None, splits=None):
    rows = list(csv.DictReader(table.open(encoding='utf-8'),delimiter='\t'))
    if live is not None:
        if not any((live/(row['cue']+'.wav')).is_file() for row in rows):
            raise ValueError('No recorded lines found in '+str(live))
        if target.resolve()==HERE:
            raise ValueError('Use --output with a separate directory to protect the released narration.')
        timings = {r['cue']:float(r['out_s'])-float(r['in_s'])
                   for r in csv.DictReader((HERE/'timeline.tsv').open(),delimiter='\t')}
        adjustments = {r['cue']:r['breaks'] for r in csv.DictReader(splits.open(),delimiter='\t')} if splits else {}
    track = np.zeros(150*SR)
    timeline = ['cue\tin_s\tout_s\tLUFS\tpeak_dBFS\ttext']
    captions, last = [], 0
    for row in rows:
        cue = row['cue']
        if live and (live/(cue+'.wav')).is_file():
            x=live_take(live/(cue+'.wav'),row)
            if cue in adjustments: row['breaks']=adjustments[cue]
            elif row['breaks']:
                row['breaks']=','.join(str(float(z)*(len(x)/SR)/timings[cue]) for z in row['breaks'].split(','))
            print('Using new recording',cue,flush=True)
        else:
            sr,a = wavfile.read(takes/(cue+'.wav'))
            assert sr==24000 and a.ndim==1 and a.dtype==np.float32
            x = voice(row,a)
        t = float(row['start'])
        end = t+len(x)/SR
        assert end<=float(row['deadline'])+1.e-5, (cue,end,row['deadline'])
        ix = round(t*SR)
        track[ix:ix+len(x)] = x
        info = f"{cue}\t{t:.3f}\t{end:.3f}\t{loudness(x):.2f}\t{20*np.log10(abs(x).max()):.2f}\t{row['text']}"
        print(info)
        timeline.append(info)
        parts = row['captions'].split('|')
        points = [t-2/FPS]+[t+float(z) for z in row['breaks'].split(',') if z]+[end+6/FPS]
        points = [round(FPS*v)/FPS for v in points]
        assert len(parts)+1==len(points) and clean(row['text'])==clean(''.join(parts)),row
        for p,a,b in zip(parts,points[:-1],points[1:],strict=True):
            assert a>=last and b-a>=1.0 and len(p)<=17 and b<=150,(cue,a,b,p)
            captions.append(f"{len(captions)+1}\n{stamp(a)} --> {stamp(b)}\n{p}\n")
            last=b
    target.mkdir(parents=True,exist_ok=True)
    wavfile.write(target/'narration.wav',SR,np.rint(track*32767).astype('<i2'))
    (target/'timeline.tsv').write_text('\n'.join(timeline)+'\n',encoding='utf-8')
    (target/'narration.srt').write_text('\n'.join(captions),encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--takes',type=Path,default=HERE/'takes')
    p.add_argument('--table',type=Path,default=HERE/'lines.tsv')
    p.add_argument('--output',type=Path,default=HERE)
    p.add_argument('--live',type=Path,help='Replace matching cues with newly recorded WAV files')
    p.add_argument('--splits',type=Path,help='Optional TSV cue and breaks columns for replacement captions')
    args=p.parse_args()
    conform(args.table,args.takes,args.output,args.live,args.splits)
