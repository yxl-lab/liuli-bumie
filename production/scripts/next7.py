"""Assemble the new edition from the sixth edition master. Do not run on V7."""
import bpy,os,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1];os.chdir(root);sys.path.insert(0,str(root/'scripts'))
import film7,stabilize6 as S,trees7,city7,court7
scenes=sorted(bpy.data.scenes,key=lambda a:a.name)
master=scenes.pop(0)
name=master.name
assert len(scenes)==4 and master.frame_end==2760
bpy.context.window.scene=scenes[2]
bpy.data.scenes.remove(master)
x=np.linspace(63,80,1001)
def to7(f):
    t=(f-1.)/24.
    return 1+24*np.where(t<=42,t,np.where(t<=51,t+12,np.where(t<=62,np.interp(t,film7.fly(x),x),np.where(t<88,t+18,t+35))))
skip={ob.animation_data.action for s in scenes for ob in (s.camera,s.camera.data)}
for act in bpy.data.actions:
    if act in skip or act.frame_range[1]<=1009:continue
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    p=fc.keyframe_points;n=len(p)
                    if not n or p[-1].co.x<=1009:continue
                    buf=np.empty(2*n,dtype='f')
                    for mode in ('co','handle_left','handle_right'):
                        p.foreach_get(mode,buf);buf[::2]=to7(buf[::2]);p.foreach_set(mode,buf)
                    fc.update()
for ob in [*bpy.data.shape_keys,*[m.node_tree for m in bpy.data.materials if m.node_tree]]:
    if not ob.animation_data:continue
    for d in ob.animation_data.drivers:
        if '(frame-1)' in d.driver.expression:d.driver.expression=d.driver.expression.replace('(frame-1)','(frame-841)')
rail=film7.compose()
for j,s in enumerate(scenes):
    bpy.context.window.scene=s
    for m in list(s.timeline_markers):s.timeline_markers.remove(m)
    s.frame_end=[360,840,3336,3600][j]
    s.frame_start=[1,361,841,3241][j]
    S._bake(s,rail)
    s.camera['v7']=True
    assert np.array_equal(S._source(s),rail[s.frame_start-1:s.frame_end].astype('f'))
    for a,b in [(0,'展柜'),(15,'窑口'),(29,'起件'),(35,'就位'),(42,'眼底的光'),(48,'莲纹与收口'),(54,'穿过竹架'),(63,'升起'),(74,'九重'),(80,'日 · 盘龙瓦当'),(86,'日 · 铜铎'),(92,'暮 · 六层灯'),(94,'点灯'),(98,'升至塔刹'),(106,'夜 · 铎舌'),(112,'夜 · 釉色'),(117,'夜 · 灯影与瓷墙'),(123,'金陵'),(135,'相同基址'),(139,'西北翼 · 莲纹'),(145,'片名')]:
        if s.frame_start<=a*24+1<=s.frame_end and (j!=3 or a!=135):s.timeline_markers.new(b,frame=a*24+1)
    s.frame_set(s.frame_start)
    if j==2:
        court7.enhance(s);trees7.enhance(s,3)
    if j==3:
        city7.enhance(s);trees7.enhance(s,5)
    s.frame_set(s.frame_start)
    print('READY',s.name,len(s.objects),flush=True)
assert np.array_equal(S._source(scenes[2])[-96:],S._source(scenes[3])[:96])
for s in list(bpy.data.sounds):
    if s.users==0:bpy.data.sounds.remove(s)
sc=bpy.data.scenes.new(name);sc.frame_start=1;sc.frame_end=3600
sc.render.fps=24;sc.render.resolution_x=3840;sc.render.resolution_y=2160
sc.render.resolution_percentage=100;sc.render.filepath='//../renders/native/'
sc.render.use_sequencer=True;sc.view_settings.view_transform='Standard'
seq=sc.sequence_editor_create()
def key(o,n,val,f):
    setattr(o,n,val);o.keyframe_insert(data_path=n,frame=f)
for j,s in enumerate(scenes):
    st=seq.strips.new_scene(s.name,s,j+1,s.frame_start);st.scene_input='CAMERA'
    st.blend_type='ALPHA_OVER'
    print(st.name,st.frame_final_start,st.frame_final_end,st.frame_duration)
    assert st.frame_final_start==s.frame_start and st.frame_final_end==s.frame_end+1
    if j==0:
        key(st,'blend_alpha',0.,1);key(st,'blend_alpha',1.,29)
    if j==3:
        key(st,'blend_alpha',0.,3241);key(st,'blend_alpha',1.,3336)
        key(st,'blend_alpha',1.,3571);key(st,'blend_alpha',0.,3599)
    for x in s.timeline_markers:sc.timeline_markers.new(x.name,frame=x.frame)
card=seq.strips.new_image('琉璃不灭 · 中英片名',str(root/'assets/title.png'),5,3482)
card.frame_final_duration=119;card.blend_type='ALPHA_OVER';card.directory='//../assets/'
for f,a in [(3482,0.),(3509,1.),(3571,1.),(3599,0.)]:key(card,'blend_alpha',a,f)
for channel,bus,label in [(6,'bed','风、火与水 · 48 kHz'),(7,'voice','白象的眼睛 · 普通话旁白')]:
    st=seq.strips.new_sound(label,str(root/('assets/'+bus+'.wav')),channel,1)
    st.sound.filepath='//../assets/'+bus+'.wav'
    assert st.frame_duration==3600
import csv,json
soundstrip=st
for item in json.loads((root/'assets/subs/cues.json').read_text()):
    st=seq.strips.new_image('字幕｜'+item['text'],str(root/'assets/subs'/item['file']),8,item['start']+1)
    st.frame_final_duration=item['end']-item['start'];st.blend_type='ALPHA_OVER'
    st.directory='//../assets/subs/'
    st.transform.scale_x=1;st.transform.scale_y=1;st.transform.offset_y=-848
    assert st.frame_final_end==item['end']+1
for cue in csv.DictReader(open(root/'dubbing/timeline.tsv'),delimiter='\t'):
    sc.timeline_markers.new('旁白 '+cue['cue']+' ｜ '+cue['text'],frame=1+round(float(cue['in_s'])*24))
print('sound',soundstrip.frame_duration,'title',card.frame_final_duration)
assert soundstrip.frame_duration==3600
bpy.context.window.scene=sc;sc["version7"]=1;sc.frame_set(1);scenes[2].frame_set(1801)
n=bpy.data.texts.get('开始阅读 · 项目说明') or bpy.data.texts.new('开始阅读 · 项目说明')
n.clear();n.write('''琉璃不灭   /   The Light That Never Died
24 fps   ·   150 s   ·   3840 × 2160
场景 00 用视频序列编辑器查看全片结构、四条活场景、片名、人声、环境声与第八通道中文字幕。
第 1921 / 2065 / 2209 帧分别为瓦当、铜铎和灯盏。第 3337 帧是现代塔翼板莲纹。
工坊和营建分别有一套工匠骨架，手部与衣袖为变形网格。
在两座塔的外景里，搜索「三向行波」可修改外秦淮水面的六个形态键。
字幕时序见 dubbing/narration.srt，排版见 scripts/captions.py。
场景 01 / 02 / 03–04 / 05 独立使用。数字小键盘 0 切换摄影机，Home 查看全景。
新增微距 1009、1153 帧，夜间返看 2545、2689、2809 帧。
第 1 帧为 00:00。两座塔位于同一原点，第 3241–3336 帧按同一轨迹交叠。
另存后编辑。母版内置的是原生场景剪辑，F12 使用 Cycles，其世界、反射、布光与正式电影调色不同。
请保持 blender 与 assets 文件夹的相对位置。电影使用 scripts/export.py 读取这里的四场模型与相机，再以 light.metal 渲染。
完整放映请看 deliverables/琉璃不灭.mp4。史实选择与艺术推演见 README.md。
''')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/琉璃不灭.blend'))
