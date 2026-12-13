"""Contemporary tower / cut eight.  The new vestibule, railings and light positions
are optical interpretations, not a survey of the contemporary monument."""
from pathlib import Path

def _replace(src, a, b):
    if src.count(a)!=1: raise ValueError('glass8: driver or material layout changed near '+a[:70])
    return src.replace(a,b,1)

def apply_driver(s):
    if 'behind8=' in s:return s
    # The former close-up occupied the reflection buffer. Keep that buffer
    # exclusively for water now. Use a second view of the ACTUAL opaque geometry
    # at film resolution, resolving its antialiasing before sampling the plate.
    s=_replace(s,' auto mirror=tex(fmt,mw,mh,use),mz=tex(MTLPixelFormatDepth32Float,mw,mh,use);',''' auto mirror=tex(fmt,mw,mh,use),mz=tex(MTLPixelFormatDepth32Float,mw,mh,use);
 const bool urban8=!gray && int(((float*)frames.contents)[15])==5;
 auto behind8=urban8?tex(fmt,w,h,use):stub;''')
    s=_replace(s,'[a setFragmentTexture:(mir?stub:mirror) atIndex:5];','''[a setFragmentTexture:(mir==0||mir==2?mirror:stub) atIndex:5];
 [a setFragmentTexture:(mir==0?behind8:stub) atIndex:7];''')
    s=_replace(s,'mir=(f>=3336&&f<3432)?2:1;', 'mir=1;')
    s=_replace(s,' auto enc=pass(color,depth,pd);',''' if(urban8){
    mir=2;auto g=pass(behind8,depth,pd);lit(g);paint(g,2);[g endEncoding];mir=0;
 }
 auto enc=pass(color,depth,pd);''')
    return s

def apply_shader(s):
    if 'transmitted8' in s:return s
    s=_replace(s,'texture2d<float> waveNorm [[texture(6)]]','texture2d<float> waveNorm [[texture(6)]],texture2d<float> transmitted8 [[texture(7)]]')
    a=s.index(' // The decorative layer lies inside')
    b=s.index(' float3 registered=',a)
    s=s[:a]+''' // For the second pass, remove both interfaces of each real glass panel.
 if(mirror==2 && k==7)return {float4(0,0,-1,1),p,a.n.xyz,a.p.xyz,a.p.w,mirror};
 float zBias=0.;
'''+s[b:]
    a=s.index(' bool plate=false;')
    b=s.index(' float2 uv=v.local.xz',a)
    s=s[:a]+s[b:]
    a=s.index('       // Reflected cool sky,')
    b=s.index('    }else col+=al*emit*',a)
    return s[:a]+Path(__file__).with_suffix('.metal').read_text()+s[b:]

def enhance(sc):
    import bpy,bmesh
    from kit import Geo,mat
    from tower import radial,ring
    from glass4 import beam,panel
    from math import pi,tan
    if sc.get('glass8'):return
    old=bpy.context.window.scene
    bpy.context.window.scene=sc
    orig=next(o for o in sc.objects if o.name.startswith('遗址保护塔 | 架空'))
    # Remove only the stack of horizontal closed disks, retaining risers,
    # inclined supports, uppermost rib cap, spire and the load-bearing core.
    bm=bmesh.new();bm.from_mesh(orig.data)
    drop=[]
    for f in bm.faces:
        z=[v.co.z for v in f.verts]
        if min(z)>.719 and max(z)<10.691 and max(z)-min(z)<.26:
            if orig.material_slots[f.material_index].material.get('family') in (3,7): drop.append(f)
    print('glass8 changed plinth panels',len(drop),flush=True)
    assert len(drop)>=450
    bmesh.ops.delete(bm,geom=drop,context='FACES')
    bm.to_mesh(orig.data);bm.free();orig.data.update()
    panes=[m for m in bpy.data.materials if m.name.startswith('塔翼 | 超白夹胶')]
    assert len(panes)==5
    for i,m in enumerate(panes+[bpy.data.materials['保护塔 | 夹层超白玻璃']]):
        bs=m.node_tree.nodes.get('Principled BSDF')
        m.metallic=0.
        m.roughness=.041+.005*i
        bs.inputs['IOR'].default_value=1.515
        bs.inputs['Roughness'].default_value=m.roughness
        bs.inputs['Transmission Weight'].default_value=.996
        bs.inputs['Base Color'].default_value=(.905+i*.003,.987,.997,1)
        bs.inputs['Metallic'].default_value=0
        m['ior8']=1.515
    lit=mat('映塔 | 暖白隐光','fed298',25,.265,.31,1.4)
    amber=mat('映塔 | 夹层光幕','f9aa5f',25,.44,.12,.61)
    trim=mat('映塔 | 抛光肋','a9ccdb',26,.146,.72)
    chrome=mat('映塔 | 银白灯柱','daedff',26,.186,.61,.41)
    dark=mat('映塔 | 暗银铝梃','405266',22,.273,.64)
    g=Geo();fr=Geo();ins=Geo()
    T=tan(pi/8)
    ring(fr,.721,14.925,.17,dark)
    ring(fr,7.38,14.935,.17,dark)
    ring(fr,7.55,15.016,.061,trim)
    ring(fr,7.611,14.936,.173,dark)
    ring(fr,10.54,8.52,.11,trim)
    for k in range(8):
        a=pi*k/4
        def p(r,q,z):return radial(a,r,z,q*T*r)
        def bar(f,b,q,w,h,m):beam(f,b,q,w,h,m,.008)
        for i in range(7):
            q=-1+i*2/7;v=q+2/7
            bar(fr,p(14.84,q,.84),p(14.84,q,7.39),.126,.139,dark)
            bar(fr,p(14.94,q,7.77),p(8.5,q,10.65),.098,.087,trim)
            for l,h in [(.895,4.71),(4.74,7.36)]:
                panel(g,p(14.81,q,l),p(14.81,v,l),p(14.81,v,h),p(14.81,q,h),panes[(k+i)%5],.024)
            panel(g,p(14.9,q,7.78),p(14.9,v,7.78),p(8.49,v,10.635),p(8.49,q,10.635),panes[(k+i+1)%5],.024)
            bar(fr,p(14.84,q,4.72),p(14.84,v,4.72),.08,.085,dark)
            bar(ins,p(10.58,q,1.),p(10.58,q,6.9),.143,.167,trim)
            if i%2:
                bar(ins,p(9.48,q,6.96),p(9.48,v,6.96),.23,.095,lit)
                bar(ins,p(7.69,q,1.2),p(7.69,v,1.2),.29,.121,lit)
            bar(ins,p(6.1,q,1.51),p(6.1,q,6.66),.58,.31,amber)
        for j in range(9):
            r=8.42-.5*j;z=10.7+j*7.416
            # Vertical channels picked out in split cool light, with a dark reveal.
            bar(fr,p(r+.076,-1,z+.47),p(r-.414,-1,z+7.37),.134,.101,chrome)
            rad=4.29-.194*j
            for h,w,m in [(.52,.18,dark),(.825,.11,lit),(1.69,.112,dark),(5.67,.16,dark),(6.51,.235,lit)]:
                bar(ins,p(rad,-1,z+h),p(rad,1,z+h),.13,w,m)
            for q in (-.97,-.62,.62,.97):
                bar(ins,p(rad,q,z+.81),p(rad,q,z+6.56),.091,.09,dark)
            for sign in (-1,1):
                bar(ins,p(rad-.012,.61*sign,z+1.73),p(rad-.012,-.61*sign,z+5.71),.08,.08,dark)
    for geom,name in [(g,'映塔 | 首层幕墙与坡顶'),(fr,'映塔 | 扣盖、铝梃与塔角竖肋'),(ins,'映塔 | 内筒光槽与廊柱')]:geom.build(name)
    sc['glass8']=True
    bpy.context.window.scene=old
