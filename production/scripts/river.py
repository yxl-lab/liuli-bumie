"""Outer Qinhuai. Water geometry, currents and small ripples in Blender.
Apply after grounds.build() in the corresponding exterior scene. No frame
handlers, external cache, Python auto-run setting or textures are needed.

The base mesh is the mean water level, for export. In Cycles, each travelling
wave is a pair of editable quadratures, animated with native simple drivers.
Temporal phase matches between the two scenes at all overlapping frames.
"""
from math import sin,cos
import bpy,bmesh
import numpy as np

LEVEL=-1.98
# Wave vector (radians/metre), angular speed (radians/s), height (m), phase.
SWELL=((.55,1.29,3.710,.020,.7),(-1.16,1.83,4.610,.011,4.1),(2.23,-1.87,5.345,.006,1.6))

def surface(old,modern):
    # Re-use the *actual* bank boundary vertices, including the narrowing
    # at the bridge. Remove exactly the previous strip to avoid z-fighting.
    d=old.data
    ids={i for i,m in enumerate(d.materials) if m and m.get("family")==10}
    bm=bmesh.new();bm.from_mesh(d)
    removing=[f for f in bm.faces if f.material_index in ids]
    assert removing,old.name
    edge={}
    for f in removing:
        for v in f.verts:
            x,y,z=v.co
            edge.setdefault(x,set()).add(y)
    bmesh.ops.delete(bm,geom=removing,context='FACES')
    bm.to_mesh(d);bm.free();d.update()
    old.name='秦淮 | 南北条石驳岸'+(' · 今日' if modern else ' · 明')
    # Nonuniform spacing outside the camera frustum. Sub-bank overlap
    # 16 cm meets the underwater portion of the battered retaining walls.
    x0=np.array(sorted(edge))
    x=np.unique(np.concatenate((x0,np.arange(-220,115.1,.5),np.arange(-300,188.1,2.))))
    lo=np.interp(x,x0,[min(edge[t]) for t in x0])-.16
    hi=np.interp(x,x0,[max(edge[t]) for t in x0])+.16
    ny=149
    uv=np.linspace(0.,1.,ny)[:,None]
    a=np.empty((ny,len(x),3),'f')
    a[:,:,0]=x[None,:]
    a[:,:,1]=(1-uv)*lo[None,:]+uv*hi[None,:]
    a[:,:,2]=LEVEL
    a=a.reshape(-1,3)
    v=np.arange(len(a),dtype='i').reshape(ny,-1)[:-1,:-1].ravel()
    # Smooth, consistently upward-facing quads.
    faces=np.stack((v,v+1,v+1+len(x),v+len(x)),axis=1)
    name='外秦淮 | '+('遗址公园' if modern else '长干里')+' · 三向行波'
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(a.tolist(),[],faces.tolist());mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    obj=bpy.data.objects.new(name,mesh);old.users_collection[0].objects.link(obj)
    obj.parent=old.parent;obj.matrix_basis=old.matrix_basis.copy()
    obj['water_level_m']=LEVEL
    obj['swell']='三组行波，单位米。风起、回水、横浪分别由一对形态键控制。'
    obj['clock']='t = (frame - 1) / 24。振幅和相位可在形态键驱动器中调整。'
    obj.shape_key_add(name='平均水位',from_mix=False)
    buf=a.copy()
    for j,(kx,ky,omega,amp,phi) in enumerate(SWELL):
        xi=kx*a[:,0]+ky*a[:,1]+phi
        for trig,shape,kind in [('cos',np.sin(xi),'正弦'),('sin',-np.cos(xi),'余弦')]:
            key=obj.shape_key_add(name=('风起','回水','横浪')[j]+' · '+kind,from_mix=False)
            key.slider_min=-1.;key.slider_max=1.
            buf[:,2]=LEVEL+amp*shape;key.data.foreach_set('co',buf.ravel())
            cv=key.driver_add('value')
            cv.driver.type='SCRIPTED';cv.driver.expression=f'{trig}((frame-1)*{omega}/24.0)'
    return obj

def shader(modern):
    name='河水 | '+('今日' if modern else '明')+' · 碧流与灯影'
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m['family']=10;m['radiance']=0.
    m.roughness=.070;m.metallic=0.
    m.diffuse_color=(.013,.060,.072,1)
    nd=m.node_tree.nodes
    nd.clear()
    def make(kind,label,x,y):
        n=nd.new('ShaderNode'+kind);n.name=n.label=label;n.location=(x,y)
        return n
    join=m.node_tree.links.new
    coord=make('TexCoord','河道坐标 · 米',-1230,180)
    # Drift in two directions. The low-amplitude evolving noise keeps the
    # capillary crests from sliding like a rigid texture over the geometry.
    def ripple(n,scale,vel,speed,y,dist):
        stretch=make('VectorMath',n+' · 方向',-1000,y);stretch.operation='MULTIPLY'
        join(coord.outputs['Object'],stretch.inputs[0]);stretch.inputs[1].default_value=scale
        drift=make('VectorMath',n+' · 漂移',-790,y);drift.operation='ADD'
        join(stretch.outputs[0],drift.inputs[0])
        for j,t in enumerate(vel):
            drift.inputs[1].driver_add('default_value',j).driver.expression=f'{t}*(frame-1)/24.'
        curr=make('TexNoise',n+' · 波纹',-570,y);curr.noise_dimensions='4D'
        curr.inputs['Scale'].default_value=1.
        curr.inputs['Detail'].default_value=1.84
        curr.inputs['Roughness'].default_value=.394
        curr.inputs['W'].driver_add('default_value').driver.expression=f'{speed}*(frame-1)/24.'
        join(drift.outputs[0],curr.inputs['Vector'])
        bump=make('Bump',n+' · 微表面',-300,y)
        bump.inputs['Strength'].default_value=.65
        bump.inputs['Distance'].default_value=dist
        join(curr.outputs['Fac'],bump.inputs['Height'])
        return bump
    r1=ripple('推涌',(.64,2.46,1),(-.17,.53),.153,340,.021)
    r2=ripple('潋滟',(2.04,7.45,1),(.42,-.88),.279,-140,.0038)
    join(r1.outputs[0],r2.inputs['Normal'])
    bs=make('BsdfPrincipled','水气界面 · 1.333',10,250)
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Metallic'].default_value=0.
    bs.inputs['Roughness'].default_value=m.roughness
    # Optically deep river. Integrated in-scattering approximated by a
    # blue-green diffuse lobe, not a view through the mesh to the sky below.
    bs.inputs['Transmission Weight'].default_value=0.
    join(r2.outputs[0],bs.inputs['Normal'])
    out=make('OutputMaterial','秦淮水面',365,250);join(bs.outputs[0],out.inputs[0])
    return m

def build(sc,i):
    assert i in (3,4)
    old=next(o for o in sc.objects if o.name.startswith('秦淮 | 水面与条石驳岸'))
    obj=surface(old,i==4)
    obj.data.materials.append(shader(i==4))
    print('WATER',sc.name,obj.name,len(obj.data.vertices),'verts',len(obj.data.polygons),'quads',flush=True)
    return obj
