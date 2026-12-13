"""Build a common typographic overlay for Blender VSE and the screening print.
Each image is a 1920 x 184 strip inside the 3840 x 2160 film. N is zero based.
"""
import csv,os,sys,math,re,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def frames(s):
 h,m,sec=s.split(':')
 return round(24*(3600*int(h)+60*int(m)+float(sec.replace(',','.'))))
def layout():
    rows=[]
    for block in re.split(r'\n\s*\n',Path('dubbing/narration.srt').read_text().strip()):
        n,t,*lines=block.splitlines()
        a,b=map(frames,t.split(' --> '));text=''.join(lines)
        assert a>0 and a<b<=3600 and (not rows or a>=rows[-1]['end'])
        rows.append(dict(start=a,end=b,text=text,file='cn%02d.png'%int(n)))
    return rows
out=Path('assets/subs')
def render(rows):
    out.mkdir(exist_ok=True,parents=True)
    w,h=1920,184
    font=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',82,index=1)
    for row in rows:
        text=row['text'];stroke=4
        a=Image.new('RGBA',(w,h));d=ImageDraw.Draw(a)
        lengths=[font.getlength(c) for c in text]
        width=sum(lengths)+3.4*(len(text)-1)
        assert width<1790
        x=(w-width)*.5
        for ch,advance in zip(text,lengths):
            d.text((round(x),90),ch,font=font,fill=(255,250,236,255),anchor='lm',stroke_width=stroke,stroke_fill=(7,12,14,226))
            x+=advance+3.4
        mask=Image.new('L',(w,h))
        mask.paste(a.getchannel('A'),(0,4));bb=a.getbbox()
        assert bb and bb[1]>10 and bb[3]<176,(text,bb)
        rgb=Image.new('RGBA',a.size,(4,7,10,255))
        rgb.putalpha(mask.filter(ImageFilter.GaussianBlur(7.2)))
        Image.alpha_composite(rgb,a).save(out/row['file'])
    Image.new('RGBA',(w,h)).save(out/'none.png')
    (out/'cues.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
def sequence(rows):
    # A temporary image sequence uses symlinks to avoid duplicating pixels.
    seq=Path('tmp/subframes');seq.mkdir(exist_ok=True,parents=True)
    use=['none.png']*3600
    for row in rows:use[row['start']:row['end']]=[row['file']]*(row['end']-row['start'])
    for i,file in enumerate(use):
        p=seq/('%04d.png'%i)
        if p.is_symlink():p.unlink()
        p.symlink_to('../../assets/subs/'+file)
if __name__=='__main__':
    rows=layout()
    if '--existing' not in sys.argv:render(rows)
    sequence(rows)
    print('captions',len(rows),'hold frames',sum(row['end']-row['start'] for row in rows))
