"""Original end-title layout. Rasterize only system glyphs for the film."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
f='/System/Library/Fonts/Supplemental/'
img=Image.new('RGBA',(3840,2160))
d=ImageDraw.Draw(img)
def line(center,words,font,spacing,color):
    w=sum(font.getlength(c) for c in words)+spacing*(len(words)-1)
    x=center[0]-.5*w
    for c in words:
        d.text((x,center[1]),c,font=font,anchor='lm',fill=color)
        x+=font.getlength(c)+spacing
line((1115,1010),'琉璃不灭',ImageFont.truetype(f+'Songti.ttc',224,index=6),47,(251,231,187,255))
line((1115,1242),'THE LIGHT THAT NEVER DIED',ImageFont.truetype(f+'Baskerville.ttc',49),9.3,(239,226,201,251))
mask=img.getchannel('A').filter(ImageFilter.GaussianBlur(11))
shade=Image.new('RGBA',img.size,(4,12,18,255));shade.putalpha(mask)
Image.alpha_composite(shade,img).save('assets/title.png')
