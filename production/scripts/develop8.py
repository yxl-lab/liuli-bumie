"""Generate the V8 shader in place from the stock V7 source and small, reviewable changes."""
from pathlib import Path
import figure8,canopy8,glass8,film8
d=Path(__file__).resolve().parent
def src(n):return (d/'base7'/n).read_text()
def put(n,s):(d/n).write_text(s)
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
s=glass8.apply_driver(src('metal.mm'))
s=change(s,'0,360,840,1008,1152,1296,1920,2064,2208,2352,2544,2688,2808,2952,3336,3600',','.join(str(24*q) for q in film8.CUTS))
s=s.replace('(f>=1896&&f<=2544)','(f>=1896&&f<=2353)')
s=change(s,' for(int f=start;f<end;f+=step){@autoreleasepool{',"""
 vector<char> selection8(e,1);bool proof8=false;
 if(const char *z=getenv("LIULI_FRAMES")){
    proof8=true;fill(selection8.begin(),selection8.end(),0);
    string raw8(z);size_t a8=0;
    while(a8<raw8.size()){
       auto b8=raw8.find(',',a8);
       int frame8=stoi(raw8.substr(a8,b8-a8));
       if(frame8>=s&&frame8<e)selection8[frame8]=1;
       if(b8==string::npos)break;a8=b8+1;
    }
 }
 for(int f=start;f<end;f+=step){@autoreleasepool{
 if(!selection8[f])continue;""")
s=s.replace('if(!gray && (!count ||','if(!gray && (proof8 || !count ||')
put('metal.mm',s)
s=src('optics5.metal')
# Shutter priority for the close end of the west eave. Keep the incised bands sharp.
s=change(s,'float span6=min(10.5f*w/3840.f,speed*.245f);','''bool onTile8=cam.fwd.w==3 && cam.eye.z>41. && cam.eye.z<45.3 && cam.eye.x> -10. && cam.eye.x< -7.8;
       float span6=onTile8?min(3.6f*w/3840.f,speed*.267f):min(11.f*w/3840.f,speed*.298f);''')
put('optics5.metal',s)
s=glass8.apply_shader(canopy8.apply_shader(figure8.apply_shader(src('light.metal'))))
# Illuminate translucent edges at night. The sky remains nearly fixed during the
# night crane but gusts, lamp filaments and candle flicker must run in real time.
s=change(s,'float3 sun(float t)', '''float live8(float t){return (t>=88. && t<90.)?90.+(t-90.)*13.5:t;}
float3 sun(float t)''')
s=change(s,'float wind8=.094','t=live8(t);float wind8=.094')
s=change(s,'float flutter=.91+.057*sin(11*t+floor(p.z)*4)+.037*sin(21*t+p.y);','float windTime8=live8(t);float flutter=.935+.041*sin(11*windTime8+floor(p.z)*4)+.024*sin(21*windTime8+p.y);')
s=s.replace('sin(8.2*t)','sin(8.2*windTime8)').replace('sin(20.41*t)','sin(20.41*windTime8)').replace('cos(8.9*t)','cos(8.9*windTime8)')
s=change(s,'float w7=.936+.034*sin(9.1*t)+.022*sin(11.74*t);','float w7=.936+.034*sin(9.1*live8(t))+.022*sin(11.74*live8(t));')
s=change(s,'// Long moon bounce','float3 saved8=col;\n        // Long moon bounce')
s=change(s,'    }\n    // FILE hearth5','''        // As the crane clears the eave, the local bounce tapers away.
        if(k==13 || k==15){
           float3 glancing8=normalize(float3(-.75,-.61,.31));
           float3 steel8=normalize(float3(-.41,.92,.14));
           float3 lineLight8=float3(.102,.46,.74)*softCard5(R,steel8,float3(0,0,1.),.44,.055,.034)
                            +float3(1.,.418,.131)*softCard5(R,glancing8,float3(0,1.,.09),.058,.63,.049);
           col+=lineLight8*(.083+.32*rim7)*(.67+.33*sqrt(al));
        }
        col=mix(col,saved8,smoothstep(9.7f,15.85f,length(c.eye.xy)));
    }
    // FILE hearth5''')
s=change(s,'    // Suppress studio reflections','''    // Warm soffit reflected against a cooler sky. Keep the oxide colour deep
    // between specular glints. Extra highlights are seen only on the fired glaze.
    float cos8=saturate(dot(N,E));
    float edge8=pow(1.-cos8,3.f);
    float3 r8=reflect(-E,N);
    float3 panel8=normalize(sc==3?float3(-.66,-.71,.24):float3(.66,-.71,.24));
    float3 ribbon8=normalize(sc==3?float3(-.76,.57,.33):float3(-.44,-.87,.33));
    float fine8=softCard5(r8,panel8,float3(0,0,1.),.66,.026,.026+rough*.21);
    float long8=softCard5(r8,ribbon8,float3(.72,.66,.16),.36,.036,.031+rough*.17);
    float hue8=saturate(a.color.g/(a.color.r+.03)-.72);
    float coat8=(1.-crack5*.71)*(.37+.6*pool5)*(.71+.72*edge8);
    col*=float3(.984,.982,.956)-hue8*float3(.09,.024,.059);
    col+=coat8*(float3(1.11,.591,.215)*fine8+float3(.29,.61,1.)*long8)*(.29+.13*hue8);
    // Suppress studio reflections''')
# Slight diffusion on the warm lamps only, with preserved density in blue shadows.
s=change(s,'rgb+=glow*(sc<=2?.014:.016+.011*smoothstep(71.f,86.f,t));','''rgb+=glow*(sc<=2?.012:.014+.008*smoothstep(71.f,86.f,t));
 if(sc==3 && t>=88.){
     float mid8=smoothstep(9.f,38.f,z)*(1.-smoothstep(80.f,150.f,z));
     float offset8=clamp(1.-uv.y,.0f,1.f);
     rgb*=mix(float3(1.),float3(.92,.966,1.028),mid8);
     rgb+=float3(.007,.009,.013)*mid8*offset8;
     rgb+=float3(.006,.002,.001)*saturate(glow.r-glow.b);
 }''')
s=s.replace('ao*.072','ao*.081')
put('light.metal',s)
# Filter unresolved wave normals along the projected pixel footprint.
s=s.replace('float2 slope=wave.xy*.79-detail*1.09-fine*.83-.62*churn;', '''float footprint8=max(length(dfdx(p.xy)),length(dfdy(p.xy)));
          float envelope8=1.-.65*smoothstep(.15f,1.52f,footprint8);
          float2 slope=wave.xy*.79-(detail*1.09+fine*.83+.62*churn)*envelope8;''')
s=s.replace('float3 ref=mirror.sample(lin,uv+off).rgb*.52;','''float3 ref=mirror.sample(lin,uv+off).rgb*.30;
          ref+=.11*mirror.sample(lin,uv+off+float2(-.0015,.0051)).rgb;
          ref+=.11*mirror.sample(lin,uv+off+float2(.0015,-.0051)).rgb;''')
s=s.replace('float3 glow=0;', 'float3 glow=0;')
put('light.metal',s)
# Follow the warm light onto the ear before the object-space match.
s=change(s,'rgb*=float3(.86,.909,.95);','''rgb*=float3(.86,.909,.95);
    float transfer8=smoothstep(34.26f,34.98f,t);
    rgb*=mix(float3(1.),float3(1.24,1.135,1.012),transfer8);
 }
 if(sc==3 && t<35.8){
    rgb*=mix(float3(.796,.853,.94),float3(1.),smoothstep(35.f,35.71f,t));''')
put('light.metal',s)
# Sheen on window frames and broad, gently bowed sources on the laminated glass.
s=change(s,'          col=shade8+env8+flank8*ice8*(.021+.21*view8);','''          float inspection8=1.-smoothstep(28.f,127.f,dist);
          float panelAngle8=atan2(R.x,R.y)+.008*sin(p.z*1.73)+.012*sin(3.41*u8);
          float taper8=(1.-smoothstep(.0f,.64f,abs(R.z-.098)));
          float stripe8=exp(-abs(sin(2.7*panelAngle8+.67+.091*R.z))*17.);
          float streak8=exp(-abs(R.z+.074+.016*sin(2.4*panelAngle8)) * 21.);
          float soft8=pow(abs(cos(2.72*panelAngle8+.55)),5.f);
          float baseSky8=.29+.71*smoothstep(-.42f,-.01f,R.z);
          env8+=ice8*(soft8*.106+stripe8*.189)*taper8*(.06+inspection8*.94)*baseSky8;
          env8+=fire8*streak8*(.006+.115*inspection8)*(.18+.82*soft8);
          float cover8=inspection8*(.33+.67*soft8);
          col=shade8*(1.-cover8*.33)+env8+flank8*ice8*(.021+.21*view8);''')
s=change(s,'          col*=.74+.26*axis8;', '''          col*=.74+.26*axis8;
          float br8=softCard5(R,normalize(float3(-.27,.82,.23)),float3(.0,.0,1.),.54,.096,.087);
          float gr8=softCard5(R,normalize(float3(-.94,-.24,.07)),float3(.0,.0,1.),.64,.076,.059);
          float sr8=smoothstep(-.21f,.76f,R.z);
          float close8=1.-smoothstep(28.f,154.f,dist);
          col*=1.-close8*(.47-.32*rise8);
          col+=metal8*(ice8*(.19*br8+.06*sr8)+fire8*(.16*gr8+.058*trim8))*(.23+.77*close8);''')
put('light.metal',s)
