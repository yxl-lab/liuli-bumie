"""Upgrade the editable V7 master. Relative paths remain inside this edition."""
import bpy,sys,os
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1];os.chdir(root);sys.path.insert(0,str(root/'scripts'))
import film8,figure8,canopy8,glass8
S=film8.S
master,*scenes=sorted(bpy.data.scenes,key=lambda x:x.name)
assert len(scenes)==4 and master.frame_end==3600 and not master.get("edition8")
c=film8.compose()
marks=[(80,'日 · 凝视盘龙'),(86,'檐角 · 风至'),(92,'暮 · 一灯'),(98,'夜 · 盘龙釉'),(104,'铜铎余音'),(109,'长镜 · 从灯到城'),(116,'掠过廊柱'),(125,'塔影与秦淮'),(135,'古今同机位'),(139,'玻璃与钢梁'),(145,'片名')]
for sc in [master,*scenes]:
    for m in list(sc.timeline_markers):
        if m.frame>=1921 and not m.name.startswith('旁白'):sc.timeline_markers.remove(m)
    for t,label in marks:
        if sc.frame_start<=t*24+1<=sc.frame_end:sc.timeline_markers.new(label,frame=t*24+1)
    if sc==master:continue
    bpy.context.window.scene=sc;sc.frame_set(sc.frame_start)
    j=int(sc.name[:2])
    if j in (2,3):figure8.enhance(sc)
    if j in (3,5):canopy8.enhance(sc)
    if j==5:glass8.enhance(sc)
    S._bake(sc,c)
    assert np.allclose(S._source(sc),c[sc.frame_start-1:sc.frame_end],rtol=0,atol=.00002)
    sc.camera['edition8']=True
    sc.frame_set(sc.frame_start)
    print('SHOT',j,len(sc.objects),flush=True)
assert np.array_equal(S._source(scenes[2])[-96:],S._source(scenes[3])[:96])
import inspection8
inspection8.secondary()
master['edition8']=True
n=bpy.data.texts.get('开始阅读 · 项目说明')
n.clear();n.write("""琉璃不灭   ·   第八版   /   150 秒   ·   24 fps   ·   3840 × 2160
场景 00 是 VSE 母版，摄影机可从其他四个场景切换。第 1 帧对应零秒。
白天 1921 至 2064 帧绕瓦当移动。夜釉 2353、檐铎 2497。
从 2617 帧到片名保持连续运动。古今转换在 3241 至 3336 帧，改机位时两座塔同步修改。
当代结构搜索「映塔」，玻璃翼板搜索「塔翼」。手部与衣料绑定在作坊及营建场景。
旁白和环境声在 assets 下，字幕在 dubbing，时间线第八轨为画内字。
请保留 assets 和 blender 的相对路径。原生 Cycles 用于检查几何与机位。
正式影片由 Blender 求值后经 Apple Metal 渲染，灯光和后期路径见 README.md。
""")
bpy.context.window.scene=master;scenes[2].frame_set(2840);master.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/琉璃不灭.blend'),relative_remap=False)
