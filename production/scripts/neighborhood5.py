"""V5. A few small houses between the river enclosure and the monastic wall.
The placement, section and window treatments are artistic interpretations.
Courtyard origin and bank match grounds.py. Units are metres.
"""
from kit import bpy, Geo, mat, empty, point
import grounds
import random
from math import pi, sin, cos, exp, atan

def bank(x):
    return grounds.river(x)-34-3*sin(x/48)-2*cos(x/27)+14*exp(-((x+204)/36)**2)

# x, eave, half-width, half-depth, setback from outer face, shutter states,
# west side window, projected lintel.
HOUSES=[
 (-132.,8.62,6.72,3.87,27.0,'00103',2,False),
 (-119.5,8.83,5.45,4.18,18.5,'243',2,True),
 (-79.,8.86,6.7,4.33,27.5,'21003',2,False),
 (-65.,8.52,5.5,3.95,16.1,'203',1,True),
 (-51.,9.36,6.8,4.10,29.9,'31412',3,False),
 (-34.,7.36,5.0,3.84,17.7,'100',2,False),
 (-12.,8.18,6.9,4.36,23.3,'02420',1,True),
 (9.,9.62,7.8,4.22,18.7,'23103',3,False),
 (31.,7.2,5.38,3.72,22.6,'102',0,False),
 (52.,8.35,7.56,3.94,20.2,'30023',4,True),
 (76.,8.57,5.84,3.79,23.6,'133',2,False),
 (94.,9.47,7.27,3.98,18.8,'03211',3,True),
 (119.,8.26,6.22,3.80,21.6,'021',2,False),
 (140.,7.89,5.68,3.58,17.7,'303',1,True),
 (165.,8.71,6.29,3.89,15.7,'201',2,False),
 (192.,7.73,6.19,3.53,17.2,'042',3,True),
]
def enhance(sc,i):
    if i!=3:return
    if sc.get("riverlightsV5"):return
    if bpy.context.scene !=sc:bpy.context.window.scene=sc
    sc['riverlightsV5']=True
    rng=random.Random(51914)
    # Reuse the same hip-roof profiles, with a compact wood and clay palette.
    roof=grounds.Precinct.__new__(grounds.Precinct)
    roof.rng=rng;roof.pick=rng.choice
    roof.oldtiles=[mat('水巷 | 灰瓦%d'%j,c,8,.72) for j,c in enumerate(['41474b','38434e','646670','484d52','4a5051','66645e'])]
    beam=roof.deep=mat('水巷 | 栗木','412622',2,.64)
    post=roof.cedar=mat('水巷 | 红褐杉木','743727',2,.58)
    wall=mat('水巷 | 旧白垩','b8af9d',0,.74)
    lint=mat('水巷 | 木窗','5a2d1c',2,.58)
    unlit=mat('水巷 | 竹帘','583e2c',2,.82)
    stone=mat('水巷 | 青石脚','67645c',0,.82)
    papers=[]
    # Principled strength is keyed independently for native rendering.
    for j,(c,power) in enumerate([('d77a3e',.22),('fc8942',.69),('ffae62',1.42),('ffbb6e',2.7),('ff9d47',3.2)]):
        m=mat('水巷 | '+['残烛','上弦','影窗','透纸','檐灯'][j],c,31,.57,0,power)
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(.28,.178,.116,1.)
        em=bs.inputs['Emission Strength']
        for t,b in [(75+j*.51,0.),(80+j*.72,.49),(83+j*.94,1.)]:
            em.default_value=power*b;em.keyframe_insert(data_path='default_value',frame=round(t*24)+1)
        papers.append(m)
    root=empty('临河水巷 | 闲窗与茶楼')
    def lantern(g,x,y,z,s=1):
        g.rod((x,y,z+.219*s),(x,y,z+.59*s),.021*s,beam,6)
        g.ball((x,y,z),(.166*s,.166*s,.269*s),papers[4],10,6)
        for h in (-.224,.224):g.rod((x,y,z+h*s-.036*s),(x,y,z+h*s+.036*s),.124*s,post,10)
        g.rod((x,y,z-.265*s),(x,y,z-.432*s),.022*s,lint,7,.046*s)
    for no,(x,H,w,d,setback,pattern,side,porch) in enumerate(HOUSES,1):
        y=bank(x)-setback;angle=atan(bank(x+.5)-bank(x-.5))+.021*sin(x*.47)
        g=Geo()
        roof.roof(g,w+1.22,d+1.43,H,2.23+.2*sin(x),.68,0,1,False)
        g.box((0,0,.21),(2*w+.47,2*d+.46,.58),stone)
        g.box((0,0,H*.5),(2*w,2*d,H-.32),wall)
        for h in (.68,H-3.82,H-3.48,H-.65,H-.38):
            g.box((0,0,h),(2*w+.22,2*d+.23,.21),beam)
        def window(u,depth,center,W,h,key,west=False):
            def b(q,a,f,du,da,df,m):
                if west:g.box((-depth-a,u+q,center+f),(da,du,df),m)
                else:g.box((u+q,depth+a,center+f),(du,da,df),m)
            b(0,.056,0,W+.24,.127,h+.28,beam)
            b(0,.137,0,W,.016,h,unlit if not key else papers[key-1])
            b(0,.188,-h/2-.04,W+.31,.28,.16,post)
            b(0,.171,h/2+.043,W+.28,.15,.14,lint)
            for j in [-2,-1,0,1,2]:
                b(j*W*.234,.181,0,.069 if j else .123,.083,h+.11,lint if j else beam)
            for z in [-.285,.12,.349]:b(0,.193,z*h,W,.055,.061,lint)
            for j in (-1,1):
                b(j*W*.506,.212,0,.103,.114,h+.12,post)
            if key==1 or key==3:
                size=rng.uniform(.14,.44)*h
                b(0,.234,h*.5-size*.5,W,.024,size,unlit)
                b(0,.242,h*.5-size,W+.12,.07,.051,post)
        n=len(pattern);span=2*w/n
        for j in range(n):
            u=-w+span*(j+.5)
            window(u,d,H-2.04,span*.70,1.87,int(pattern[j]))
            window(u,d,(H-3.96)*.53,span*.718,1.9,rng.choice([0,0,1,2,3]))
        for j in range(n+1):
            u=-w+span*j
            g.box((u,d+.134,H*.49),(.195,.32,H*.955),post)
            g.box((u,d+.565,H-.494),(.262,1.48,.246),post)
            g.rod((u,d+.21,H-1.03),(u,d+1.11,H-.464),.088,beam,6)
        for j in (-1,1):
            window(j*.445*d,w,H-2.13,.573*d,1.74,side if j==1 else rng.choice([0,0,1,2]),True)
        if porch:
            g.box((0,d+.58,H-3.52),(2*w+.11,1.35,.16),beam)
            for j in range(n+1):
                u=-w+j*span
                g.rod((u,d+.937,.25),(u,d+.937,H-.51),.104,post,10)
                if j in (0,n):lantern(g,u+(1 if j==0 else -1)*.452,d+.974,H-1.15,1.02)
            for j in range(5*n+1):
                u=-w+j*.2*span
                g.box((u,d+1.04,H-3.03),(.078,.077,.93),post)
            for h in (-3.22,-2.68,-2.56):g.box((0,d+1.04,H+h),(2*w,.15,.09),post)
        for j in range(round(w*1.54)):
            f=-w+.24+j*1.29
            g.box((f,d+.73,H-.438),(.13,1.35,.14),beam)
        ob=grounds.place(g,'水巷 | %02d · %s'%(no,'凭栏' if porch else '窗影'),root,x,y,0,angle)
        if no in (2,3,4,5,8,10,12):
            l=point('水巷 | 纸窗漫反射 %02d'%no,(0,d+.86,H-2.02),(1.,.412,.125),0,1.15)
            l.parent=ob
            for t,v in [(76,0),(83+(no%4),164 if porch else 102)]:
                l.data.energy=v;l.data.keyframe_insert(data_path='energy',frame=round(t*24)+1)
    # Put the old gate under a projecting timber lintel and darken the jambs.
    g=Geo()
    Y=bank(-109)-8.3
    for side in (-1,1):
        x=-109+side*2.327
        g.box((x,Y+1.52,1.362),(.276,.375,2.757),beam)
        for z in (.26,2.57):
            g.box((x,Y+1.52,z),(.42,.44,.187),stone)
        for j in range(5):
            g.box((-109+side*1.913,Y-1.26+j*.59,1.79),(.06,.043,3.54),beam)
        for z in (.36,1.92,2.61,3.42):
            g.box((-109+side*1.904,Y,z),(.07,2.71,.066),beam)
        for j in range(2):
            g.rod((-109+side*(2.95+2.12*j),Y+1.47,4.54),(-109+side*(2.95+2.12*j),Y+2.48,5.248),.11,post,7)
    for z,h in ((5.22,.21),(5.52,.27)):
        g.box((-109.,Y+1.873,z),(12.6,1.38,h),beam)
    g.box((-109.,Y+1.563,4.827),(2.01,.228,.55),beam)
    g.tube([(-109+2.375*sin(t),Y+1.624,2.666+1.683*cos(t)) for t in grounds.span(-pi/2,pi/2,30)],.119,stone,7)
    g.build('月门 | 枋木与拱圈',root)
    l=point('水巷 | 石矶门内',(-109.,bank(-109)-8.39,1.76),(1.,.307,.078),0.,1.18);l.parent=root
    for t,v in [(76,0),(84,278)]:
        l.data.energy=v;l.data.keyframe_insert(data_path='energy',frame=t*24+1)
    print('RIVERLIGHTS V',len(HOUSES),'homes',len(root.children_recursive),'components',flush=True)
    # Make the gate and arch readable through the pullback. The second willow
    # is one continuous span in the joined bank mesh, with a clear X gap.
    for obj in sc.objects:
        if '绛柳垂丝' in obj.name and obj.type=='MESH':
            import numpy as np
            d=obj.data
            xyz=np.empty(len(d.vertices)*3,'f')
            d.vertices.foreach_get('co',xyz)
            xyz=xyz.reshape(-1,3)
            sel=(xyz[:,0]>-128.)&(xyz[:,0]<-111.)
            assert sel.sum()>2000
            xyz[sel,0]-=4.85
            xyz[sel,1]+=.334
            d.vertices.foreach_set('co',xyz.ravel())
            d.update()
