"""Willow screen and lit footpaths framing the modern site."""
import bpy,random
from math import *
from kit import *
from grounds import river,Precinct,place
def finish(sc):
    for o in sc.objects:
        if o.name.startswith('当代 | 金陵灯火'):
            # Set the skyline farther back in the basin
            o.scale=(1.38,1.38,.648)
        elif o.name.startswith('远山 | '):o.scale.z=.67
    p=Precinct(True)
    u=random.Random(2177).uniform
    g=Geo()
    for j in range(3):
        for i in range(31):
            x=-144+i*7.88+u(-2,2)
            y=67.5+j*15.4+u(-3,3)
            if abs(x+83)<6 or abs(x-18)<7:continue
            h=u(8.1,16.7)
            if .32 < -x/y < 1.70:h*=1.8
            p.tree(g,x,y,h,1,i%4==1)
    for j in range(2):
        for i in range(34):
            x=-155+i*9.6+u(-2,2)
            y=river(x)-44.-j*5.1+u(-1.99,1.99)
            h=u(4.72,8.56)
            if .32 < -x/y < 1.70:h*=1.65
            p.tree(g,x,y,h,1)
    for j in range(44):
        x=-98+j*7.5+u(-2,2);y=river(x)+41.+u(-2,2)
        p.tree(g,x,y,u(6.9,16.8),1)
    g.build('遗址公园 | 水边树影')
    g=Geo()
    for i in range(41):
        x=-160+i*8
        y=river(x)-37.2-3*sin(x/48)-2*cos(x/27)
        g.box((x,y,.32),(.21,.29,.66),p.bank)
        g.box((x,y,.79),(.16,.17,.28),p.lamp)
        g.box((x,y,.98),(.22,.22,.08),p.trim)
        if not i%2:point('长干里 | 散步灯',(x,y,.985),(1,.48,.172),86,.31)
    g.build('遗址公园 | 堤岸散步道')
