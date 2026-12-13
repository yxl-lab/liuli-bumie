"""Apply the sixth iteration to the unmodified V5 master."""
import bpy,os,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];os.chdir(root);sys.path.insert(0,str(root/'scripts'))
import perform6,stabilize6,cast6,canopy6,groom6
master=next(s for s in bpy.data.scenes if s.name.startswith('00'))
assert not master.get("version6")
for sc in sorted(bpy.data.scenes,key=lambda s:s.name):
 if not sc.name.startswith(('02','03')):continue
 bpy.context.window.scene=sc
 i=int(sc.name[:2])
 perform6.enhance(sc,i)
 cast6.apply(sc);groom6.refine(sc)
 if i==3:canopy6.enhance(sc)
 sc.frame_set(sc.frame_start)
stabilize6.run()
bpy.context.window.scene=master
master['version6']=1
note=bpy.data.texts.get('开始阅读 · 项目说明')
if note:
 note.cursor_set(len(note.lines)-1,character=len(note.lines[-1].body))
 note.write('\n第六版  /  场景 02 与 03 保留前臂、手掌和手指骨架。查找「L3」编辑师傅面颈，「叶扇」与「细叶」编辑檐外枝叶。8段镜头独立平滑。合成与定稿渲染入口为 scripts/recapture.sh，详见 README。\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/琉璃不灭.blend'))
