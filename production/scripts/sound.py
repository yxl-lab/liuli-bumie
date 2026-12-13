"""Liuli | all-original 48 kHz sound design. No recordings, sample packs or network.
Source material generator and modal synthesis library. Run sound7.py for this edition.
All times are absolute seconds relative to the first frame. Seeded offline synthesis.
"""
import os, sys, subprocess, re, json, time
from pathlib import Path
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
from scipy import signal as sig, ndimage as ndi
from scipy.io.wavfile import write
root=Path(__file__).resolve().parents[1]
os.chdir(root)
for folder in ('assets','qa'): Path(folder).mkdir(exist_ok=True)
if '--stems' in sys.argv:Path('assets/stems').mkdir(exist_ok=True)
ff=os.getenv('FF')
if not ff:
    import imageio_ffmpeg
    ff=imageio_ffmpeg.get_ffmpeg_exe()
start=time.monotonic()
SR=48000; length=115; N=SR*length; twopi=2*np.pi
rng=np.random.default_rng(14121431); U=rng.uniform
def reset(seconds,seed):
    global rng,U,length,N,mix,bus
    rng=np.random.default_rng(seed)
    U=rng.uniform
    length=seconds
    N=round(length*SR)
    mix=np.zeros((N,2),'f')
    bus=np.zeros_like(mix)
def gain(d): return 10**(d/20)
def db(x):return 20*np.log10(np.maximum(np.abs(x),1e-9))
def rms(x):return np.sqrt(np.mean(x*x,dtype='d'))
def frames(d):return round(d*SR)
def clock(d):return np.arange(frames(d))/SR
def filt(x,lo=0,hi=0,n=2):
    if not lo and not hi:return x
    freq=(lo,hi) if lo and hi else lo or hi
    mode='bandpass' if lo and hi else 'highpass' if lo else 'lowpass'
    return sig.sosfilt(sig.butter(n,freq,mode,fs=SR,output='sos'),x,axis=0).astype('f')
def noisy(d,lo,hi,n=2):
    v=filt(rng.standard_normal(frames(d),dtype=np.float32),lo,hi,n)
    return v/max(1e-8,rms(v))
def lane(t,*p):
    a,b=zip(*p)
    return np.interp(t,a,b)
def swell(d,step=.35,amp=.24):
    t=np.arange(0,d+step,step);x=U(1-amp,1+amp,len(t))
    return np.interp(clock(d),t,x).astype('f')
def out(b,x,pan=0,lev=0,peak=True):
    # centred sound is retained in mono, dry channel gains are equal power
    a=frames(b); z=min(len(x),N-a)
    if z<=0 or a<0:return
    x=x[:z].astype('f')
    if peak:x=x/max(np.max(np.abs(x)),1e-8)
    p=pan[:z] if isinstance(pan,np.ndarray) else pan
    x=x*gain(lev)
    bus[a:a+z,0]+=x*np.sqrt(.5-.5*p)
    bus[a:a+z,1]+=x*np.sqrt(.5+.5*p)
def bed(lo,hi,curve,pan=0,width=.48,mod=.22,speed=.42,n=2):
    # curve controls the RMS in each layer, dB. Stereo diffuse field plus direct source.
    a=curve[0][0]; d=curve[-1][0]-a; t=clock(d)+a
    env=gain(lane(t,*curve)).astype('f')*swell(d,speed,mod)*swell(d,speed*.36,mod*.31)
    env[:240]*=np.linspace(0,1,240);env[-240:]*=np.linspace(1,0,240)
    if isinstance(pan,list):pan=lane(t,*pan).astype('f')
    if 80>a>=23:
        # Give the daytime air a lull on the reveal and draw it back as we approach
        # the crown. Reduce wind hiss so the distant layer remains audible.
        env*=gain(lane(t,(23,-1),(37,-2),(43,-3),(49,-4),(58,-9),(64,-6),
                       (72,-4),(78,-5),(84,-5),(93,-7),(105,-8),(115,-9))-(1 if lo>330 else 0))
    out(a,noisy(d,lo,hi,n)*env*np.sqrt(1-width*width),pan,0,False)
    for side in (-1,1):
        out(a,noisy(d,lo,hi,n)*env*(width*.7071),side,0,False)
def event(a,d,lo,hi,lev,p=0,rise=.04,fall=.20,grain=0):
    t=clock(d)
    x=noisy(d,lo,hi)*(1-np.exp(-t/max(.00005,rise)))*np.exp(-t/fall)
    if grain:x*=swell(d,.011,grain)
    x[-min(len(x),144):]*=np.linspace(1,0,min(len(x),144))
    out(a,x,p,lev)
def reson(a,d,hz,partials,lev,p=0,att=.002,detune=.001,damp=1):
    t=clock(d);v=np.zeros(len(t))
    for mul,power,life in partials:
        freq=mul*hz*(1+U(-detune,detune)); tau=life*damp
        if freq>17200:continue
        count=min(len(t),frames(tau*8))
        u=t[:count]
        v[:count]+=power*np.sin(twopi*freq*u+U(-1.3,1.3))*np.exp(-u/tau)
    v*=1-np.exp(-t/att)
    n=min(len(v),9000,frames(d*.16)); v[-n:]*=np.linspace(1,0,n)**2
    out(a,v,p,lev)
def finish(name,st,en,rt,room,wet,hi,early):
    # White-noise impulse, split into lower/upper decay bands. Early returns precede
    # the diffuse field. Each channel receives part of the opposite direct sound.
    s=frames(st); e=frames(en); direct=bus[s:e]
    wetbus=np.zeros_like(direct)
    for ch in (0,1):
        t=clock(rt+room)
        ir=rng.standard_normal(len(t),dtype=np.float32)
        near=np.maximum(0,t-room)
        pulse=(1-np.exp(-near/.012))*np.exp(-near*6.9/rt)
        ir=filt(ir*pulse,100,hi*.35,1)+.9*filt(ir*pulse*np.exp(-near*5/rt),hi*.35,hi,2)
        ir/=np.linalg.norm(ir)
        for delay,level in early:
            ir[frames(delay*U(.95,1.05))]+=level*U(.85,1.1)
        src=.72*direct[:,ch]+.36*direct[:,1-ch]
        wetbus[:,ch]=sig.oaconvolve(src,ir,mode='full')[:len(src)]
    direct+=filt(wetbus,65,hi,2)*gain(wet)
    if name=='02_kiln':direct*=gain(-2.2)
    if name=='07_quay':direct*=gain(-2.5)
    if '--stems' in sys.argv:write('assets/stems/'+name+'.wav',SR,bus)
    print(name,'peak %+.1f RMS %+.1f dBFS'%(db(abs(direct).max()),db(rms(direct))),flush=True)
    mix[s:e]+=direct
    bus.fill(0)

# Inharmonic mode tables: (frequency ratio, relative pressure, decay in seconds).
# A faint second mode next to the dominant produces an irregular beating tail.
POT=[(.58,.2,.019),(1,.8,.080),(1.009,.26,.063),(1.57,.68,.051),(2.21,.18,.033),(2.73,.26,.041),(3.66,.12,.018),(4.17,.11,.014)]
WOOD=[(1,1,.054),(1.75,.51,.035),(2.28,.26,.041),(3.1,.49,.030),(4.65,.21,.020),(8,.07,.013)]
GLASS=[(1,.7,.59),(1.0029,.33,.74),(2.64,.31,.39),(4.11,.19,.28),(5.58,.08,.21)]
def hit(a,hz,p,lev,mode=WOOD,soft=1):
    reson(a,.65,hz,mode,lev,p,.001*soft)
    event(a,.065,320,6900/soft,lev-4,p,.0004,.0036*soft)
    event(a+.006,.108,105,880,lev-10,p,.0017,.019)
def chime(a,hz,p,lev,sustain=1,far=.2):
    p2=p*.74
    lev-=1.3
    m=[(.484,.21,.57),(1,.94,1.05),(1.0035,.31,1.23),(1.225,.32,.57),
       (1.529,.18,.49),(2.036,.42,.64),(2.051,.19,.48),(2.62,.13,.34),
       (3.07,.15,.30),(4.19,.105,.15),(5.32,.08,.12),(6.75,.04,.07)]
    reson(a,5.3*sustain,hz,[(r,v/(1+far*r*.36),l) for r,v,l in m],lev,p,.0014+.005*far,.0018,sustain)
    event(a,.049,hz*.7,min(14700,hz*4.5),lev-8-7*far,p,.0006,.006)
    if far<.6:
        reson(a+.019,1.25,hz*1.004,m[:6],lev-12,p2,.008,.0007,.39*sustain)
def bronze(a,f,p,lev,life):
    # Widely-spaced modes; retain the slower audible hum after the strike.
    m=[(.503,.49,2.7),(.507,.19,2.9),(1,1,2.39),(1.006,.60,2.21),
       (1.238,.26,1.61),(1.522,.22,1.79),(1.983,.36,1.38),(2.002,.32,1.42),
       (2.72,.16,.96),(3.043,.23,.85),(4.124,.10,.61),(4.88,.07,.47),(6.52,.05,.35)]
    reson(a,life*10,f,m,lev+.8,p,.032,.0009,life)
    reson(a+.124,life*8.5,f*.9994,m[:8],lev-8,-p,.085,.0007,.84*life)
    event(a,.49,80,650,lev-6,p,.009,.07)
def texture(a,d,freqs,lev,p,shimmer=.0008):
    # Breath-like free swell made from beating partials, no external score.
    t=clock(d); win=np.sin(t*np.pi/d)**1.5; z=np.zeros_like(t)
    for k,hz in enumerate(freqs):
        u=twopi*hz*(t+shimmer*np.sin(2.17*t+U(0,3.0)))
        z+=np.sin(u+U(0,3.0))*(1+.13*np.cos((.7+.1*k)*t))/(1+.4*k)
    out(a,z*win,p,lev)

def rub(a,d,p,v,lo=700):
    n=frames(d);t=clock(d)
    body=noisy(d,lo,2900)+.22*noisy(d,3650,8100)
    body*=swell(d,.023,.72)*swell(d,.057,.42)
    out(a,body*np.sin(np.pi*t/d)**1.8,p,v)

def trill(a,shape,p,vol):
    t=clock(shape[-1][0])
    freq=lane(t,*shape)*(1+.0032*np.sin(161*t))
    phase=twopi*np.cumsum(freq)/SR
    y=(np.sin(phase)+.18*np.sin(phase*2.01)+.049*np.sin(phase*3.02))
    y*=np.sin(np.pi*t/shape[-1][0])**1.15*swell(shape[-1][0],.034,.08)
    out(a,y,p,vol)

def original(dest):
    global mix,bus
    reset(115,14121431)
    start=time.monotonic()
    # 01 | A long quiet interior with diffused footsteps and a glass-like harmonic.
    bed(47,176,[(0,-78),(1.9,-36),(5,-36),(9,-39),(14,-44),(17,-80)],width=.39,mod=.12)
    bed(240,1190,[(0,-81),(2,-47),(6,-45),(10,-47),(15,-81)],width=.75,mod=.14)
    bed(1100,6400,[(0,-80),(1.8,-56),(7,-57),(13,-77)],width=.84,mod=.13)
    for a,p,vol in [(1.88,-.54,-27),(2.58,-.43,-29),(3.34,-.29,-31),(4.18,-.11,-35)]:
        event(a,.17,54,162,vol,p,.009,.039)
        event(a+.043,.134,540,3200,vol-11,p,.004,.022)
        event(a+.146,.23,820,3400,vol-16,p,.045,.046,.4)
    texture(.32,13.2,(98,147.1,196.12,293.66,391.65),-31,.14,.00036)
    texture(1.4,11.5,(293.66,294.45,440.2,734),-36,-.27)
    reson(6.57,4.15,880,GLASS,-33,.40,.023)
    reson(9.82,5.4,1174.66,GLASS,-36,-.19,.082,.0006,1.57)
    texture(8.15,8.3,(146.8,220.05,293.75,440.13,586.72),-27,-.04)
    event(10.8,5.9,250,3200,-29,.26,1.82,1.62,.11)
    finish('01_gallery',0,19,2.14,.023,-7.4,7100,[(.012,.38),(.023,-.22),(.038,.24)])

    # 02 | Moving layers of furnace turbulence, reed embers and short snaps.
    pan=[(9,.15),(15,0),(18,-.14),(22,-.63),(28,-.78),(31,-.74),(36,-.58)]
    bed(34,96,[(8.5,-92),(11,-49),(13.5,-32),(15.3,-21),(17.4,-26),(21,-32),(25,-34),(30,-36),(34,-41),(36,-86)],pan,.19,.48,.63,3)
    bed(97,365,[(10,-80),(13.1,-40),(15.14,-24),(17.65,-28),(21.9,-33),(24,-36),(31,-42),(35,-73)],pan,.39,.55,.38,2)
    bed(365,1640,[(10,-84),(13,-44),(15.55,-30),(18,-33),(22,-39),(28,-44),(34.3,-50),(35.5,-86)],pan,.5,.41,.24)
    bed(1450,8500,[(11,-85),(14,-47),(15.31,-40),(17.64,-43),(22.3,-48),(30,-52),(34.1,-54),(35.4,-85)],pan,.51,.44,.12)
    for i in range(580):
        a=U(12.0,35); emp=lane(a,(12,-47),(14.8,-17),(17,-20),(20,-26),(24,-32),(32.6,-37),(35,-69))
        rare=rng.random()**3.7
        vol=emp-19+rare*19
        p=np.clip(lane(a,*pan)+U(-.65,.65)*lane(a,(12,.35),(15,1),(24,.39),(35,.18)),-.91,.92)
        f=U(840,4900)
        event(a,U(.012,.056),f*.52,min(15400,f*U(1.7,3.4)),vol,p,.00017,U(.0008,.0095))
        if rare>.56:
            event(a+.001,.091,105,U(480,1450),vol+U(-3.,4.),p,.0003,U(.006,.019))
            for k in range(rng.integers(1,6)):
                event(a+U(.007,.125),.029,1210,12200,vol-U(6,17),p,.00018,.0045)
    for a in [14.89,15.27,16.51,18.91,21.42,25.91]:
        event(a,.8,65,480,-14-1.3*(a-14.8),lane(a,*pan),.008,.128,.6)
    finish('02_kiln',8,38,.68,.011,-10.2,4400,[(.008,.31),(.015,.19),(.023,-.32)])

    # 03 | Slightly delayed reflections place ceramics on the board, then in the portal.
    bed(150,780,[(16,-79),(21,-42),(27,-41),(33,-42),(36,-74)],.12,.68)
    for a,p,v in [(20.52,.59,-29),(20.91,.53,-26),(22.8,.38,-24),(23.25,.29,-26)]:
        hit(a,U(225,319),p,v)
        event(a+.031,.33,310,2540,v-8,p,.021,.079,.6)
    for a,h,p,v in [(23.94,1130,.45,-29),(24.13,1124,.45,-33),(25.61,783,.19,-27),(25.77,785,.18,-32)]:
        hit(a,h,p,v,POT)
    for a,d,p,v in [(26.23,.61,.59,-30),(27.32,.67,-.31,-29),(28.09,.54,.24,-32),
                    (28.52,.66,.03,-26),(29.43,.65,-.12,-27),(30.82,.52,-.23,-32),
                    (31.85,.83,.08,-28),(32.83,.48,.24,-29),(33.73,1.56,.32,-21),(35,.77,-.21,-27)]:
        rub(a,d,p,v,360)
    hit(28.68,520,-.13,-23,POT,1.48)
    # Contact on the board is released at 28.8 s. A short abrasive transient + resonance.
    rub(28.73,.31,.03,-22,940)
    for i in range(25):
        a=U(28.78,28.99)
        event(a,.028,U(450,1100),4520,U(-42,-30),U(-.17,.11),.0007,.0045)
    hit(28.93,137,-.06,-17,WOOD,1.6)
    reson(28.956,.90,652,POT,-22,.10,.002,.001,1.8)
    event(29.03,.37,63,220,-24,.02,.018,.065)
    texture(28.74,7.10,(147,220.12,294.03,440,882),-33,.03)
    event(33.79,1.94,66,349,-21,.15,.57,.48)
    finish('03_touch',16,37.5,.71,.012,-11,5800,[(.006,.46),(.024,-.37)])

    # 04 | Ambient construction, grating against fired clay, seating and release.
    for a,v,p in [(35.4,-24,.7),(35.95,-28,.72),(36.65,-26,.61),(40.56,-23,-.46),
                  (41.04,-25,-.57),(42.83,-30,-.76),(43.31,-32,-.77)]:
        hit(a,U(138,195),p,v,WOOD,1.76)
        hit(a+.039,U(290,340),p*.84,v-8,WOOD,1.63)
    rub(36.84,.45,-.2,-29,580)
    rub(37.42,1.38,.0,-20,370)
    for i in range(59):
        a=U(37.9,38.84);p=U(-.18,.18)
        event(a,.032,U(250,700),3200,U(-42,-29),p,.0004,.005)
    hit(38.21,440,-.1,-25,POT,1.4)
    hit(38.845,157,0,-12,WOOD,2.1)
    hit(38.869,655,.025,-17,POT,1.6)
    hit(38.958,344,-.06,-24,POT,1.7)
    event(38.848,.35,72,190,-16,0,.0023,.042)
    rub(39.18,.60,.19,-23,510)
    rub(40.32,.71,-.4,-27,230)
    event(40.15,2.16,40,190,-22,-.39,.52,.42)
    # Rope / timber creak while passing out of the frame.
    for a,h in [(36.41,362),(40.43,287)]:
        for k in range(13):
            hit(a+.013*k+.0016*k*k,h*(1+.047*np.sin(k*.65)),-.47,-34+.55*k,WOOD,1.4)
    finish('04_portal',35,48,1.15,.022,-8,5400,[(.016,.35),(.042,-.28),(.073,.19)])

    # 05 | High garden air; real scale by changing wind spectra, not arbitrary gain jumps.
    bed(42,194,[(32,-86),(35,-40),(41,-32),(49,-29),(58,-32),(64,-31),(72,-29),(79,-30),(86,-29),(93,-32),(101,-36),(106,-44),(114,-90)],0,.39,.44,1.46,2)
    bed(173,557,[(32,-84),(36,-41),(45,-37),(51,-33),(56,-37),(66,-33),(78,-34),(83,-33),(92,-39),(102,-42),(110,-84)],.04,.77,.45,.83)
    bed(370,1580,[(32,-82),(36,-46),(43,-39),(47,-37),(58,-42),(69,-39),(79,-37),(89,-42),(98,-44),(105,-56),(109,-82)],-.17,.85,.49,.65)
    bed(1750,7200,[(23,-85),(29,-54),(36,-51),(45,-48),(60,-53),(70,-49),(77,-46),(88,-49),(100,-54),(107,-84)],0,.90,.5,.43)
    for a,p,v,h in [(26.1,.80,-44,2210),(43.72,.65,-36,2280),(48.84,-.65,-38,2990),
                    (51.3,.81,-39,2240),(61.42,-.58,-41,1970),(68.72,.61,-42,2120),(70.49,.43,-43,2130)]:
        trill(a,[(0,h*.77),(.059,h),(.12,h*1.18),(.21,h*.81)],p,v)
        trill(a+.24,[(0,h),(.034,h*1.19),(.08,h*1.04),(.15,.96*h)],p-.03,v-2)
        if a>30:
            trill(a+.49,[(0,.91*h),(.041,h*1.12),(.137,h*.82),(.25,h*.59)],p,v-4)
    # Remote courtyard voices without phonemes. Narrow moving resonances and breath.
    for a in [44.24,48.72,52.32,62.2,69.37,89.77,94.38,97.95]:
        p=U(-.85,.85);h=U(100,191)
        for word in range(8):
            d=U(.14,.41); t=clock(d)
            pitch=h*(1+.034*np.sin(17*t)+U(-.12,.12)+U(-.13,.16)*t/d)
            ph=twopi*np.cumsum(pitch)/SR
            y=sum(np.sin(i*ph)*np.exp(-.52*i) for i in range(1,12))
            v=filt(y,U(210,361),U(490,822),1)+.037*noisy(d,317,1130)
            out(a,v*np.sin(np.pi*t/d)**1.6,p,U(-49,-41))
            a+=.81*d
    finish('05_wind',22,115,1.61,.045,-13,3100,[(.047,.33),(.12,-.19)])

    # 06 | One bronze motif repeated at different apparent distances, and light eave bells.
    for a,h,p,v,k in [(53.82,146.83,-.26,-20,1.32),(75.54,196.,.17,-27,1.08),
                      (89.67,146.83,.27,-22,1.35),(101.23,110,-.12,-22,1.31)]:
        bronze(a,h,p,v,k)
    for a,h,p,v,life,far in [
        (41.86,1174.7,.46,-28,.70,.55),(42.15,1321,.48,-36,.79,.44),
        (45.81,881,-.53,-21,1.24,.12),(46.11,878,-.56,-27,1.04,.03),(46.61,1324,.12,-29,.74,.36),
        (49.76,1175,.38,-26,.96,.2),(50.17,1178,.35,-34,.8,.48),
        (55.84,788,-.6,-33,.93,.95),(58.76,879,.49,-31,1.02,.85),
        (64.47,1323,-.36,-34,.96,.91),(64.70,1323,-.34,-39,.75,.89),
        (69.45,1174,.32,-24,1.41,.19),(70.22,876,.04,-21,1.43,.14),
        (72.82,979,-.21,-23,1.36,.21),(73.28,1324,.45,-27,.85,.28),
        (74.54,1178,.62,-29,.86,.32),(74.79,1182,.55,-30,.87,.11),
        (76.94,1470,-.72,-25,.97,.10),(77.48,1471,-.63,-33,.84,.14),
        (79.26,883,.28,-22,1.14,.16),(79.86,1175,.69,-30,.96,.28),
        (81.23,1320,-.29,-25,.92,.36),(81.61,1319,-.21,-31,.85,.35),
        (84.27,1173,.57,-27,.97,.58),(84.42,1469,-.31,-33,.73,.68),
        (87.09,982,-.55,-28,.92,.63),(90.57,877,.36,-32,.84,.88),
        (95.42,1174,-.47,-34,.78,.92),(96.20,1324,.14,-36,.74,.95),
        (100.13,885,.49,-34,.93,.92),(102.94,1175,-.45,-32,1,.85)]:
        chime(a,h,p,v,life,far)
    # A very quiet tonal halo carried across the long camera moves.
    for a,d,h,p,v in [
        (39,15,(98,146.76,196.1,391.6),.16,-31),
        (47.65,17.6,(146.82,219.85,293.71,440.1,587.11),-.16,-26),
        (50.4,15.82,(220.13,293.67,440.6,587.70),.41,-32),
        (58,17,(110.05,164.85,220,330.01),.20,-31),
        (68.4,16.9,(97.98,146.78,196.11,294.02),-.36,-30),
        (72.1,19,(146.70,196.07,293.86,391.75,588.21),.32,-31),
        (81.4,19.4,(73.41,146.83,220,293.7,440.1),-.15,-26),
        (86,17.6,(196.17,293.76,391.61,586.29),.44,-31),
        (94.26,15,(97.95,146.84,196.08,293.7),.15,-29),
        (100.16,13.7,(146.83,220.04,293.75,440.35),-.25,-30),
        (103.7,10.7,(293.67,294.12,441,587.34),.2,-34)]:
        texture(a,d,h,v+.8,p,.00042)
    reson(106.81,7.2,880,GLASS,-28,.23,.031,.0005,1.95)
    reson(108.26,6.31,587.33,GLASS,-31,-.30,.035,.0006,1.9)
    finish('06_bronze',38,115,3.71,.057,-5.1,5700,[(.03,.21),(.070,-.11),(.144,.23)])

    # 07 | Water lapping against the south quay and an understated contemporary soundscape.
    bed(135,918,[(78,-90),(86,-51),(93,-39),(99,-35),(105,-40),(111,-43),(114.75,-85)],-.22,.78,.43,.57)
    bed(920,6400,[(81,-90),(89,-48),(96,-42),(100,-43),(105,-47),(110,-48),(114.6,-90)],-.17,.92,.68,.33)
    for a in [87.4,89.3,92.85,94.31,96.72,97.24,98.65,100.04,101.52,103.16,106.2,109.1,111.43]:
        p=U(-.85,.52);volume=-32 if a<91 or a>105 else -27
        event(a,1.25,405,4210,volume,p,.14,.21,.67)
        event(a+.127,.84,65,292,volume-3,p,.08,.21,.39)
        for i in range(31):
            b=a+U(.06,.68); h=U(350,2300);d=U(.018,.057);t=clock(d)
            phase=h*t*(1+.29*t/d)
            y=np.sin(twopi*phase)*np.exp(-t*5.2/d)*(1-np.exp(-t/.0011))
            out(b,y,p+U(-.06,.06),volume+U(-19,-7))
    # Distant insect chorus envelopes. Kept behind the water.
    for i in range(28):
        a=U(84.6,109.3); h=U(3820,4990); p=U(-.8,.8)
        for j in range(rng.integers(3,6)):
            d=U(.029,.042);t=clock(d)
            v=np.sin(twopi*h*(t+.000035*np.sin(t*119)))*np.sin(np.pi*t/d)**1.8
            out(a+j*.05,v,p,U(-59,-52))
    bed(42,184,[(99,-86),(102,-40),(105,-35),(110,-35),(114.92,-78)],0,.53,.19,.69)
    bed(248,1050,[(99,-86),(104,-43),(106,-40),(111,-42),(114.61,-90)],.09,.70,.24,.64)
    bed(1090,6500,[(100,-85),(103.4,-53),(108,-50),(111,-56),(114.5,-90)],-.05,.85,.2,.34)
    for a,p in [(101.13,-.63),(106.32,.55)]:
        d=5.8;t=clock(d); pan=p*np.tanh(t-2.7)
        freq=103-5.1*np.tanh(t-2.7); phase=np.cumsum(freq)/SR*twopi
        y=.39*noisy(d,140,790)+.087*noisy(d,1300,4800)+np.sin(phase)+.54*np.sin(2*phase)
        out(a,y*(np.sin(t*np.pi/d)**2.2),pan,-32)
    finish('07_quay',77,115,1.06,.036,-12,5200,[(.04,.41),(.092,-.31)])

    # Master. Measure EBU R128 using the bundled FFmpeg, then set gain in 32 bit.
    mix=filt(mix,31,17800,2)
    mix[:frames(.62)]*=np.linspace(0,1,frames(.62))[:,None]**1.3
    mix[-frames(2.87):]*=np.sin(np.linspace(np.pi/2,0,frames(2.87)))[:,None]**1.9
    def meter(src):
        args=[ff,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-']
        q=subprocess.run(args,input=src.tobytes(),stderr=subprocess.PIPE,check=True)
        block=q.stderr.decode().split('Summary:')[-1]
        return {k:float(re.search(r'\b'+s+r':\s*([-0-9.]+)',block)[1]) for k,s in [('LUFS','I'),('LRA','LRA'),('dBTP','Peak')]}
    before=meter(mix)
    mix*=gain(-21.5-before['LUFS'])
    # Linked lookahead over 4 ms, smoothing in the gain domain. Extremely short transients
    # may run through this pass; a subsequent true peak measurement scales the whole output.
    amp=np.max(abs(mix),axis=1)
    limit=np.minimum(1.,gain(-2.25)/np.maximum(ndi.maximum_filter1d(amp,frames(.017)),1e-7))
    limit=ndi.uniform_filter1d(limit,frames(.008))
    mix*=limit[:,None]
    after=meter(mix)
    if after['dBTP']>-1.8:
        mix*=gain(-1.9-after['dBTP'])
        after=meter(mix)
    assert np.isfinite(mix).all() and np.max(np.abs(mix))<1
    pcm=np.rint(mix*32767 + (rng.random(mix.shape,dtype='f')-rng.random(mix.shape,dtype='f'))*.7).astype('<i2')
    write(dest,SR,pcm)
    stats=dict(rate=SR,channels=2,frames=N,duration=length,bits=16,meter_before=before,meter_out=after,
               max_gain_reduction_db=round(float(-db(limit.min())),3),
               limiting_seconds=round(float(np.sum(limit<.995)/SR),3),
               correlation=round(float(np.corrcoef(mix.T)[0,1]),3),
               peak_sample=int(np.max(np.abs(pcm))),
               synthesis_seconds=round(time.monotonic()-start,2))
    stats['rms_dbfs']={str(t):round(float(db(rms(mix[frames(t):frames(t+1)]))),1) for t in range(115)}
    Path('qa/sound7').mkdir(exist_ok=True,parents=True)
    Path('qa/sound7/original.json').write_text(json.dumps(stats,indent=2))
    print({k:v for k,v in stats.items() if k!='rms_dbfs'})

if __name__=='__main__':
    if len(sys.argv)<2:
        raise SystemExit('Usage: python3 scripts/sound7.py to build the 150 second edition.')
    original(sys.argv[1])
