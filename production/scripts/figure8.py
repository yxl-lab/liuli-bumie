"""V8 craftsman detail. Apply at rest to the already-fitted V7 skin.
Keep the existing action, shape-key deltas, vertex indices and skin weights intact.
"""
import numpy as np

def ease(a,b,x):
    q=np.clip((x-a)/(b-a),0,1)
    return q*q*(3-2*q)

def bell(x):
    return np.exp(-x*x)

def coords(arr):
    v=np.empty((len(arr),3),np.float32)
    arr.foreach_get("co",v.ravel())
    return v

def sculpt(src,side,site,nail,data):
    # Millimetres on the artist's rest hand, independent of which side
    # of the brick he is working from. Functional support is at y<54.
    x=src[:,0]*side*1000-179+(233 if site else 228)
    y=-src[:,1]*1000-683
    z=src[:,2]*1000+36
    dx=np.zeros_like(x);dy=dx.copy();dz=dx.copy()
    # Keep the loaded nail beds and pads together. Taper softly towards
    # each distal phalanx. Model the extensor knuckles and insertions.
    if nail:
        dark=np.zeros(len(src),bool)
        for poly in data.polygons:
            if data.materials[poly.material_index].name=='工匠·关节纹':
                dark[list(poly.vertices)]=True
    for i,(end,top,delay,tip,thick) in enumerate([
            (133.8,25.5,68.,.75,.135),(124.8,1.9,72.,-2.3,.097),
            (131.8,-21.,67.,1.55,.125),(146.8,-40.8,65.,4.1,.165)]):
        if not site:end+=side*3;top+=side*1.32
        h=z-top-.035*(x-end-11)-2.84*ease(157,183,x)
        w=ease(18,48,y)*ease(195,171,x)
        r=np.abs(h)
        w*=ease(13.1,8.0,r)
        joint=end+(21 if i!=3 else 17)
        bend=x-joint-.067*h+.017*h*h
        safe=ease(48,59,y)
        dx+=w*tip*ease(178,end+4,x)*safe
        dz+=w*(-h*(thick+.10*bell((bend-9)/4.7)-.066*bell(bend/3.8))+
               [.63,.12,-.49,-.92][i]*ease(182,end,x))*safe
        crest=1.05*bell((bend-.91)/4.8)-.31*bell((bend+5)/3.9)
        fold=.62*bell((bend+.84)/1.37)+.41*bell((bend-1.75)/1.16)
        dy+=w*(crest-fold-.70*bell((bend+12)/10.))*ease(56,68,y)
        if nail:
            use=(y>41)&(r<8.5)&(abs(x-end-11)<9.2)&(~dark)
            # Elevate the free edge just past the cuticle. Width relative to the nail bed.
            u=(x-end-11)/7.;v=h/5.
            dx[use]+=(.79*u-.72-.21*v)[use]
            dz[use]+=(.69*v-.33*u)[use]
            dy[use]+=(.36-.57*u-.36*v*v)[use]
    if nail:
        # Old crease tubes drifted clear of the fourth knuckle on extension.
        # Bury them under the skin. The shallow folds above replace them.
        tucked=(y>28)&dark
        dy[tucked]-=.72*np.clip(y[tucked]-53,0,15)
        dx[tucked]-=.69*np.clip(x[tucked]-183,0,7)
    else:
        # Shape the metacarpals and extensor tendons across the hand.
        mask=ease(188,207,x)*ease(-101,-60,y)*ease(56,22,y)
        for j in range(4):
            axis=26.-22.*j+(.8+.52*(j-1.5))*.16*y
            tendon=z-axis-.077*y-.64*np.sin(y*.062+j)
            dx+=mask*(1.73*bell(tendon/4.8)-.6*bell((tendon-8.)/4.9))*bell((y+17)/49)
        dx+=mask*(-2.45*bell((z+4.)/28.)+.93*bell((z+6.)/6.)*bell((y+58.)/11.))
        # Fold the radial side of the thumb into the thenar pad.
        dx+=.81*bell((x-202)/11)*bell((y+34.)/13)*bell((z-8)/13)
    return np.stack([side*dx,-dy,dz],axis=1)*.001

def drape(src,side):
    # Directional folds under the bent elbow, falling away over the
    # upper arm. Cuff and shoulder fixed. Apply before gravity shape keys.
    x=src[:,0]-side*.179;y=-src[:,1];z=src[:,2]+.053
    r=np.hypot(x,z);angle=np.arctan2(z,x*side)
    w=ease(.028,.135,y)*ease(.517,.425,y)*ease(.034,.067,r)
    u=y+.012*np.sin(angle+side)+.017*np.cos(2*angle+3.7*y+side)
    crumple=(.0026*np.cos(4*angle+7*y+1.1*side)+
             .0028*np.sin(77*u+2*np.sin(angle))-.0032*bell((u-.322)/.014))
    return (np.stack([x,x*0,z],axis=1)*(w*crumple/np.maximum(.01,r))[:,None]).astype('f')

def enhance(sc):
    idx=int(sc.name[:2])
    if idx not in (2,3):return
    count=0
    for ob in sc.objects:
        n=ob.name
        if not n.startswith(('工匠 | 屈指与虎口 · ','工匠 | 甲床与纹理 · ','工匠 | 连袖 · ')):continue
        if ob.get('figure8'):continue
        side=1 if '· L' in n else -1
        data=ob.data
        v=coords(data.vertices)
        if '连袖' in n:delta=drape(v,side)
        else:delta=sculpt(v,side,idx==3,'甲床' in n,data)
        assert np.isfinite(delta).all() and abs(delta).max()<.018
        if data.shape_keys:
            for block in data.shape_keys.key_blocks:
                q=coords(block.data)+delta
                block.data.foreach_set('co',q.astype('f').ravel())
        data.vertices.foreach_set('co',(v+delta).astype('f').ravel())
        data.update()
        ob['figure8']='V8 · extensor relief, knuckle folds, nail profile and sleeve drape'
        count+=1
        print('Figure8',sc.name,ob.name,len(v),float(abs(delta).max()),flush=True)
    assert count in (0,6),count

# All patches below target the V7 Metal master. Keep scene 2, scene 3
# and the same hand's data in Blender aligned through its rest position.
def apply_shader(s):
    if '// atelier fabric v8' in s:return s
    old='      float2 warp=(uv+'
    i=s.index(old)
    j=s.index('    }else if(k==5)',i)
    s=s[:i]+'''      // atelier fabric v8
      if ((sc==2 || (sc==3 && t<42.)) && dist<7.5) {
          // Broken twill picked up in the highlight. Integrate warp and weft
          // separately across a pixel to avoid the old crosshatch moire.
          float2 fibre8=(v.local.xz+float2(.326,-.837)*v.local.y);
          float2 w8=3160.*(fibre8+float2(.00072*soot,.00054*tex));
          float2 span8=fwidth(w8);
          float2 threads8=sin(w8)*(1.-smoothstep(float2(.85),float2(2.68),span8));
          float2 slub8=float2(fibre8.x+.0018*soot,fibre8.y+.0032*tex);
          float nap8=.52*noise(slub8*float2(675.,44.))+.48*noise(slub8*float2(36.,410.));
          float flute8=threads8.y+.43*threads8.x+.38*threads8.x*threads8.y;
          float ash8=smoothstep(.63f,.88f,.53*grit+.47*soot);
          al=mix(al,a.color.rgb,.28)*(.827+.32*nap8+.088*flute8);
          al+=float3(.044,.038,.029)*ash8;
          if(sc==2 && a.color.b>a.color.r)al*=float3(.72,.91,1.);
          if(sc==3 && a.color.r>a.color.b)al*=float3(.74,.91,1.08);
          N=normalize(N+seed*(.064*flute8+.134*(nap8-.5)));
          rough=clamp(rough+.05*nap8,.65,.97);
      } else {
'''+s[i:j]+'''      }
'''+s[j:]
    anchor=' float3 F=mix(float3(.044),al,metal),base=al*(1.-metal*.79),col;'
    i=s.index(anchor)
    s=s[:i]+''' bool artisan8=(sc==2 || (sc==3 && t<42.)) && dist<7.5;
 bool skin8=artisan8 && k==5 && a.color.r>.1;
 bool nail8=skin8 && a.color.g>.178 && v.local.y<-.51;
 float pore8=0.;
 if(skin8){
    // Local scale in millimetres. The two principal directions differ,
    // reducing stretching over the outside of a curled finger.
    float3 mm8=v.local*1000.;
    float2 freckle8=mm8.xz+float2(-.643,.338)*mm8.y;
    float2 del8=fwidth(freckle8);
    float fine8=1.-smoothstep(.89f,2.33f,max(del8.x,del8.y));
    float oil8=noise(.16*freckle8)-.5;
    pore8=(noise(1.574*freckle8)-.5)*fine8;
    float dust8=smoothstep(.64f,.84f,.51*fbm(freckle8*.16)+.49*noise(freckle8*.41));
    float3 pigment8=mix(a.color.rgb,al,.49);
    al=pigment8*float3(.94,1.157,1.311);
    al*=1.+oil8*.094+.116*pore8;
    al=mix(al,float3(.346,.233,.135),dust8*.46);
    float3 relief8=float3(pore8,noise(1.43*freckle8)*fine8-.5*fine8,oil8);
    N=normalize(N+.095*relief8);
    rough=.487+.074*oil8+.137*dust8;
    if(nail8){
       al=mix(al,float3(.408,.239,.162),.35);
       float fleck8=sin(mm8.z*6.71+.19*mm8.x);
       N=normalize(N+seed*.015*fleck8*fine8);rough=.358+.057*oil8;
    }
 }
'''+s[i:]
    i=s.index(' return float4(max(col,0.),coverage);')
    s=s[:i]+''' if(artisan8 && (skin8 || k==4)){
    // Window to camera-right in the kiln, soft open sky from the left
    // at the door. The fire is retained as backlight, not frontal wash.
    float3 key8=sc==2?normalize(float3(.75,-.32,.62)):normalize(float3(-.22,-.65,.782));
    float3 V8=normalize(E+key8);
    float facing8=saturate(dot(E,N));
    float d8=dot(N,key8);
    float wrap8=saturate(.32+.68*d8);
    float rim8=pow(1.-facing8,2.77f);
    float3 sky8=sc==2?float3(.857,1.08,1.29):float3(.754,.914,1.065);
    if(skin8){
       float3 kiln8=sc==2?normalize(float3(-.84,.52,.14)):normalize(float3(-.78,.46,.45));
       float back8=saturate(dot(N,kiln8));
       float sheen8=pow(saturate(dot(N,V8)),nail8?77.f:38.f)*wrap8;
       float bias8=sc==2?.735:.604;
       float3 diff8=al*(.099+.307*wrap8*wrap8)*sky8;
       diff8+=al*float3(.57,.183,.066)*back8*(sc==2?1.:.45);
       // Integrate the broad red lobe on the terminator and add a tight
       // oily glint on the dorsal side and a cooler reflection on keratin.
       float trans8=wrap8*(1.-wrap8);
       float3 term8=al*float3(.266,.092,.039)*trans8;
       float3 wax8=sky8*sheen8*(nail8?.142:.062)*(.97+.26*pore8);
       col=col*bias8*float3(.96,1.04,1.09)+diff8+term8+wax8;
       col+=float3(.166,.057,.019)*rim8*back8;
       if(sc==2)col+=al*float3(.043,.054,.074);
    }else{
       float3 grazing8=sky8*rim8*(.035+.116*wrap8);
       col=col*.795+al*(.035+.273*wrap8*wrap8)*sky8+grazing8;
    }
 }
'''+s[i:]
    # Concentrate shadow texels around the brick instead of the entire courtyard.
    left=' else if(sc==3&&t>=62.&&t<80.) {p-='
    if left in s:
        s=s.replace(left,''' else if(sc==3 && t>=35. && t<42.){p-=float3(-7.68,-1.16,3.15);radius=4.1;l=sun(t);}
'''+left,1)
    return s
