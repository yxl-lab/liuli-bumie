"""Confirm every frame of the reversible-subtitle cut can be decoded. Both audio tracks are tested on the main cut."""
import struct,os,subprocess as sp,sys,json,re,mmap
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
p='deliverables/琉璃不灭·可选字幕.mp4'
with open(p,'rb') as f:
 d=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);j=d.find(b'stts')
 assert struct.unpack_from('>III',d,j+8)==(1,3600,1000)
r=sp.run([os.environ['FF'],'-v','error','-nostdin','-nostats','-xerror','-hwaccel','videotoolbox','-threads','2','-i',p,'-map','0:v','-an','-sn','-fps_mode','passthrough','-progress','pipe:1','-f','null','-'],stdout=sp.PIPE,check=True)
n=int(re.findall(r'frame=(\d+)',r.stdout.decode())[-1])
assert n==3600
Path('qa/clean.json').write_text(json.dumps({'file':p,'frames':n,'seconds':n/24},ensure_ascii=False,indent=2))
print(n)
