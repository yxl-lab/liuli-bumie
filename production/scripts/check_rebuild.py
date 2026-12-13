import sys,bpy,os,numpy as np,json
from pathlib import Path
sys.path.insert(0,os.path.abspath('scripts'))
import film8
a=film8.compose()
current={'name':Path(bpy.data.filepath).parent.name}
for sc in bpy.data.scenes:
 if not sc.camera: continue
 meshes=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
 c=film8.S._source(sc)
 current[sc.name]=[len(meshes),sum(len(o.data.loop_triangles) for o in meshes),float(np.abs(c-a[sc.frame_start-1:sc.frame_end]).max())]
print(json.dumps(current,ensure_ascii=False),flush=True)
Path(sys.argv[-1]).write_text(json.dumps(current,ensure_ascii=False,indent=2))
