import os,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent;os.chdir(root);sys.path.insert(0,str(root/'scripts'))
from kit import *
import camera,interior,grounds
from camera import LEVELS
gray='--gray' in sys.argv
def animate(ob,path,value,t):
    setattr(ob,path,value);ob.keyframe_insert(data_path=path,frame=round(24*t)+1)
def place(o):
    for i in range(35*24,40*24,2):
        t=i/24;loc,rot=camera.seat(t);animate(o,'location',loc,t);animate(o,'rotation_euler',rot,t)
def block(i):
    g=Geo();m=mat('素','b5b5b5');d=mat('炭','555555');zinc=mat('影','858585')
    if i<3:
        if i==1:
            g.box((0,0,.525),(.86,.61,1.05),d)
            for x in [-.4,.4]:
                for y in [-.31,.31]:g.box((x,y,1.425),(.012,.012,.75),zinc)
            g.box((0,0,1.83),(.86,.64,.07),zinc)
        else:
            g.box((-.34,0,.8),(2.86,.86,.12),zinc)
            for x in [-3.36,-1.64]:g.box((x,2,1),(.8,1.2,2),m)
            g.box((-2.5,2,1.56),(1.2,1.2,.73),m);g.box((-2.5,2.1,.6),(1,.2,1.2),d)
            for x in [-1.25,-.85,-.5]:g.rod((x,0,.86),(x,0,1),.11,d,16,.15)
        g.box((0,3,1),(12,.12,4),zinc);g.box((0,0,-.04),(20,20,.08),zinc)
    else:
        grounds.gray(i==4)
        for j,z in enumerate(LEVELS[:-1]):
            r=8-.43*j;h=LEVELS[j+1]-z
            if i==4:z=7.5+j*8.2;h=8.2;r=10-j*.46
            # Match the radius at the centre of each west face.
            if i==3 and j==5:
                r=5.42/cos(pi/8)
                for a in range(-22,24):
                    q=.137*a
                    zz=44.36+.65*(abs(q)/3.14)**3.5
                    g.rod((-7.662,q,zz),(-7.08,q*.93,zz+.098),.064,zinc,18)
                    g.rod((-7.673,q,zz),(-7.662,q,zz),.047,d,18)
                    g.ball((-7.684,q,zz),.018,m,10,6)
                g.rod((-7.57,-3.14,44.76),(-7.57,-3.14,44.47),.075,zinc,20,.155)
                g.rod((-7.57,-3.14,44.46),(-7.57,-3.14,44.28),.012,d,10)
                g.ball((-7.57,-3.14,44.29),(.012,.071,.096),zinc,12,8)
                for q in [-1.514,1.514]:
                    g.rod((-6.06,q,42.86),(-6.06,q,43.24),.177,zinc,12)
                    g.rod((-6.06,q,43.24),(-6.06,q,43.39),.2,d,12,.04)
                    g.rod((-6.06,q,43.39),(-6.06,q,44.78),.021,d,8)
            if i==4 and j==3:
                r=6.4
                import glass4
                for u in range(-4,5):
                    x=u*.83
                    g.rod(glass4.place(5.4,x*.7,41.08),glass4.place(8.6,x,40.39),.046,d,10)
                    g.rod(glass4.place(6.4,x*.8,39.21),glass4.place(8.6,x,40.39),.032,d,10)
                    if u<4:g.rod(glass4.place(8.6,x,40.39),glass4.place(8.6,x+.83,40.39),.041,zinc,8)
            g.rod((0,0,z),(0,0,z+h),r,m,8)
            if i==3 and j==5:g.rod((0,0,44.34),(0,0,45.7),7.53,d,8,r-.2)
            elif i==4 and j==3:g.rod((0,0,40.58),(0,0,41.3),9.25,d,8,r-.2)
            else:g.rod((0,0,z+h-1.4),(0,0,z+h),r+2.6,d,8,r-.2)
            for k in range(8):
                a=k*pi/4;g.box((cos(a)*r,sin(a)*r,z+h*.35),(.2,1.9,h*.54),zinc,a)
        g.rod((0,0,z+h),(0,0,93.157 if i==4 else 78),2.3,d,16,.04)
        g.rod((0,0,0),(0,0,1.5),12,zinc,8)
        if i==4:g.rod((0,0,0),(0,0,8),10,zinc,8)
        else:
            for y in [-2,1.6]:g.rod((-8.7,y,1),(-8.7,y,9),.095,d)
    g.build('灰模 | 空间')
    if i<=3:
        g=Geo();g.box((0,0,0),(.327,.095,.235),m);g.ball((0,-.04,.01),(.1,.054,.085),zinc)
        if i!=1:
            for a in [-1,1]:g.ball((.19*a,-.03,-.01),(.058,.08,.065),d)
        o=g.build('灰模 | 砖')
        if i==1:o.location.z=1.27
        if i==2:
            for f in range(24*15,24*35+1,4):
                loc=interior.carry(f/24);animate(o,'location',loc[:3],f/24);animate(o,'rotation_euler',loc[3:],f/24)
        if i==3:place(o)
def scene(i,s,e):
    name=['','01 余光 · 博物馆','02 淬火 · 金陵作坊','03–04 营建与点灯 · 长干里','05 遗址 · 今日'][i]
    sc=bpy.context.scene if i==1 else bpy.data.scenes.new(name);sc.name=name;bpy.context.window.scene=sc
    sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100;sc.render.fps=24
    sc.frame_start=s*24+1;sc.frame_end=24*e;sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.use_denoising=True
    sc.world=bpy.data.worlds.new(name);sc.world.color=(.02,.026,.04) if i<3 or i==4 else (.34,.47,.63)
    cam=link(bpy.data.objects.new('摄影机｜'+name,bpy.data.cameras.new(name)));sc.camera=cam;cam.data.clip_start=.003 if i<3 else .03;cam.data.clip_end=3500
    prev=None
    # Provide identical handles on either side of the four-second overlap.
    ca,cb=(841,2760) if i>=3 else (sc.frame_start,sc.frame_end)
    for f in sorted(set(range(ca,cb+1,4))|{cb}|({a*24+1+j for a in (62,68,74,80,104) for j in range(-5,6)} if i>=3 else set())):
        t=(f-1)/24;eye,look,mm=camera.camera(t);v=Vector(look)-Vector(eye)
        cam.location=eye;q=v.to_track_quat('-Z','Y')
        cam.rotation_euler=q.to_euler('XYZ',prev) if prev else q.to_euler();prev=cam.rotation_euler.copy()
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
        cam.data.lens=mm;cam.data.keyframe_insert(data_path='lens',frame=f);cam.data.dof.focus_distance=v.length;cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
    for t,label in [(0,'展柜'),(15,'窑口'),(29,'起件'),(35,'就位'),(41,'越过竹架'),(58,'九重'),(62,'盘龙瓦当'),(68,'铜铎'),(74,'六层灯盏'),(76,'点灯'),(80,'升至塔刹'),(99,'金陵'),(100,'相同基址'),(104,'西北翼 · 莲纹'),(110,'片名')]:
        if s<=t<e:sc.timeline_markers.new(label,frame=t*24+1)
    if gray:block(i)
    else:
        import tower
        if i<=2:interior.build(i)
        else:
            grounds.build(i==4)
            tower.build(i==4,place)
            import river,foreground
            river.build(sc,i);foreground.build(sc,i)
            if i==3:
                import gesture
                gesture.tailor(sc)
                import eaves
                eaves.enhance(sc)
            if i==4:
                import park
                park.finish(sc)
                import glass4
                glass4.enhance(sc)
        if i in (2,3):
            import figure4
            figure4.enhance(sc,i)
            sys.path.insert(0, str(root))
            from assets.figure.fit import fit_pads
            fit_pads(sc,i)
            from assets.figure.release import release
            release(sc,i)
    sc.frame_set((s+2)*24+1)
    if not gray:
        sc['note']='一米一单位。时间从第1帧起算，每秒24帧。摄影机已设关键帧。'
        sc['render_note']='成片使用自有 Metal 流程。Cycles 可独立取景，观感有差别。'
        sc.render.filepath='//../renders/review_'+str(i)+'_'
        for o in list(sc.objects):
            if not o.parent:
                if o.type=='CAMERA' or o.type=='LIGHT':tag='00 相机与灯光'
                elif '风铎' in o.name:tag='06 檐角与铁索 · 动态铜铎'
                elif '归燕' in o.name:tag='07 燕群'
                elif '层' in o.name:tag='04 宝塔 · '+o.name.split('层')[0].strip('0')+'层'
                elif any(x in o.name for x in ['架','工匠','手','白象','陶坯','莲花']):tag='02 工艺与动作'
                elif any(x in o.name for x in ['长干','古寺','金陵','外秦淮','街坊','遗址公园','城墙']):tag='03 场地与远景'
                else:tag='01 建筑与道具'
                def organize(ob):
                    for ch in ob.children:organize(ch)
                    if ob.name not in folder.objects:folder.objects.link(ob)
                    if ob.name in sc.collection.objects:sc.collection.objects.unlink(ob)
                folder=sc.collection.children.get(tag if i==3 else str(i)+' · '+tag)
                if not folder:
                    folder=bpy.data.collections.new(tag if i==3 else str(i)+' · '+tag)
                    sc.collection.children.link(folder)
                organize(o)

    return sc
bpy.ops.wm.read_factory_settings(use_empty=True)
scenes=[scene(i+1,*p) for i,p in enumerate([(0,15),(15,35),(35,104),(100,115)])]
bpy.context.window.scene=scenes[2];scenes[2].frame_set(1393)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/('previews/block.blend' if gray else 'blender/琉璃不灭.blend')))
import export
if "--reconstruction" not in sys.argv:export.run(gray)
