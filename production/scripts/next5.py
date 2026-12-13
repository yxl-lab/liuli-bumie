"""Non-destructive upgrade of the fourth cut or final step in a clean rebuild."""
from pathlib import Path
import bpy,numpy as np,sys,os
from mathutils import Vector
root=Path(__file__).resolve().parents[1];os.chdir(root);sys.path.insert(0,str(root/'scripts'))
import targets5,eaves5,acting5,neighborhood5,case5
def focus_camera(sc):
    if sc.get('lens5'): return
    # Evaluate just the lens track before changing any keys.
    ca=sc.camera.data;prev=sc.frame_current
    dof=ca.dof
    clips=[]
    for f in range(sc.frame_start,sc.frame_end+1):
        sc.frame_set(f)
        clips.append((f,*targets5.focus((f-1)/24,dof.focus_distance,ca.lens)))
    dof.use_dof=True;dof.aperture_blades=0;dof.aperture_ratio=1.
    for f,S,N in clips:
        dof.focus_distance=S;dof.aperture_fstop=N
        for prop in ('focus_distance','aperture_fstop'): dof.keyframe_insert(data_path=prop,frame=f,group='焦面与光圈')
    ca['focal_note']='35 mm format / 36 mm wide. Focus and f-number baked at 24 fps.'
    sc.frame_set(prev);sc['lens5']=1
    print('LENS V',sc.name,len(clips),min(t[1] for t in clips),flush=True)
def studio(sc,i):
    # Native Cycles long rim light and gold reflector. Metal has corresponding
    # angular light sources for close shots, independently shaded.
    def panel(name,loc,at,size,power,tint):
        data=bpy.data.lights.new(name,type='AREA');data.shape='RECTANGLE';data.size=size[0];data.size_y=size[1]
        data.energy=power;data.color=tint;ob=bpy.data.objects.new(name,data)
        folder=next((c for c in sc.collection.children if '相机' in c.name),sc.collection);folder.objects.link(ob)
        ob.location=loc;ob.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        return data
    if i==1:
        panel('釉光 | 顶部条形光',(-.08,-.25,1.635),(0,0,1.24),(.42,.041),.94,(.54,.83,1.))
        panel('釉光 | 琥珀侧板',(.28,-.19,1.2),(0,0,1.29),(.031,.27),.47,(1.,.49,.155))
    if i==2:
        panel('釉光 | 窑边窗光',(.51,-.31,1.98),(0,0,1.1),(.46,.09),6.21,(.47,.79,1.))
    if i==3:
        a=panel('釉光 | 翼角折返光',(-8.52,.33,44.94),(-7.65,-.6,44.28),(.17,1.44),14.,(.446,.715,1.))
        for f,S in [(1453,0.),(1489,14.),(1632,10.),(1760,0.)]:
            a.energy=S;a.keyframe_insert(data_path='energy',frame=f)
def ceramics():
    count=0
    for m in list(bpy.data.materials):
        if m.get('family') not in (1,13) or m.get('coat5') or not m.node_tree:continue
        nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
        if not bs:continue
        tc=next((n for n in nt.nodes if n.type=='TEX_COORD'),None)
        if not tc:continue
        def node(key,x,y,label):
            n=nt.nodes.new('ShaderNode'+key);n.location=(x,y);n.label=label;return n
        noise=node('TexNoise',-1050,-500,'浸釉厚薄');noise.inputs['Scale'].default_value=38.;noise.inputs['Detail'].default_value=5.;noise.inputs['Roughness'].default_value=.61
        nt.links.new(tc.outputs['Object'],noise.inputs['Vector'])
        ramp=node('ValToRGB',-722,-398,'凹处积色，凸面透胎')
        a,b=ramp.color_ramp.elements; a.position=.225;b.position=.756
        R,G,B=m.diffuse_color[:3]
        if G>R*1.3 and B>.47*R:
            a.color=(.52*R,.58*G,1.21*B,1.);b.color=(1.08*R,1.4*G,1.28*B,1.)
        else:
            a.color=(.79*R,.67*G,.57*B,1.);b.color=(1.13*R,1.12*G,1.12*B,1.)
        nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
        fl=node('LayerWeight',-715,-792,'斜向釉光')
        film=node('ValToRGB',-431,-735,'边缘映色')
        l,h=film.color_ramp.elements;l.color=(.95,.98,1.,1.);h.color=(.50,.82,.94,1.)
        for f,v in [(.37,(1.,.76,.52,1.)),(.68,(.63,.94,.85,1.)),(.85,(.62,.63,1.,1.))]:
            film.color_ramp.elements.new(f).color=v
        nt.links.new(fl.outputs['Facing'],film.inputs['Fac']);nt.links.new(film.outputs[0],bs.inputs['Coat Tint'])
        bs.inputs['Coat Weight'].default_value=.66 if m.get('family')==1 else .8
        bs.inputs['Coat IOR'].default_value=1.515;bs.inputs['Coat Roughness'].default_value=.133
        bump=next((n for n in nt.nodes if n.type=='BUMP'),None)
        if bump:
            bump.inputs['Strength'].default_value=.103
            nt.links.new(bump.outputs[0],bs.inputs['Coat Normal'])
        m['coat5']=True;count+=1
    print('GLAZES',count,flush=True)
def main():
    master=next(s for s in bpy.data.scenes if s.name.startswith('00'))
    for sc in sorted(bpy.data.scenes,key=lambda a:a.name):
        if not sc.name.startswith(('01','02','03','05')):continue
        i=int(sc.name[:2]);bpy.context.window.scene=sc
        if sc.get('pass5'):continue
        focus_camera(sc);studio(sc,i)
        if i==1:case5.wing(sc)
        if i in (2,3):acting5.enhance(sc,i)
        if i==3:
            eaves5.replace(sc);neighborhood5.enhance(sc,i)
        sc['pass5']=1
    ceramics()
    bpy.context.window.scene=master
    note=bpy.data.texts.get('开始阅读 · 项目说明')
    if note:
        note.cursor_set(len(note.lines)-1,character=len(note.lines[-1].body))
        note.write('\n第五版  /  镜头数据中有逐帧的焦平面与光圈曲线。主角衣袖形态键为手动塑形。寻找「量垂」与「水巷」。材质可调整凹处积色与边缘映色。\n')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/琉璃不灭.blend'))
if __name__=='__main__':main()
