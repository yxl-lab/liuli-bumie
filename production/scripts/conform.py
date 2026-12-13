"""Blender native scene edit using the same global timeline as the film.
Run with the generated .blend open, in background mode.
"""
import bpy,os,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
os.chdir(root)
name='00 琉璃不灭 · 剪辑母版'
scenes=sorted([s for s in bpy.data.scenes if s.name!=name],key=lambda a:a.name)
assert len(scenes)==4
bpy.context.window.scene=scenes[2]
if bpy.data.scenes.get(name):bpy.data.scenes.remove(bpy.data.scenes[name])
# Match the day-night intent of the release in the native Cycles scenes too.
for j,s in enumerate(scenes):
    nt=s.world.node_tree
    nt.nodes.clear()
    bg=nt.nodes.new('ShaderNodeBackground');bg.location=(330,0)
    out=nt.nodes.new('ShaderNodeOutputWorld');out.location=(620,0)
    nt.links.new(bg.outputs[0],out.inputs[0])
    if j<=1:
        bg.inputs[0].default_value=(.016,.028,.041,1) if j==0 else (.044,.024,.018,1)
        continue
    xyz=nt.nodes.new('ShaderNodeTexCoord');xyz.location=(-1250,50)
    maps=[]
    for i,path in enumerate(sorted((root/'assets').glob('*.hdr'))):
        n=nt.nodes.new('ShaderNodeTexEnvironment');n.location=(-670,180-i*350)
        n.image=bpy.data.images.load(str(path),check_existing=True)
        if not n.image.packed_file:n.image.pack()
        n.image.filepath='//../assets/'+path.name
        mapping=nt.nodes.new('ShaderNodeMapping');mapping.location=(-1000,180-i*350)
        mapping.inputs[2].default_value[2]=2.96-i*.066
        nt.links.new(xyz.outputs['Generated'],mapping.inputs[0])
        nt.links.new(mapping.outputs[0],n.inputs[0]);maps.append(n)
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-286,0)
    tint=nt.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.;tint.location=(11,0)
    nt.links.new(maps[0].outputs[0],mix.inputs[1]);nt.links.new(maps[1].outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],tint.inputs[1]);nt.links.new(tint.outputs[0],bg.inputs[0])
    for t,blend,rgb,v in [(35,0.,(1.,.99,.97),.98),(61,0.,(1.,.99,.97),.98),(77,1.,(1.,.65,.43),.246),(88,.24,(.26,.47,.8),.057),(105,.24,(.19,.38,.6),.046)]:
        for socket,val in [(mix.inputs[0],blend),(tint.inputs[2],(*rgb,1)),(bg.inputs[1],v)]:
            socket.default_value=val
            socket.keyframe_insert(data_path='default_value',frame=1+24*t)
for m in bpy.data.materials:
    if m.get('family')==11 and m.get('radiance',0):
        bs=m.node_tree.nodes.get('Principled BSDF');em=bs.inputs['Emission Strength']
        if m.name.startswith('江南'):
            for t,amount in [(72,0),(87,m['radiance'])]:
                em.default_value=amount;em.keyframe_insert(data_path='default_value',frame=t*24+1)
        if m.name.startswith('灯影'):
            bs.inputs['Base Color'].default_value=(.067,.019,.005,1)

sc=bpy.data.scenes.new(name);sc.frame_start=1;sc.frame_end=2760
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
        key(st,'blend_alpha',0.,2401);key(st,'blend_alpha',1.,2496)
        key(st,'blend_alpha',1.,2731);key(st,'blend_alpha',0.,2759)
    for x in s.timeline_markers:sc.timeline_markers.new(x.name,frame=x.frame)
card=seq.strips.new_image('琉璃不灭 · 中英片名',str(root/'assets/title.png'),5,2642)
card.frame_final_duration=119;card.blend_type='ALPHA_OVER';card.directory='//../assets/'
for f,a in [(2642,0.),(2669,1.),(2731,1.),(2759,0.)]:key(card,'blend_alpha',a,f)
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
sc.frame_set(1);scenes[2].frame_set(1393)
n=bpy.data.texts.get('开始阅读 · 项目说明') or bpy.data.texts.new('开始阅读 · 项目说明')
n.clear();n.write('''琉璃不灭   /   The Light That Never Died
24 fps   ·   115 s   ·   3840 × 2160
场景 00 用视频序列编辑器查看全片结构、四条活场景、片名、人声、环境声与第八通道中文字幕。
第 1489 / 1633 / 1777 帧分别为瓦当、铜铎和灯盏。第 2497 帧是现代塔翼板莲纹。
工坊和营建分别有一套工匠骨架，手部与衣袖为变形网格。
在两座塔的外景里，搜索「三向行波」可修改外秦淮水面的六个形态键。
字幕时序见 dubbing/narration.srt，排版见 scripts/captions.py。
场景 01 / 02 / 03–04 / 05 独立使用。数字小键盘 0 切换摄影机，Home 查看全景。
第 1 帧为 00:00。两座塔位于同一原点，第 2401–2496 帧按同一轨迹交叠。
另存后编辑。母版内置的是原生场景剪辑，F12 使用 Cycles，其世界、反射、布光与正式电影调色不同。
请保持 blender 与 assets 文件夹的相对位置。电影使用 scripts/export.py 读取这里的四场模型与相机，再以 light.metal 渲染。
完整放映请看 deliverables/琉璃不灭.mp4。史实选择与艺术推演见 README.md。
''')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/琉璃不灭.blend'))
