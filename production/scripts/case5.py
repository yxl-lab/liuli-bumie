"""A glass return in the museum case, hinged in local X. Family 32."""
import bpy
from pathlib import Path
from math import radians
def wing(sc):
    if next((o for o in sc.objects if o.get('caseglass5')),None):return
    mesh=bpy.data.meshes.new('展柜内衬 | 斜置净片')
    mesh.from_pydata([(0,y,z) for y,z in [(-.306,-.253),(.292,-.253),(.292,.39),(-.306,.39)]],[],[(0,1,2,3)])
    mesh.update()
    o=bpy.data.objects.new('釉光 | 白象侧影 · 反射面',mesh)
    finish=bpy.data.materials.new('斜置玻璃 · 微镀膜')
    finish.use_nodes=True;finish['family']=32;finish['radiance']=0
    finish.diffuse_color=(.53,.738,.79,1.)
    b=finish.node_tree.nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value=.067;b.inputs['IOR'].default_value=1.518
    b.inputs['Transmission Weight'].default_value=1.
    b.inputs['Base Color'].default_value=(.79,.954,.973,1.)
    o.data.materials.append(finish)
    o['caseglass5']=1;o.location=(-.243,0,1.34);o.rotation_euler.z=radians(-10)
    o.display_type='WIRE'
    next(c for c in sc.objects if c.name.startswith('展柜 · 玻璃')).users_collection[0].objects.link(o)
if __name__=='__main__':
    sc=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'))
    wing(sc)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).resolve().parents[1]/'blender/琉璃不灭.blend'))
