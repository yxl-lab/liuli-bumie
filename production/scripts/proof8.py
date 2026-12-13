"""Render through the production renderer at sparse sample points, in batches."""
import os,subprocess as sp,sys,time,json
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
dest=Path('qa')/sys.argv[1];dest.mkdir(exist_ok=True)
w=int(sys.argv[2]);h=w*9//16
mode=sys.argv[3]; results={}
for k,ts in [(1,[62,209,270]),(2,[516,646,708,761,811]),(3,[852,898,942,984,1070,1230,1378,1684,1755,1920,1992,2059,2125,2221,2290,2384,2450,2545,2616,2740,2848,2940,3030,3120,3210,3312]),(5,[3240,3288,3350,3408,3488,3550])]:
    if mode=='first':ts=[x for x in ts if x<840]
    elif mode=='out':ts=[x for x in ts if 840<=x<3000]
    elif mode=='last':ts=[x for x in ts if 3000<=x<=int(sys.argv[4])]
    elif mode=='bench':ts={1:[65,66],2:[707,708,709],3:[933,934,1441,1745,1922,2186,2440,2800,2870,3118,3162],5:[3336,3337,3338]}[k]
    if not ts:continue
    start=time.monotonic()
    p=sp.Popen(['/usr/bin/time','-l','tmp/liuli',f'tmp/shot{k}.bin',str(w),str(h),str(min(ts)),str(max(ts)+1)],stdout=sp.PIPE,env={**os.environ,'LIULI_FRAMES':','.join(map(str,ts))})
    cells=[]
    for t in ts:
        buf=p.stdout.read(w*h*4)
        assert len(buf)==w*h*4,(p.poll(),len(buf))
        img=Image.frombytes('RGB',(w,h),buf,'raw','BGRX')
        img.save(dest/f'{t}.jpg',quality=94,subsampling=0)
        img=img.resize((384,216),Image.Resampling.LANCZOS)
        ImageDraw.Draw(img).text((7,5),str(t),fill='white',stroke_width=1,stroke_fill='black')
        cells.append(img)
    assert not p.stdout.read(1) and p.wait()==0
    results[k]=[len(ts),round(time.monotonic()-start,2)]
    sheet=Image.new('RGB',(1152,216*((len(cells)+2)//3)))
    for i,img in enumerate(cells):sheet.paste(img,((i%3)*384,(i//3)*216))
    sheet.save(dest/f'{mode}-{k}.jpg',quality=92)
    print(k,results[k],flush=True)
(dest/(mode+'.json')).write_text(json.dumps(results,indent=2))
