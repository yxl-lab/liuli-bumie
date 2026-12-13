"""V7 • 雨花夜色.  Facades, penthouses and street frontage modelled in metres.
One mesh per building, one empty per district. Seeded for reproducible relighting.
"""
from math import sin, cos, radians, degrees, atan2, hypot, exp
from random import Random
import bpy
from kit import Geo, mat, empty


def enhance(sc):
    if sc.name[:2]!='05':
        raise ValueError("Only scene 05 contains the contemporary skyline")
    bpy.context.window.scene=sc
    prefix='V7 | 城南'
    if any(ob.name.startswith(prefix) for ob in sc.objects):return
    for ob in sc.objects:
        if ob.name.startswith('当代 | 金陵灯火'):
            ob.hide_render=True
            ob.hide_viewport=True
        if ob.name.startswith('远山 | 雨花台方向与环城山影'):
            # The old near ridge submerged whole floors. Keep the existing
            # mountain profile, behind all streets this time.
            ob.scale.x*=2.95; ob.scale.y*=2.95; ob.scale.z*=1.22
    sc.camera.data.clip_end=max(sc.camera.data.clip_end,5500)
    root=empty(prefix+' · 夜归')
    def palette(label,colours,k,rough=.5,metal=0,gain=0):
        return [mat(f'城南 · {label} {i+1}',c,k,rough,metal,gain) for i,c in enumerate(colours.split())]
    walls=palette('预制墙板','829198 92867c 697885 645b55 967d68 627477',40)
    ribs,cap,inset,aluminium=palette('檐口与幕墙边框','b5afa0 526169 302f36 899fae',41,.4,.32)
    panes=palette('反射玻璃','2c4656 29424c 345366 2e3a41 243342',42,.105,.38)
    warm=palette('家灯','ffb067 ffce8c ffe2b1 fc9551',43,.25,.1,.42)
    cool=palette('写字间','b9dfef e4ebdd fff3d8 a8d6dc',43,.2,.1,.31)
    glow=palette('窗纱','ac7346 8b7765 8b7251 6b9196',43,.3,.1,.32)
    gold,ice=palette('洗墙灯','ffba70 8cd7ec',44,.28,.16,.42)
    red=palette('航空灯','fc4c27',44,.28,0,.93)[0]
    offices=palette('写字楼内景','dee7e4 a6cfe4 ffe5c4 f3f7eb d1d8df 91c5cf',45,.2,.12,.35)
    lobby=palette('商铺橱窗','ffc484 eaa571 ffe7ba',45,.2,.08,.71)
    shade=palette('幕墙天光','4b6f81 31576c 32576d 527388',46,.17,.39)
    veil=palette('商业照明','759ca2 9b9ba3 7b9fb2 bfa785 c8a772',45,.2,.22,.23)
    forking=palette('铝扣板','b9b7af b8a999 727885 758891',41,.41,.25)
    blocks={}
    signature={(14,0):36,(16,1):27,(17,7):21,(13,9):26,(12,9):19,
               (13,10):16,(6,16):36,(4,17):29,(2,15):25}
    count=0; triangles=0
    for i in range(-3,20):
      for j in range(-2,20):
        r=Random(80211+i*637+j)
        x=i*65+sin(j*.44)*17+r.uniform(-6,6)
        y=-j*63+cos(i*.32)*13+r.uniform(-6,6)
        distance=hypot(x,y)
        phi=degrees(atan2(y,x))
        if not (285<distance<1285 and -110<phi<13 and y<150):continue
        if r.random()<.13 and (i,j) not in signature:continue
        group=(i//4,j//3)
        if group not in blocks:
            blocks[group]=empty(prefix+' · 街区 %02d'%(len(blocks)+1),root)
        precinct=Random(90071+group[0]*439+group[1])
        angle=radians(precinct.uniform(-17,19))
        def hill(X,Y,S):return exp(-((x-X)**2+(y-Y)**2)/(S*S))
        cbd=max(hill(935,-15,133),.51*hill(945,-565,203),hill(413,-989,178),.67*hill(25,-1040,129))
        near=distance<478
        business=not near and r.random()<.12+cbd*.92
        office=business and distance>580
        storey=3.78 if office else 3.13
        levels=int((r.uniform(4,9) if near else r.uniform(4,13)) + cbd*r.uniform(9,34))
        if -47<phi<-36:levels=min(levels,12)
        if -32<phi<-12:levels=min(levels,14)
        # Composition hinges on a handful of distinct, asymmetric landmarks.
        if (i,j) in signature:
            levels=signature[i,j];office=True;storey=3.78
        elif levels>25:levels-=6
        if near and r.random()<.16:levels+=4
        height=storey*levels
        width=r.randrange(27,42); depth=r.randrange(20,32)
        if office:width=r.randrange(25,39);depth=r.randrange(23,34)
        wall=r.choice(walls) if business else precinct.choice(walls)
        rib=r.choice((ribs,cap,aluminium))
        glass=r.choice(shade if office else panes)
        seat=ice if office and r.random()<.53 else gold
        g=Geo();box=g.box
        def volume(cx,cy,z,w,d,h,m):box((cx,cy,z+h*.5),(w,d,h),m)
        volume(0,0,-.4,width,depth,height+.4,glass if office else wall)
        # Facade axes are tangent and outward normal in object space.
        occ=r.uniform(.14,.32)
        style=r.randrange(4);towerlight=r.random()<.4
        crown=(i,j) in signature
        if office:
            rib=cap if style==2 else r.choice(forking)
        dress=Random(112+i*741+j)
        for ax,ay,span,front in ((0,1,width,depth),(-1,0,depth,width),(0,-1,width,depth),(1,0,depth,width)):
            if ax==1 or ay==-1:
                if distance>580 and (ax==1 and x>100 or ay==-1 and y<0):continue
            def xyz(u,v,z):
                return (ay*u+ax*(front*.5+v),-ax*u+ay*(front*.5+v),z)
            def part(u,v,z,w,d,h,m):
                box(xyz(u,v,z),(w,d,h) if ay else (d,w,h),m)
            def panel(u,v,z,w,h,m):
                g.poly([xyz(u-w/2,v,z),xyz(u+w/2,v,z),xyz(u+w/2,v,z+h),xyz(u-w/2,v,z+h)],[(0,3,2,1)],m)
            n=max(4,round(span/(2.84 if office else 3.53)))
            step=(span-1)/n
            balconies=not office and ay==1
            for a in range(n+1):
                u=step*(a-n*.5)
                if office or a in {0,n,n//2}:
                    part(u,.14,height*.5,.20 if office else .47,.40,height+.42,rib)
            for b in range(levels):
                z=b*storey
                work=r.random()<.21 and office
                district=dress.choice((lobby,offices,veil,veil)) if office else None
                den=dress.uniform(.52,.84) if work else occ*.55 if office else occ
                if office and style in (0,2) and b%6==4:den=.04
                if office:
                    part(0,.125,z+.21,span,.39,.57,inset if b%9 else rib)
                for a in range(n):
                    u=step*(a+.5-n*.5)
                    lit=r.random()<den
                    c=glass
                    if lit:
                        c=r.choice(glow if r.random()<.45 else cool if r.random()<(.75 if office else .22) else warm)
                    if office and lit:
                        c=dress.choice(district if work else veil if dress.random()<.4 else offices)
                    if not (office and not lit):
                        panel(u,.083,z+(.54 if office else .84),step*(.93 if office else .56),storey*(.66 if office else .48),c)
                    if near and not office:
                        part(u,.12,z+1.65,.098,.19,1.79,cap)
                    if balconies and a in (1,n-2):
                        part(u,.67,z+.13,step,1.47,.29,rib)
                        part(u,1.34,z+.65,step,.13,.72,cap)
                        part(u,1.34,z+1.05,step,.18,.095,aluminium)
            if not office:
                part(0,.89,height*.48,2.35,2.13,height*.96,wall)
                part(.75,2.04,height*.48,.31,.34,height*.96,rib)
                # A stair landing is seen through the vertical concrete reveal.
                if near or (ay==1 and distance<670):
                    part(-.37,2.02,height*.48,.98,.17,height*.92,inset)
                    for b in range(levels-1):
                        if dress.random()<.72:
                            panel(-.36,2.13,2.76+storey*b,.85,.95,dress.choice(glow+warm))
                    if style in (1,2):
                        part(0,.95,height-.72,span+.22,1.96,.52,cap)
                        part(0,1.56,height-.37,span+.32,.93,.22,rib)
            if office and crown:
                # Stainless portrait fins and alternating insulated returns.
                for zed in range(1,4):
                    u=(1 if style==3 else -1)*(span*.5-.82-zed*.92)
                    part(u,.37,height*.5,.55,.78,height+1.4,aluminium)
                part(-span*.5+.91,.72,height*.62,.55,.42,height*.77,seat)
                if (i,j)==(13,9):
                    for a in range(n//2):
                        part(step*(a+.5-n*.5),.41,height*.53,.41,.71,height*.95,aluminium)
                if levels>23:
                    part(0,.21,height*.62,span+.66,.86,1.24,cap)
                    part(0,.72,height*.62+.57,span+.66,.29,.31,seat)
            if office and not crown and height>65 and towerlight:
                part((span-1)*.5,.37,height*.66,.22,.22,height*.68,seat)
        # Set-back service core, stepped shoulders, parapet and cooling banks.
        volume(0,0,height,width+.79,depth+.79,.74,cap)
        if office and (levels>18 or crown):
            volume(0,0,height+.74,width-.38,depth-.38,.31,seat)
            volume(0,0,height+1.05,width*.85,depth*.87,4.52,glass)
            volume(0,0,height+5.57,width*.85,depth*.87,.53,rib)
            height+=5.36
            if crown and (i,j)==(13,9):
                # A lantern form with a descending crown, seen in silhouette.
                for l in range(7):
                    mid=width*(l-3)/7
                    volume(mid,0,height+.74,width/7-.08,depth*.87,3.2+1.65*l,glass)
                    volume(mid,0,height+3.94+1.65*l,width/7,depth*.87,.69,seat)
                    volume(mid,depth*.437,height+.74,.56,.86,3.2+1.65*l,aluminium)
                height+=7.1
            elif crown:
                for level in range(1+style%3):
                    width-=4.5;depth-=3.3
                    volume(0,0,height+.74,width*.85,depth*.87,4.66,glass)
                    volume(0,0,height+5.4,width*.85+.77,depth*.87+.77,.51,seat)
                    height+=5.17
        h=r.uniform(2.8,6.95)
        volume(width*.13,-.4,height+.74,width*.43,depth*.47,h,wall)
        volume(width*.13,-.4,height+.74+h,width*.43+.52,depth*.47+.52,.58,rib)
        for a in range(r.randint(2,4)):
            volume(-width*.24,(a-1.5)*3.29,height+.74,4.28,2.65,1.98,cap)
        if (crown and levels>=23) or levels>25 and r.random()<.25:
            tip=height+h+1.26
            g.rod((2,0,tip),(2,0,tip+13),.42,aluminium,6,.094)
            volume(2,0,tip+13,.65,.65,.73,red)
        if r.random()<.79:
            volume(0,0,0,width+7,depth+7,4.44,inset)
            volume(0,0,4.44,width+7.5,depth+7.5,.38,rib)
            for a in range(7):
                if r.random()<.71:
                    volume((a-3)*(width+6)/7,(depth+7.06)*.5,.53,width*.125,.13,2.58,r.choice(glow+lobby))
            if distance<570:
                for a in range(6):
                    volume(-(width+7.1)*.5,(a-2.5)*(depth+6)/6,.55,.14,depth*.133,2.66,r.choice(glow+lobby))
                volume(-(width+7.9)*.5,-1,3.68,.31,depth*.76,.47,r.choice((gold,ice,cap,red)))
                for sign in range(4):
                    volume((sign-1.5)*(width+5)/4,(depth+7.27)*.5,3.74,width*.18,.24,.61,r.choice((gold,ice,cap)))
                for u in (-.42,.42):
                    volume((width+7)*u,depth*.5+7.5,0,.27,.27,5.36,cap)
                    volume((width+7)*u,depth*.5+7.5,5.36,.77,.77,.65,gold)
        if near or distance<610:
            # Cantilevered edge bars, a screen for the stairwell penthouse.
            if not office:
                volume(width*.13,depth*.24,height+.91,width*.43,.47,h*.91,cap)
                for slat in range(3):
                    volume(width*.13,depth*.24+.26,height+1.04+h*.26*slat,width*.46,.62,.25,rib)
            for jx in (-.39,.38):
                volume(jx*width,depth*.5+9.41,.02,.16,.16,5.86,cap)
                volume(jx*width,depth*.5+9.78,5.93,.19,1.02,.15,rib)
                volume(jx*width,depth*.5+10.28,5.89,.68,.63,.35,lobby[2])
            if near:
                # Recess the shopfronts under broad awnings. Keep the curb
                # visible from the water at the end of the pullback.
                volume(0,depth*.5+4.63,-.07,width+8,4.16,.24,cap)
                volume(-width*.5-4.35,-.33,-.07,4.52,depth+5.82,.25,cap)
                if style==2:
                    for fx in range(7):
                        volume((fx-3)*width/7,depth*.5+4.39,0,.26,1.26,3.71,rib)
        if near:
            # Light catching the returns of residential bays.
            for u in (-.36,.37):
                loc=u*width
                volume(loc,depth*.5+.22,0,.29,.89,height*.92,rib)
                if style==1:
                    volume(loc,depth*.5+.72,height*.6,.17,.14,height*.32,gold)
            volume(0,-depth*.18,height+.74,width*.7,depth*.47,.51,aluminium)
        ob=g.build(prefix+' · '+('办公' if office else '住区')+' %03d'%count,blocks[group])
        ob.location=(x,y,0);ob.rotation_euler.z=angle
        ob['层数']=levels;ob['标准层高']=storey
        count+=1;triangles+=sum(len(f)-2 for f in g.f)
    print('CITY7',count,'buildings',triangles,'triangles',flush=True)
