"""Verify the actual Chinese glyphs in the 4K picture independently of player settings."""
import json,os,sys,subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
os.chdir(Path(__file__).resolve().parent.parent)
short=len(sys.argv)>1
p='previews/开篇.mp4' if short else 'deliverables/琉璃不灭.mp4'
num=840 if short else 3600
rows=json.loads(Path('assets/subs/cues.json').read_text())
rows=[r for r in rows if r['start']<num]
assert len(rows)==(5 if short else 17)
assert all(0<=r['start']<r['end']<=num for r in rows)
idx=np.full(num,-1,'i');masks=[];images=[]
for j,r in enumerate(rows):
    idx[r['start']:r['end']]=j
    ink=np.asarray(Image.open('assets/subs/'+r['file']).convert('RGBA').resize((480,46),Image.Resampling.BOX))
    masks.append(((ink[:,:,0]>218)&(ink[:,:,3]>250),(ink[:,:,0]<48)&(ink[:,:,3]>170)))
ff=os.environ['FF']
cmd=[ff,'-v','error','-nostdin','-xerror','-hwaccel','videotoolbox','-i',p,'-an','-sn','-filter_threads','2','-vf','crop=1920:184:960:1836,scale=480:46:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-']
r=sp.Popen(cmd,stdout=sp.PIPE)
diff=np.zeros(num);seen=[]
def score(a,j):
    inner,border=masks[j]
    return float(a[inner].mean()-a[border].mean())
allcaps=Image.new('RGB',(960,62*((len(rows)+1)//2)),(15,22,25))
for i,j in enumerate(idx):
    data=r.stdout.read(480*46)
    assert len(data)==480*46,(i,len(data))
    a=np.frombuffer(data,'u1').reshape(46,480)
    if j>=0:
       diff[i]=score(a,j)
       if (rows[j]['start']+rows[j]['end'])//2==i:
          allcaps.paste(Image.fromarray(a),(j%2*480,62*(j//2)+8))
    elif i>0 and i<num-1 and (idx[i-1]>=0 or idx[i+1]>=0):
       diff[i]=score(a,max(idx[i-1],idx[i+1]))
assert r.stdout.read()==b'' and r.wait()==0
name='qa/subset' if short else 'qa/captions'
allcaps.save(name+'.jpg',quality=96)
control=float(np.max(diff[idx==-1]));minimum=float(np.min(diff[idx>=0]))
valid=[int(r['end']-r['start']) for r in rows]
res=dict(video=p,frames=num,subtitled=int(sum(valid)),items=len(rows),min_inner_minus_border=minimum,max_adjacent_control=control,per_line=[dict(text=row['text'],frames=count,min_score=round(float(diff[idx==j].min()),2)) for j,(row,count) in enumerate(zip(rows,valid))])
print('frames',num,'with text',sum(valid),'lines',len(rows),'min difference',minimum,'maximum uncovered',control)
Path(name+'.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
assert minimum>110 and control<60
if not short:assert sum(valid)==1057 and int((idx>=0).sum())==1057
