"""Small relief details and foreground flight. Built and animated in metres."""
from kit import *
def surround():
    g=Geo()
    body=mat('边梃 | 松石地','195453',13,.23)
    honey=mat('边梃 | 琥珀珠','c57b27',13,.22)
    warm=mat('边梃 | 淡金','e3b467',3,.28,.61)
    cel=mat('边梃 | 葱绿','43827b',13,.193)
    for i in (-1,1):
        y=-1.24+i*.171
        g.box((-7.588,y,3.20),(.085,.016,.25),body)
        for m,r,x,j in ((warm,.0035,-7.63,-.004),(cel,.0048,-7.629,.003),(honey,.0042,-7.605,.008)):
            g.rod((x,y+j*i,3.078),(x,y+j*i,3.321),r,m,16)
        for j in range(15):
            z=3.0875+.016*j
            g.ball((-7.632,y+i*.004,z),(.0046,.0046,.0058),honey,14,8)
        z=3.2+i*.123
        g.box((-7.595,-1.24,z),(.067,.348,.0117),body)
        g.rod((-7.631,-1.413,z),(-7.631,-1.067,z),.0047,cel,16)
        g.rod((-7.629,-1.411,z+.005*i),(-7.629,-1.069,z+.005*i),.0029,warm,14)
        for j in range(26):
            g.ball((-7.634,-1.404+j*.01305,z+i*.001),.0035,honey,12,7)
    g.build('西券 | 抱框 · 连珠压线与釉边')
    # Warm reflected highlight for the native Cycles camera.
    for pos,r,k,col in [((-8.28,-2.97,43.73),.31,24,(1.,.35,.083)),((-8.42,.6,45.),.83,48,(.18,.45,1.))]:
        ob=point('檐下 | 夜色反照',pos,col,0,r)
        for t,a in ((95,0),(104,k),(123,k),(128,0)):
            ob.data.energy=a;ob.data.keyframe_insert(data_path='energy',frame=24*t+1)
def flight():
    plumage=mat('过庭 | 月白','ede8d6',0,.77)
    grey=mat('过庭 | 翅影','bdb8ac',0,.73)
    dark=mat('过庭 | 墨','2d3035',0,.62)
    bill=mat('过庭 | 喙','c69334',0,.51)
    for j,(dx,dy,dz) in enumerate(((2,0,1.18),(-1,-3.1,-.94),(-4.5,1.41,.3),(-9.1,-2.2,-1.35),(-11.,4.1,1.9),(-13.3,.18,-.6),(-18.,3.,.72))):
        g=Geo()
        g.ball((0,0,0),(.286,.086,.093),plumage)
        g.tube([(.144,0,.02),(.249,0,.062),(.21,0,.134),(.31,0,.163)],[.078,.061,.037,.046],plumage,10)
        g.ball((.321,0,.169),(.074,.046,.048),plumage)
        g.rod((.36,0,.169),(.52,0,.147),.016,bill,7,.001)
        for h in (-1,1):
            g.rod((-.185,h*.029,-.019),(-.573,h*.043,-.07),.009,dark,6,.004)
            g.ball((.348,h*.038,.179),.008,dark,8,5)
        body=g.build('掠过山门 | 鹭 · %02d'%(j+1))
        wings=[]
        for h in (-1,1):
            pair=[]
            for k in range(2):
                g=Geo();span=.404 if k else .36
                verts=[];faces=[]
                for m in range(16):
                    f=m/15
                    y=h*span*f
                    start=.125-.216*f**1.71 if k else .097+.028*f
                    width=.282*(1.-.85*f**2) if k else .276+.006*f
                    for q in range(6):
                        x=q/5
                        verts.append((start-x*width,y,.042*sin(pi*x)*(1.-.67*k*f)))
                        if m*q:
                            a=6*m+q;faces.append((a-7,a-6,a,a-1))
                    if m%2==1:
                        tip=(start-width-.043-.048*f,y+h*.045*k,0)
                        g.ball(tip,(.065,.034,.005),grey if m%4==1 else plumage,10,5,(0,.09,-h*.34*k))
                g.poly(verts,faces,plumage,True)
                w=g.build('掠过山门 | 初级飞羽' if k else '掠过山门 | 覆羽',pair[0] if k else body)
                if k:w.location.y=.36*h
                pair.append(w)
            wings.append((h,*pair))
        for f in range(24*67,24*81+1,2):
            t=f/24-74.8
            phase=2*pi*(2.73+.08*j)*t+j*2.07
            weight=.48+.52*cos(1.88*t+1.2*j)
            body.location=(-74.+dx+10.86*t,-121.+dy-2.4*t+.21*t*t,24.+dz+1.38*t+.37*sin(t*1.3+j)-.067*weight*sin(phase))
            body.rotation_euler=(.19*sin(t*1.32+j),-.11+.047*sin(phase+.3),atan2(-2.4+.42*t,10.86))
            for p in ['location','rotation_euler']:body.keyframe_insert(data_path=p,frame=f+1)
            for h,u,v in wings:
                u.rotation_euler.x=h*(.24+.75*weight*sin(phase))
                v.rotation_euler.x=h*(-.19+.52*weight*sin(phase-1.61))
                for w in (u,v):w.keyframe_insert(data_path='rotation_euler',index=0,frame=f+1)
        for t,a in [(66,0),(67,1),(80,1),(81,0)]:
            body.scale=(a,)*3;body.keyframe_insert(data_path='scale',frame=24*t+1)
def enhance(sc):
    sc.objects['南院 | 散金银杏'].location=(-8.6,4.,.75)
    sc.objects['南院 | 银杏 · 叶扇'].location=(-2.45,3.,.39)
    surround();flight()
    o=sc.objects['营造 | 竹架、木梁、麻绳']
    for t,z in [(1008,0),(1009,-35),(1296,-35),(1297,0)]:
        o.delta_location.z=z;o.keyframe_insert(data_path='delta_location',index=2,frame=t)
