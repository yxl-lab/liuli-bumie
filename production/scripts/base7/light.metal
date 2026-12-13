#include <metal_stdlib>
using namespace metal;
struct Vertex {float4 p,n;};
struct Camera {float4 eye,right,up,fwd;float4x4 obj[1];};
struct Vary {float4 pos [[position]];float3 p,n,local;float mat [[flat]];int passID [[flat]];};
struct Material {float4 color,props;};
constant float pi=3.14159265;
float hash(float2 p){float3 q=fract(p.xyx*float3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}
float noise(float2 p){
 float2 i=floor(p),f=fract(p);f=f*f*(3-2*f);
 return mix(mix(hash(i),hash(i+float2(1,0)),f.x),mix(hash(i+float2(0,1)),hash(i+1),f.x),f.y);
}
float fbm(float2 p){
 float a=noise(p)*.53;p=float2(p.x-p.y,p.x+p.y)*1.46;
 a+=noise(p)*.265;p=float2(p.x-p.y,p.x+p.y)*1.52;
 return a+.135*noise(p)+.07*noise(p*2.19);
}
float crack(float2 p){
 float2 i=floor(p),f=fract(p);float a=5,b=5;
 for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++){
 float2 o=float2(j,k);float2 d=o-f+float2(hash(i+o),hash(i+o+3.7));float h=dot(d,d);
 b=min(b,max(h,a));a=min(a,h);}
 return sqrt(b)-sqrt(a);
}
float3 sun(float t){return normalize(float3(-.91,-.43+.59*smoothstep(64.f,83.f,t),.67-.64*smoothstep(61.f,81.f,t)));}
float3 lpos(float3 p,float sc,float t){
 float3 l;float radius;
 if(sc==1){p-=float3(0,0,1.27);radius=.34;l=normalize(float3(-.32,-.25,.57));}
 else if(sc==2){p-=float3(-.63,0,1);radius=2.36;l=normalize(float3(.49,-.5,.74));}
 else if(sc==3&&t>=62.&&t<80.) {p-=float3(-6.9,-1.77,44.25);radius=4.3+7.7*smoothstep(77.f,80.f,t);l=sun(t);}
 else {p.z-=29;radius=96;l=sun(t);}
 float3 x=normalize(cross(l,float3(0,0,1))),y=cross(x,l);
 return float3(dot(p,x)/radius,dot(p,y)/radius,.5+dot(p,l)/radius*.37);
}
vertex float4 cast(uint i [[vertex_id]],device const Vertex *v [[buffer(0)]],device const Camera &c [[buffer(1)]],device const Material *mt [[buffer(2)]]){
 Vertex a=v[i];float4x4 m=c.obj[int(a.n.w)];float3 p=(m*float4(a.p.xyz,1)).xyz;
 int k=int(mt[int(a.p.w)].color.w);
 if(k==7||k==6||(c.fwd.w==1&&p.z>1.7))return float4(0,0,-5,1);
 return float4(lpos(p,c.fwd.w,c.up.w),1);
}
// Analytic reconstruction of Blender shape keys. XY is the horizontal slope.
float3 swell(float2 p,float t) {
    float3 a=float3(.55*p.x+1.29*p.y+.7,-1.16*p.x+1.83*p.y+4.1,2.23*p.x-1.87*p.y+1.6)-float3(3.710,4.610,5.345)*t;
    float3 amp=float3(.020,.011,.006),v=cos(a)*amp;
    return float3(dot(v,float3(.55,-1.16,2.23)),dot(v,float3(1.29,1.83,-1.87)),dot(sin(a),amp));
}
vertex Vary draw(uint i [[vertex_id]],device const Vertex *v [[buffer(0)]],device const Camera &c [[buffer(1)]],device const Material *mt [[buffer(2)]],constant int &mirror [[buffer(3)]],device const float4 *rest6 [[buffer(4)]],constant uint2 &limits [[buffer(5)]]){
 Vertex a=v[i];float4x4 m=c.obj[int(a.n.w)];float3 p=(m*float4(a.p.xyz,1)).xyz;
 int k=int(mt[int(a.p.w)].color.w);float t=c.up.w;
 if(k==6){p.x+=.024*sin(18*p.z+14*t+p.y*22);p.z+=.048*sin(8*t+15*p.x+p.y*8);}
 if(k==9)p.xy+=.031*saturate(p.z*.25)*float2(sin(t*1.62+p.x*.8+p.y),cos(t*2+p.z));
 if(k==7&&c.fwd.w!=5)p.z-=5000;
 if(k==10 && p.z< -1.94)p.z+=swell(p.xy,t).z;
 float3 mp=p;
 if(mirror>=3){
    if (k!=1 && k!=8)return {float4(0,0,-1,1),p,a.n.xyz,a.p.xyz,a.p.w,mirror};
    float4x4 m5=c.obj[mirror-3];float3 normal5=normalize(m5[0].xyz);
    mp-=normal5*(2.*dot(p-m5[3].xyz,normal5));
 }
 if(mirror==1)mp.z=(k==10)?-6000.:-3.96-p.z;
 float3 d=mp-c.eye.xyz;float w=dot(d,c.fwd.xyz),l=c.eye.w/18.;
 // The decorative layer lies inside the two faces of the laminate. Resolve it
 // before the near interface in the single-depth print pass.
 float zBias=(k==24 && mt[int(a.p.w)].props.z<1. && c.fwd.w==5 && t>=104. && t<108.) ? .025/max(.25f,w) : 0.;
 float3 registered=a.p.xyz;
 if(i>=limits.x && i<limits.y){
     float4 anchor6=rest6[i-limits.x];
     if(anchor6.w>0.)registered=anchor6.xyz;
 }
 return {float4(dot(d,c.right.xyz)*l,dot(d,c.up.xyz)*l*1.77777778,.003*(1.+zBias),w),p,(m*float4(a.n.xyz,0)).xyz,registered,a.p.w,mirror};
}
constexpr sampler lin(filter::linear,address::clamp_to_edge);
constexpr sampler smp(filter::linear,address::clamp_to_edge,compare_func::greater_equal);
float occl(depth2d<float> sh,float3 p,float sc,float t,float ndl){
 float3 q=lpos(p,sc,t);
 if(max(abs(q.x),abs(q.y))>.999||q.z<=0||q.z>=1)return 1;
 float2 uv=q.xy*float2(.5,-.5)+.5;float dp=1./sh.get_width(),r=1.12*dp;
 float bias=(.46+1.35*(1.-saturate(ndl)))*dp;
 float sum=0;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
 sum+=sh.sample_compare(smp,uv+r*float2(i,j),q.z+bias);
 return sum/9;
}
constexpr sampler envs(filter::linear,address::repeat);
float3 sky(float3 dir,float t,texture2d<float> air,texture2d<float> dusk){
 float h=saturate(dir.z);
 float u=atan2(dir.y,dir.x)/(2*pi);
 float v=.5-asin(h)/pi;
 float2 uv=float2(u+.026-.000126*t, .497-.484*pow(1.-v*2.,1.17f));
 float3 cloud=air.sample(envs,uv).rgb;
 float3 sunset=dusk.sample(envs,float2(u+.044-.000085*t,.493-.5*pow(1.-v*2.,.93f))).rgb;
 float3 day=cloud*float3(.277,.371,.485);
 day*=mix(float3(.72,.841,1.07),float3(1.286,1.097,.944),smoothstep(.67f,2.36f,cloud.r));
 float3 gold=sunset*float3(.47,.28,.185)*(.75+.25*min(cloud,2.));
 float w=pow(saturate(dot(dir,sun(t))),12.f);
 gold+=float3(2.42,.53,.092)*w*exp(-h*1.8);
 float3 c=mix(day,gold,smoothstep(61.f,77.f,t));
 float3 dark=mix(float3(.048,.089,.157),float3(.009,.028,.074),pow(saturate(h*1.74),.5f));
 dark*=mix(float3(.65),min(cloud*float3(.9,.67,.56),1.65),.46);
 float rimSky5=(1.-smoothstep(100.f,108.f,t));
 dark+=float3(.016,.031,.051)*rimSky5*exp(-h*3.77);
 dark+=rimSky5*float3(.036,.012,.004)*exp(-abs(h-.061)*20.)*min(1.f,sunset.g*1.3f);
 dark+=float3(.045,.019,.013)*pow(saturate(sunset.r*.53),3.f)*exp(-h*6.);
 dark+=float3(.083,.038,.025)*exp(-abs(h-.044)*9.43)*pow(saturate(dot(dir,normalize(float3(.97,-.35,.08)))),6.f)*(1.-smoothstep(95.f,104.f,t));
 dark*=mix(float3(1.),float3(.55,.96,.91),smoothstep(99.9f,109.f,t));
 return mix(c,dark,smoothstep(76.f,88.f,t))*(1.-.29*smoothstep(100.f,107.f,t));
}
float3 spec(float3 n,float3 E,float3 L,float rough,float3 F){
 float3 H=normalize(E+L);float d=saturate(dot(n,H));
 float k=rough*rough;float m=k*k;
 float l=1+d*d*(m-1.);
 float3 f=F+(.9-F)*pow(1.-saturate(dot(E,H)),5.f);
 return (.19*m/(l*l+.00001))*f;
}
float3 localLight(float3 L,float3 lum,float3 al,float3 F,float3 n,float3 E,float r){
 float ll=dot(L,L);L*=rsqrt(ll+.00001);float d=saturate(dot(n,L));
 return lum*(al*d+spec(n,E,L,r,F)*smoothstep(0.f,.16f,d))/(ll+.049);
}
// FILE city7
// FILE enamel5
fragment float4 surface(Vary v [[stage_in]],device const Material *m [[buffer(0)]],device const Camera &c [[buffer(1)]],depth2d<float> sh [[texture(0)]],texture2d<float> air [[texture(3)]],texture2d<float> dusk [[texture(4)]],texture2d<float> mirror [[texture(5)]],texture2d<float> waveNorm [[texture(6)]]){
 Material a=m[int(v.mat)];float3 p=v.p,E=normalize(c.eye.xyz-p),N=normalize(v.n+float3(.000001));
 if(v.passID>=3){
     float4x4 m5=c.obj[v.passID-3];float3 normal5=normalize(m5[0].xyz);
     E=normalize(c.eye.xyz-2.*dot(c.eye.xyz-m5[3].xyz,normal5)*normal5-p);
 }
 N*=dot(N,E)<0?-1.:1.;
 float sc=c.fwd.w,t=c.up.w,dist=distance(c.eye.xyz,p);float3 al=a.color.rgb;int k=int(a.color.w);
 float rough=a.props.x,metal=a.props.y,emit=a.props.z;
 bool detail7=sc==3&&t>=87.95&&c.eye.x< -6.5&&length(c.eye.xy)<16.&&c.eye.z>40.;
 float coverage=k==7?(.265+.315*pow(1.-saturate(dot(N,E)),3.f)):1.;
 if(sc==5&&k>=40&&k<50)return float4(city7(p,v.local,N,E,al,emit,dist,k),1.);
 if(k==32){
    if(t>=7.48)discard_fragment();
    float2 uv=v.pos.xy/(2.*float2(mirror.get_width(),mirror.get_height()));
    float2 step5=float2(.0009,.0016);
    float3 image=mirror.sample(lin,uv).rgb*.42;
    image+=(mirror.sample(lin,uv+step5).rgb+mirror.sample(lin,uv-step5).rgb)*.16;
    step5.x*=-1.;
    image+=(mirror.sample(lin,uv+step5).rgb+mirror.sample(lin,uv-step5).rgb)*.13;
    float glancing=pow(1.-saturate(dot(E,N)),3.f);
    float veil=1.-smoothstep(4.5f,7.45f,t);
    float seam=exp(-abs(v.local.y+.305)*430.f);
    float3 shine=float3(.018,.053,.067)*seam;
    float3 reflection=min(image,1.5f)*(.226+.31*glancing)*float3(.82,.95,1.);
    return float4((shine+reflection+float3(.004,.008,.012))*veil,.76f);
 }
 bool plate=false;
 if(sc==5&&t>=104.&&t<108. && (k==7||k==24) && p.z>40.25&&p.z<41.37){
    float d=dot(p.xy,float2(-.70710678,.70710678)),h=dot(p.xy,float2(-.70710678,-.70710678));
    float s0=(d-6.47)/2.31;
    float z=40.364+.465-.434*s0+.183*s0*pow(saturate(abs(h)/(.4142136*d)),2.8f);
    plate=abs(p.z-z)<.075 && abs(h)<.415*d;
    if(v.passID==2 && plate)discard_fragment();
 }
 float2 uv=v.local.xz+float2(.391,.725)*v.local.y;
 float near=saturate(1.-dist*.037);
 float2 st=p.xy+p.z*float2(.72,.82);
 float tex=fbm(uv*(sc<3?11.:.82));al*=.61+.69*tex;
 float3 seed=normalize(float3(.535,.671,.386));
 float pool5=.5f,crack5=0.f,wear5=0.f;
 if(k==1||k==13){
    float2 r=v.local.xz*187+v.local.y*64;
    float2 nm=float2(noise(r),noise(r+.49))-.5;
    float patch=fbm(uv*(sc<3?57.:15.6));
    float pits=fbm(r*1.12+patch*.86);
    float soot=1.-smoothstep(.195f,.48f,.42*tex+.43*patch+.15*pits);
    float decay=k==1?.79:(sc==3?.51:.31);
    float wet=fbm(uv*39.3+float2(.36*patch,.53*tex));
    pool5=smoothstep(.26f,.77f,.46*wet+.38*patch+.16*pits);
    wear5=saturate(.65*soot+.10*decay);
    al*=mix(float3(.89,.76,.66),float3(1.03,1.13,1.19),wet);
    float fine=smoothstep(.6f,.87f,near);
    float3 tint=mix(float3(.63,.48,.29),float3(.95,1.025,1.),smoothstep(.21f,.66f,pits));
    al*=mix(float3(1.),tint,decay*fine);
    al*=mix(float3(1.),float3(.47,.29,.19),soot*decay);
    al*=.835+.28*patch;
    float vitreous=smoothstep(.33f,.69f,patch*.61+pits*.39);
    if(a.color.b>a.color.r*.85 && a.color.g>a.color.r*1.12){
      al*=mix(float3(.56,.72,.72),float3(.91,1.34,1.29),vitreous);
    }else if(a.color.r>.28 && a.color.g<.48*a.color.r){
      al*=mix(float3(.67,.58,.49),float3(1.12,1.29,1.24),vitreous);
    }
    rough-=.054*vitreous*(1.-soot);
    N=normalize(N+float3(nm.x,.0,nm.y)*(.024+.057*soot)*near);
    rough=clamp(rough+.061*(pits-.5)+.13*soot-.026*wet,.174,.64);
    if((k==1||sc<3||t<44.||(sc==3&&t>=62&&(t<80||detail7)&&dist<3.5))&&near>.65){
        float2 a0=v.local.xz*106+v.local.y*18.6;
        a0+=.117*float2(noise(a0*2.3),noise(a0*4.6))+.057*float2(noise(a0*11),noise(a0*9));
        float d=crack(a0),fissure=(1.-smoothstep(.001f,.046f,d))*(.19+.81*noise(a0*1.45));
        fissure*=decay*fine;crack5=fissure;
        float2 vein=uv*181.4+(patch-.5)*.92;
        float veinEdge=1.-smoothstep(.002f,.035f,crack(vein));
        float stain=veinEdge*decay*(.15+.76*smoothstep(.38f,.78f,pits))*fine;
        al*=1.-stain*float3(.32,.58,.69);rough+=stain*.044;
        al*=1.-fissure*float3(.64,.82,.91);
        al*=.79+.39*pits;
        rough+=fissure*.26;N=normalize(N+float3(nm.x,.0,nm.y)*.124*fissure);
    }
 }else if(k==2){
    float2 q=float2(p.x+p.y*.39,p.z+.47*p.y+.007*sin(p.x*6));
    if(sc==3)q=float2(p.z,p.x+p.y+.004*sin(p.z*4));
    float stem=fbm(q*float2(5,43));
    float grain=fbm(q*float2(21,340)+stem*4);
    al*=.23+.66*grain+.79*stem;
    N=normalize(N+float3(.3,.8,1.)*(grain-.5)*near*.16);
 }else if(k==4||k==5||k==8||k==0||k==3){
    float2 q=uv*(sc>2&&k!=4&&k!=5?8.:127.);
    float grit=fbm(q*1.95),soot=fbm(q*.19);
    float distFade=(k==4||k==5||sc<3)?1.:near;
    al*=.74+.5*mix(tex,grit,distFade);
    if(k==4){
      float2 warp=(uv+float2(.002*soot,.001*tex))*5300.;
      float weave=sin(warp.y)*sin(warp.x+warp.y*.1);
      float2 sampling6=fwidth(warp);
      weave*=1.-smoothstep(1.12f,3.11f,max(sampling6.x,sampling6.y));
      al*=1.+.34*weave*near;
      al+=float3(.049,.041,.031)*smoothstep(.56f,.84f,soot)*near;
      N=normalize(N+seed*(weave*.15+grit*.142)*near);
    }else if(k==5){
      al=mix(al,float3(.154,.051,.021),.28*(1.-smoothstep(.32f,.65f,soot)));
      al*=.916+.154*noise(q*5.1);
      al=mix(al,al*float3(1.106,1.14,1.19),.69);
      al+=float3(.016,.006,.005)*smoothstep(.62f,.83f,grit);
      rough=.545+.128*(grit-.5);
      N=normalize(N+seed*(grit-.5)*.127);
      if(v.local.y<-.51 && dist<4.4){
         // Dermal tone, four phalangeal saddles and tension on the dorsum.
         float3 mm6=float3((abs(v.local.x)-.179)*1000.+(sc==3?233.:228.),-(v.local.y+.683)*1000.,(v.local.z+.036)*1000.);
         float plane6=1.-smoothstep(207.f,221.f,mm6.x);
         float band6=smoothstep(34.f,61.f,mm6.y)*plane6;
         float thumb6=(1.-smoothstep(-54.f,-33.f,mm6.y))*plane6;
         float back6=smoothstep(187.f,212.f,mm6.x)*(1.-smoothstep(32.f,90.f,abs(mm6.y)));
         float k6=mm6.x+sin(mm6.z*.33+1.5)*.61+sin(.31*mm6.y);
         float pocket6=exp(-.11*abs(k6-173.))+.76*exp(-.21*abs(k6-150.));
         float creases6=smoothstep(.488f,.94f,sin(k6*2.88+sin(mm6.z*.54)));
         float patina6=.5-fbm(float2(k6,mm6.z+mm6.y*.36)*.66);
         float t6=mm6.z-.079*mm6.y+.0013*mm6.y*mm6.y;
         float tendon6=sin(t6*.34+sin(mm6.y*.071)*.8);
         float vein6=exp(-abs(t6-3.3*sin(mm6.y*.118)+6.)*.88);
         al*=1.+back6*(.091*tendon6-.091*vein6)-.083*plane6;
         al*=mix(float3(1.),float3(.96,.765,.70),band6*pocket6*.96);
         al*=1.-pocket6*creases6*(.215*band6+.086*thumb6);
         al*=1.+.128*patina6;
         al+=float3(.023,.015,.008)*smoothstep(.09f,.4f,patina6)*plane6;
         rough+=.099*thumb6-.029*band6;
         N=normalize(N+seed*(.089*patina6+.079*creases6*pocket6*band6));
      }
    }else{
      al*=.76+.43*soot;
      N=normalize(N+seed*(grit-.5)*.29*distFade);
      rough=clamp(rough+.28*(soot-.5),.19,.81);
    }
 }else if(k==9){float branch6=fbm(st*.66);
    al*=.27+.91*noise(st*2.)+.43*branch6;
    al*=mix(float3(.63,.81,.94),float3(1.22,1.13,.82),smoothstep(.31f,.76f,branch6));}
 if(sc>=3 && k==13 && dist>1.6){
    float3 avg=a.color.rgb;
    float3 vmat=mix(avg,al,avg.b>.41?.21:.37);
    al=mix(al,vmat,smoothstep(1.6f,4.4f,dist));
 }
 if(sc>=3 && k==0)al=mix(al,a.color.rgb,.65*smoothstep(2.f,21.f,dist));
 if(sc==3 && (k==15||k==16)){
    float2 wind=v.local.xz+float2(-.82,.46)*v.local.y;
    float pits=fbm(174.*wind),grain=noise(wind*1702.),slag=fbm(31.2*wind+tex*.63);
    if(k==15){
      float bloom=smoothstep(.603f,.789f,.39*pits+.61*slag);
      al*=.36+.59*pits+.46*grain;
      al=mix(al,float3(.051,.128,.097),bloom*.74);
      rough=clamp(rough+.26*(pits-.45)+.18*bloom,.19,.74);
      float2 grit=float2(pits+grain-1.,noise(wind*928.)-.5);
      N=normalize(N+float3(grit,noise(wind*652.)-.5)*.069*near);
    }
 }
 if (sc<3 && k==8 && abs(v.local.x)<.225 && abs(v.local.z)<.178 && abs(v.local.y)<.077){
    // Broken biscuit visible at the edge of the exhibit. Use a local
    // material scale independent of the width of each scanline of the mesh.
    float2 grain=v.local.yz+.411*v.local.x;
    float chips=fbm(grain*481.);
    float clay=fbm(grain*92.+chips*.6);
    float grit=noise(grain*1541.);
    float abrasion=smoothstep(.47f,.78f,clay*.74+.26*chips);
    al=mix(float3(.056,.021,.010),float3(.32,.144,.082),clay*clay*.61+chips*.32);
    al*=.42+.98*grit;
    al+=float3(.123,.069,.027)*abrasion*grit;
    float3 normal5=float3(v.local.x<0?-1.:1.,0.,0.);
    N=normalize(mix(N,normal5,.76*smoothstep(.14f,.18f,abs(v.local.x))*smoothstep(.54f,.88f,abs(N.x)))+
         float3(.12*(chips-.5),.57*(grit-.5),.52*(clay-.5)));
    rough=.76+.18*chips;
 }
 float3 F=mix(float3(.044),al,metal),base=al*(1.-metal*.79),col;
 if(sc==1){
    float3 L=float3(-.32,-.25,1.84)-p;
    float ao=occl(sh,p,sc,t,dot(N,normalize(L)));
    float3 R=reflect(-E,N);float warm=smoothstep(8.f,14.78f,t);
    col=base*float3(.104,.155,.184);
    col+=localLight(L,float3(.33,.478,.558),base,F,N,E,rough)*(.15+.85*ao);
    col+=localLight(float3(.54,-.33,1.485)-p,float3(.063,.066,.059),base,F,N,E,rough);
    col+=localLight(float3(.14,.12,1.67)-p,float3(.332,.206,.092),base,F,N,E,rough);
    col+=localLight(float3(.108,-.138,1.367)-p,float3(.077,.015,.0025)*warm*warm,base,F,N,E,rough);
    float refl=smoothstep(.96f,.998f,dot(R,normalize(float3(-.42,-.79,.545))));
    col+=float3(.35,.65,.86)*refl*pow(1.-rough,3.f)*1.75;
    col*=.16+.84*exp(-4.72*distance(p,float3(0,0,1.27))*distance(p,float3(0,0,1.27)));
    float key=pow(saturate(dot(R,normalize(float3(-.41,-.25,.37)))),89.f);
    col+=float3(1.03,1.14,1.29)*key*pow(1.-rough,2.f);
    float3 light=normalize(float3(.046,-.36,1.353)-p);
    float glint=smoothstep(.987f,.9995f,dot(R,light));
    if(k==1){
       col+=float3(.18,.195,.177)*glint*(1.-rough);
       col*=1.-.25*smoothstep(.057f,.175f,abs(p.x+.017));
    }
    if(p.z<1.142)col*=.25;
    if(k==1){
       // broad cold softbox, pin streak from the warm aisle behind the camera
       float lobe=pow(saturate(dot(R,normalize(float3(.58,-.41,.655)))),15.);
       float ribbon=smoothstep(.985f,.999f,dot(normalize(R.xy),normalize(float2(.8,-.5))));
       float cut=saturate(.46+1.44*(p.z-1.27)-1.56*p.x);
       col+=float3(.204,.34,.46)*lobe*(.32+.68*cut)*(1.-rough);
       col+=float3(.36,.24,.095)*ribbon*(1.-rough)*smoothstep(-.2f,.52f,R.z);
       col*=float3(.891,.918,.898)*(.74+.36*cut);
       col+=base*float3(.109,.158,.187)*pow(1.-saturate(dot(E,N)),2.7f);
    }
    if(k==3 && p.z<1.157)col*=.51;
    if(emit>2. && p.z>1.69)col*=.015;
    else col+=al*emit*(p.y>.2?.017:.308);
 }else if(sc==2){
    float flicker=1+.18*sin(t*14.)+.064*sin(t*39)+.086*sin(t*21);
    float3 L=float3(1.8,-1.8,3.2)-p;float occ=occl(sh,p,sc,t,dot(N,normalize(L)));
    col=base*float3(.042,.035,.029);
    col+=localLight(L,float3(5.89,6.11,6.88),base,F,N,E,rough)*(.105+.895*occ);
    col+=localLight(float3(-1.64,-1.46,1.89)-p,float3(.66,.315,.152),base,F,N,E,rough);
    float3 fire=float3(-2.5,1.13,.66)-p;
    col+=localLight(fire,float3(1.57,.295,.04)*flicker,base,F,N,E,rough);
    col+=float3(.044,.009,.001)*flicker/(.49+dot(fire,fire));
    if(k!=6){
       float3 shaft=float3(.62,.68,.81)*smoothstep(-1.66f,.044f,p.x);
       float3 day=float3(.83,.49,2.43)-p;
       col+=localLight(day,shaft*2.86,base,F,N,E,rough);
       col*=.59+.41*smoothstep(-1.3f,.14f,p.x)+.34*exp(-4.*abs(p.z-.98));
       if(k==5){
          float diffuseWrap=saturate(.43+.57*dot(N,normalize(L)));
          float rimFill=pow(saturate(dot(reflect(-E,N),normalize(float3(-.15,-.55,.43)))),7.f);
          col+=base*float3(.277,.205,.17)*(.41+.76*diffuseWrap);
          col+=float3(.06,.053,.05)*rimFill;
          col+=base*float3(.097,.012,.015)*max(0.f,-dot(N,normalize(fire)));
          float edge=pow(1.-saturate(dot(N,E)),3.);
          col+=float3(.131,.052,.022)*edge;
       }
       if(k==13){
          float3 R=reflect(-E,N);
          col+=float3(.25,.38,.52)*pow(saturate(dot(R,normalize(float3(1.,1.,.43)))),8.f)*(1.-rough);
          col+=base*float3(.18,.126,.077);
       }
       if(k==4){
          col+=float3(.61,.608,.595)*pow(1.-saturate(dot(N,E)),4.f)*saturate(dot(N,normalize(float3(.635,.611,.49))));
          col+=float3(.153,.06,.017)*pow(1.-saturate(dot(N,E)),3.f)*saturate(-N.x);
       }
       float3 kiln=float3(-.755,1.011,1.173)-p;
       col+=localLight(kiln,float3(.55,.136,.032)*flicker,base,F,N,E,rough);
       col+=float3(.022,.004,.0003)*flicker/(.054+dot(kiln,kiln));
    }
    if(k==6){
       float2 f=p.xz*float2(6.7,3.4)-float2(.42,3.3)*t;
       float rise=fbm(f+float2(fbm(f*1.54),.56*fbm(f+1.1)));
       float a=fbm(f*2.2+rise*2.15+float2(.17,-.71)*t+p.y*.18);
       float w=(p.x>-1.5?1.72:1.16)-p.z+(.52-abs(p.x+2.5))*.15;
       float l=saturate(1.23*rise+.64*a+.63*w-.781);
       l=mix(l,l*l,.53);
       col=float3(.215+4.8*l, .013+1.12*l*l, .001+.125*l*l*l)*flicker*(.51+emit*.136);
       if(p.x>-1.5)col*=float3(2.65,3.4,2.);
       if(emit>5.96&&emit<6.08)col=float3(3.2,.87,.17);
    }else col+=al*emit;
    float pocket=exp(-1.47*abs(p.y-.113))*exp(-1.03*abs(p.x+.012));
    if(k!=6){
       float opening=exp(-23.*pow(abs(p.x+p.y*.76-.57)-.084,2.f));
       float bounce=smoothstep(.775f,1.45f,p.z);
       col*=.548+.47*pocket+.263*opening;
       col+=float3(.035,.046,.062)*opening*bounce;
       if(k==2&&p.z<.87){
          float2 d=p.xy-float2(-.022,-.031);
          col*=.24+.76*smoothstep(.102f,.457f,length(d))*mix(.22,1.,smoothstep(-.273f,-.15f,d.y));
          col+=.15*base*pow(1.-saturate(dot(N,E)),2.);
       }
    }
    col=mix(col,float3(.049,.043,.038),1.-exp(-.037*dist));
 }else{
    float dayend=smoothstep(61.f,78.f,t),night=smoothstep(78.f,88.f,t);
    float3 L=sun(t);float d=saturate(dot(N,L)),amb=saturate(.52*N.z+.48);
    float occ=occl(sh,p,sc,t,d);
    float3 sunC=mix(float3(1.94,1.464,.973),float3(1.13,.426,.155),dayend)*(1.-night);
    float3 bounce=mix(float3(.119,.092,.076),float3(.239,.309,.434),amb);
    float3 illumination=bounce*(1.-.56*dayend);
    illumination=mix(illumination,mix(float3(.014,.019,.034),float3(.051,.089,.147),amb),night);
    if(sc==3 && t>51. && t<62. && length(p.xy)<13. && p.z>22.){
        float passing7=smoothstep(51.f,55.5f,t)*(1.-smoothstep(59.8f,62.f,t));
        float lift7=(p.z-(t-51.)*10.-4.)*.088;
        float gleam7=exp(-lift7*lift7)*passing7;
        sunC+=gleam7*float3(.82,.51,.17);
        if(k==3||k==13)illumination+=gleam7*float3(.41,.29,.17);
    }
    if(k==11)base*=.28;
    float3 moon=normalize(float3(-.3,-.4,.7));
    col=base*(illumination+night*float3(.045,.071,.128)*saturate(dot(N,moon)));
    col+=sunC*occ*(d*base+spec(N,E,L,rough,F)*smoothstep(0.f,.15f,d));
    float3 R=reflect(-E,N);
    float3 env=mix(float3(.232,.36,.512),float3(.044,.108,.194),night)*(.19+.81*saturate(.46+.7*R.z));
    col+=env*(F+(1.-F)*pow(1.-saturate(dot(N,E)),4.f))*(1.-rough);
    float rr=length(p.xy);
    if(sc==3&&t<50&&p.z<7&&rr<14){
       float3 l=float3(-9.42,-3.18,4.17)-p;
       col+=localLight(l,float3(6.71,4.59,2.79),base,F,N,E,rough)*(.11+.89*saturate(2.-abs(p.y)));
       float3 l2=float3(-7.62,-1.17,3.18)-p;
       float3 h=normalize(float3(-.8,-1.,.2)+E);
       float wash=exp(-1.76*abs(l2.z-.48*l2.y+.45*sin(p.y*2.3)-.667));
       col+=wash*(float3(.13,.087,.046)*base+float3(.009,.006,.004));
       if(k==13||k==1)col+=float3(.7,.566,.385)*pow(saturate(dot(N,h)),61.f)*.43;
       if(k==5||k==4){
            float rim=pow(1.-saturate(dot(E,N)),2.87f);
            col+=float3(.121,.086,.057)*base;
            col+=float3(.32,.196,.093)*rim*(.41+.59*saturate(-N.y));
            col+=base*float3(.112,.229,.39)*saturate(dot(N,normalize(float3(.23,.5,.75))));
            if(k==5){
                float wrap6=saturate(dot(N,normalize(float3(-.53,-.61,.7)))*.48+.52);
                col+=base*float3(.31,.18,.12)*wrap6;
                col+=float3(.087,.04,.025)*pow(saturate(dot(reflect(-E,N),normalize(float3(-.78,.39,.95)))),13.f);
            }
       }
       float wall=smoothstep(.19f,1.34f,p.z-1.83);
       col*=.701+.42*wall;
       // A shaft under the overhang, interrupted by scaffold and sailcloth.
       float reach6=1.-smoothstep(8.f,13.f,dist);
       float glancing6=smoothstep(.34f,.71f,fbm(p.yz*1.18+p.x*.77));
       float line6=p.z-.41*p.y+.32*(p.x+7.67);
       float sun6=smoothstep(2.31f,2.74f,line6)*(1.-smoothstep(3.91f,4.33f,line6));
       float filter6=(.32+.68*glancing6)*(.4+.6*abs(dot(N,normalize(float3(-.73,.36,.47)))));
       col*=mix(float3(1.),float3(.842,.843,.875),reach6);
       col+=base*float3(1.026,.778,.476)*filter6*sun6*reach6;
       if(k==4){
           float relief6=pow(1.-saturate(dot(N,E)),3.1f);
           col+=float3(.319,.226,.109)*relief6*reach6*saturate(dot(N,normalize(float3(-.8,.25,.92))));
       }
       float3 low=float3(-9.43,-6.1,4.2)-p;
       col+=localLight(low,float3(6.3,3.5,1.65),base,F,N,E,rough)*(.36+.64*wall);
       if(p.x> -8.5)col*=.86+.14*noise(float2(p.y,p.z)*4.);

    }
    if(sc==3 && rr<14. && p.z>1. && k==13){
        float fres=1.-saturate(dot(N,E));float3 R2=reflect(-E,N);
        float3 skyBand=mix(float3(.48,.64,.74),float3(.43,.228,.131),dayend);
        col+=skyBand*.097*smoothstep(.19f,.75f,R2.z)*(1.-night)*(.31+fres);
        col+=base*float3(.048,.086,.102)*amb*(1.-night);
    }
    if(sc==3&&rr<16.&&p.z>1.){
       float ignite=smoothstep(69.2f,70.55f,t-p.z*.128-.28*sin(atan2(p.y,p.x)*4));
       float flutter=.91+.057*sin(11*t+floor(p.z)*4)+.037*sin(21*t+p.y);
       float tint=0;
       if(p.z<64){
          float angle=atan2(p.y,p.x);float side=round(angle/(pi*.25))*pi*.25;
          float2 radial=float2(cos(side),sin(side));float2 q=float2(dot(p.xy,radial),abs(dot(p.xy,radial.yx*float2(-1,1))));
          const float heights[9]={7.35,15.55,22.95,29.95,36.65,43.05,49.15,54.95,59.47};
          for(int i=0;i<9;i++){
           float r=7.38-.392*i;float3 d0=float3(q.x-r-.64,q.y-r*.28,p.z-heights[i]);
           tint+=.62/(.28+dot(d0,d0)*1.49);
          }
          col+=float3(1.01,.359,.086)*base*tint*ignite*flutter;
       }
       if(k==16){
          float phi=round(atan2(p.y,p.x)/(pi*.25))*pi*.25;
          float2 nx=float2(cos(phi),sin(phi)),ny=nx.yx*float2(-1.,1.);
          float2 loc=p.xy-6.06*nx-sign(dot(p.xy,ny))*1.5177*ny;
          float az=atan2(loc.y,loc.x);
          float flameX=(sin(8.2*t)*.0087+.006*sin(20.41*t));
          float flameZ=43.025+.006*cos(8.9*t);
          float dx=dot(loc,float2(-E.y,E.x))-flameX;
          float dy=p.z-flameZ;
          float nut=exp(-abs(dy)*17.-abs(dx)*20.);
          float brightPoint=exp(-abs(dy)*42.-abs(dx)*110.);
          float3 shell=(.38+.3*noise(float2(17*az,431*p.z))+.41*fbm(uv*178.))*float3(.091,.041,.014);
          float3 lit=(float3(.52,.173,.028)+nut*float3(2.5,1.15,.28)+float3(3.1,2.1,.72)*brightPoint);
          float g=.67+.2*pow(abs(sin(6.*az)),.5f)+.31*fbm(uv*143.);
          float turn=smoothstep(75.28f,76.07f,t-.14*abs(p.y+1.5177));
          col=shell+g*lit*(.041+turn*flutter);
       }
       if(k==15){
          float3 key=normalize(float3(-.48,.65,.32));
          float3 linex=normalize(float3(-.62,-.87,.211));
          float bevel=pow(1.-saturate(dot(N,E)),2.7f);
          float3 pat=sky(R,t,air,dusk);
          float3 value=spec(N,E,key,rough+.013,F);
          float wt=pow(saturate(dot(linex,R)),15.f);
          float wd=exp(-abs(R.z-.29)*9.);
          col=col*.61+pat*F*(.171+.66*bevel)*smoothstep(-.21f,.28f,R.z);
          col+=float3(.39,.61,.78)*(value*.32+.225*bevel)*sqrt(al);
          col+=float3(1.3,.69,.34)*F*(.24*wd+1.64*wt+.11)*(.22+.78*occ);
          float3 dl=float3(-6.06,-1.5177,43.05)-p;
          col+=localLight(dl,float3(.028,.012,.003),base,F,N,E,.41)*ignite;
       }
       if(k==13&&p.z>42.&&p.z<46.&&t>=62.&&t<80.){
          float3 view=sky(R,t,air,dusk);
          float graze=pow(1.-saturate(dot(N,E)),3.2f);
          float rod=smoothstep(.03f,.58f,R.z);
          float catchlight=pow(saturate(dot(R,normalize(float3(-.58,-.41,.63)))),49.f);
          float stripe=pow(saturate(dot(R,normalize(float3(.24,-.92,.35)))),84.f);
          float cl=.61+.39*occ;
          col*=float3(.56,.64,.71);
          col+=(.026+.29*graze)*view*rod*cl;
          col+=float3(1.44,.87,.37)*catchlight*.52*cl+float3(.291,.46,.65)*stripe*.7;
       }
       if(t>=62. && t<80. && p.z<46. && p.z>41.) {
          float2 delta=p.yz-float2(-1.5177,43.05);
          float ds=length(delta);
          if(k!=16 && k!=15 && k!=11){
             col*=mix(1.,.27+.34*exp(-ds*2.1),smoothstep(73.f,75.f,t));
             col+=base*float3(.74,.27,.067)*ignite*exp(-ds*2.8)*flutter;
          }
       }
       if(k!=16)col+=al*emit*ignite*flutter*mix(3.91,1.94,smoothstep(73.f,75.f,t)*(1.-smoothstep(79.f,82.f,t)));col+=al*float3(.052,.173,.39)*night;
       if(p.z>63)col+=al*float3(.47,.286,.119)*night*(.37+1.26*saturate(dot(N,moon)))+spec(N,E,moon,.346,F)*night*.65;
    }else if(sc==5&&rr<16.5&&p.z>0.){
       float a=saturate(1.-rr*.075);
       float core=1.-smoothstep(3.32f,5.82f,rr);
       float hot=pow(.5+.5*cos(6.283*(p.z-12.6)/7.416),3.f);
       col+=al*float3(.163,.198,.221)*(.34+a)+al*emit*(k==12&&al.r>al.b?.232:.148);
       col+=core*(.26+.29*hot)*float3(.775,.308,.079);
       if(k==3)col+=float3(.091,.123,.133)*(.35+hot);
       if(k==12&&al.r>al.b)col+=al*emit*.28;
       if(k==3)col+=float3(.121,.108,.092)*(.41+.59*pow(1.-saturate(dot(E,N)),1.6f));
       if(k==12||k==3)col*=.67+.33*hot;
       if(k==3){
          float band=pow(saturate(dot(N,normalize(float3(.23,.78,.51)))),6.f);
          float wash=pow(saturate(dot(N,normalize(float3(-.59,.54,-.64)))),4.f);
          col*=.22+.44*pow(saturate(dot(N,E)),4.f);
          col+=float3(.623,.742,.81)*band*.87+float3(.177,.13,.072)*wash;
          float edge=pow(.5+.5*cos((p.z-10.7)*2.*pi/7.416),34.f);
          col+=float3(.168,.184,.212)*edge;
       }
       if(k==12&&p.z<81.8){
          col*=.73+.79*hot;
          if(al.r<al.b)col+=float3(.389,.451,.496);
          else col*=.85+.35*sin(atan2(p.y,p.x)*4.+.73);
       }
       // Reflected cool sky, graded tungsten light inside the core, edge polishing.
       if(k>=21 || k==7){
           float3 facing=normalize(float3(p.xy,.0001));
           float3 across=float3(-facing.y,facing.x,0.);
           float angle=atan2(p.y,p.x);
           float2 sheet=float2(angle*rr,p.z);
           float fres=pow(1.-saturate(dot(N,E)),3.7f);
           float height=p.z+R.z*3.23;
           float wash2=pow(saturate(.5+.5*cos((height-12.2)*.84725)),23.f);
           float horizon=exp(-abs(R.z-.092)*14.);
           float3 sunstrip=normalize(float3(-.25,.89,.31));
           float specA=dot(R,sunstrip);
           float specB=dot(R,normalize(float3(.76,-.23,-.58)));
           float3 cold=float3(.56,.803,1.);
           float3 warm=float3(1.,.539,.226);
           float3 lightA=cold*(.23+.4*R.z+.25*hot+.64*horizon+4.*pow(saturate(specA),21.f));
           float3 lightB=warm*(.024+.83*wash2+1.1*pow(saturate(specB),8.f));
           float dmp=noise(sheet*float2(124.,1453.));
           float rip=.5+.5*sin(214.*dot(across,p)+.17*p.z+tex);
           float3 key=normalize(float3(-.62,.54,.68));
           float3 under=normalize(-facing+float3(.2,-.21,-1.5));
           if(k==7){
              float3 ref=sky(R,t,air,dusk);
              float3 trans=al*float3(.16,.26,.34)*(.6+.4*hot);
              float line=pow(saturate(.5+.5*cos((height-11.)*.84725)),74.f);
              float faceGlow=pow(.5+.5*cos(6.28*(p.z+2.*dot(R,across))*.135),58.f);
              float narrow=exp(-abs(dot(R,normalize(float3(.41,.37,.83)))-.61)*52.);
              col=ref*.674+trans*.24+(.095+fres*.62)*lightA+warm*(.031*hot+.39*line+.018*wash2+.47*faceGlow);
              col+=cold*(1.4*narrow+.079*horizon);
              col+=.25*spec(N,E,under,.29,float3(.23));
              col*=.65+.95*al.g;
              if(plate && v.passID==0){
                 // Through the laminated underside. Render the actual structure behind
                 // the etching, then integrate a disk of rays about the refracted direction.
                 float through=1.-smoothstep(106.28f,107.56f,t);
                 float2 res=1.5*float2(mirror.get_width(),mirror.get_height());
                 float2 at=v.pos.xy/res;
                 float2 dv=float2(dot(N,c.right.xyz),-dot(N,c.up.xyz));
                 float2 stretch=float2(1.,1.77778);
                 float2 offset=dv*stretch*(.006/max(.45,dist));
                 float2 arc=float2(.643,.765);
                 float3 shade=0.;
                 float noiseV=hash(v.pos.xy);
                 float rad=.0062*through;
                 for(int j=0;j<35;j++){
                    float u=(float(j)+.5)/35.;
                    float2 disk=arc*stretch*sqrt(u)*rad;
                    shade+=mirror.sample(lin,at+offset+disk).rgb;
                    arc=float2(-.73737*arc.x-.67549*arc.y,.67549*arc.x-.73737*arc.y);
                 }
                 shade*=1./35.;
                 float3 tint=float3(.94,.955,.898);
                 float3 window=shade*tint*(.94-.45*fres)+col*(.265+.31*fres);
                 float vWarm=pow(saturate(dot(R,normalize(float3(-.6,.7,-.47)))),7.f);
                 window+=float3(.044,.022,.006)*hot+float3(.141,.069,.023)*vWarm;
                 col=mix(col,window,through);
                 coverage=mix(coverage,1.,through);
              }
           }else if(k==24){
              if(emit<1.) {
                  float printNoise=fbm(uv*227.)*.28+.66;
                  col=(al*(.27+.32*hot+.19*tex)*printNoise+metal*lightA*.12+al*lightB*.39)*(.34+emit*.68);
                  col+=spec(N,E,key,.4,float3(.15))*cold;
              } else col=al*(emit*.716+.03)+float3(.052,.027,.012);
           }else{
              float pol=k==23?.265:.53;
              float3 fill=cold*(.105+.307*saturate(dot(N,key)))+warm*(.065+.52*saturate(dot(N,under)));
              float3 metalColor=sqrt(al);
              col=metalColor*(fill+.14*hot+(.31+.75*metal)*(lightA+lightB)*(.57+.23*fres));
              col+=spec(N,E,key,pol,.31*metalColor)*cold*.65;
              col+=spec(N,E,under,pol,.27*metalColor)*warm*.49;
              float kspot=pow(saturate(.5+.5*cos(4.*angle+.21*p.z+R.z*3.4)),6.f);
              float strip=pow(saturate(dot(R,normalize(float3(-.51,.49,-.435)))),96.f);
              col*=(k==22?.124:.189)*(.43+.89*kspot+.31*hot+.39*fres+.58*wash2);
              col+=metalColor*(1.047*strip*cold+.712*pow(saturate(specA),66.f)*warm);
              col+=metalColor*warm*pow(saturate(.5+.5*cos((p.z+.4*R.z-10.7)*.84725)),66.f)*.29;
              col*=.89+.147*dmp+.085*rip;
           }
       }
       if(rr<4.3 && k!=7)col*=.59;
    }else col+=al*emit*(k==11?night*.62:(sc==5?.34:.95));
    if(night>0. && k!=10 && k!=11 && p.z<16.&&p.y>76.&&p.y<187.){
       float x=round(p.x/17)*17.;
       float yy=155.-.094*x+.00019*x*x+6.*sin(x/74.)-35.35-3.*sin(x/48.)-2.*cos(x/27.);
       float3 o=float3(x,yy,1.88)-p;
       float3 o2=float3(-109.+sign(p.x+109.)*3.63,119.23,2.95)-p;
       float g=1./(.46+dot(o,o));
       float gate=sc==3?1./(1.34+dot(o2,o2)):0.;
       float3 warm=float3(1.,.382,.099);
       col+=night*warm*((.84*base+.038)*(g*2.34+gate*4.63));
       col+=night*warm*base*.342*pow(saturate(1.-abs(p.y-116.)*.19),2.f)*pow(saturate(1.-abs(p.x+109.)*.026),2.f);
       if(k==9)col+=night*.113*base;
       if(k==0&&sc==3&&p.z<6)col+=float3(.015,.022,.031)*saturate(dot(N,E)+.19);
       if(k==0&&sc==3&&p.z<8&&abs(p.x+109.)<6.1)col+=.064*float3(1.,.412,.155)*smoothstep(.24f,4.73f,p.z);
       if(sc==3&&p.y<122.){
          float3 lan=float3(round(p.x/15.)*15.,102,4.6)-p;
          float cove=4.38/(1.92+dot(lan,lan));
          col+=float3(.93,.44,.13)*cove*(base+.07)*night;
          float3 portal=float3(-109.,115.91,1.61)-p;
          col+=float3(.92,.30,.073)*night*(.162+base)*6.4/(1.07+dot(portal,portal));
       }
       if(sc==3&&p.y>113.&&p.z>0&&p.z<5.6&&k==0){
          float salt=smoothstep(.38f,.69f,fbm(p.xz*.563+p.y*.003));
          col*=.42+.57*smoothstep(.41f,4.39f,p.z)+.52*salt;
       }
       if(sc==3 && abs(p.x-68.)<9.&&p.y>121.&&p.y<139.&&p.z<2.7)col+=night*base*float3(.342,.151,.069);
    }
    if(sc==5&&abs(p.y)>44.&&rr<145.&&p.z<15.&&k!=10){
        float side=sign(p.y);
        float3 v1=p-float3(round(p.x/8)*8,side*82.,5.06);
        float3 v2=p-float3(round((p.x-3.)/22.)*22.+3.,side*99.,.75);
        float s1=2.9/(.52+dot(v1,v1));
        float s2=3.6/(1.+dot(v2,v2));
        float g2=1.-smoothstep(6.f,13.f,p.z);
        col+=float3(.92,.526,.184)*(s1*(.058+al)+s2*(.081+al))*(.49+.51*g2);
        if(k==9)col*=float3(.92,1.057,.639);
        if(k==12)col*=.334;
        float xl=round(p.x/8.)*8.;
        float bank=155.-.094*xl+.00019*xl*xl+6.*sin(xl/74.)-37.2-3.*sin(xl/48.)-2.*cos(xl/27.);
        float3 park=p-float3(xl,bank,.972);
        float wash=8.8/(.74+dot(park,park));
        col+=(al+.044)*float3(1.12,.511,.132)*wash;
        col+=float3(1.09,.543,.157)*s1*(.4+.69*al);
        col+=float3(.973,.563,.17)*s2*(.352+al);
        if(k==12)col+=al*(abs(abs(p.y)-82.)<.7?.75:.188);
    }
    if(sc==5&&rr>255.&&k==12){
        float density=noise(p.xz*.083+p.y*.061);
        col*=.44+.63*density;
        col+=al*float3(.49,.258,.114)*(.45+.93*density);
    }
    if(sc==3&&k==11&&p.y>95.&&rr>23.&&p.z<5.5)col*=float3(.54,.363,.19);
    if(sc==5&&k==11&&p.y>95.)col*=float3(.8,.43,.17);
    if(sc==3&&k==9&&p.y>42.&&p.z<14.)col+=base*float3(.104,.174,.223)*night;
    if(k==9 && dist<235.){
       float back=pow(saturate(dot(-E,L)),2.f);
       float b6=.27+.73*smoothstep(.265f,.759f,fbm(st*.46));
       float edge6=pow(1.-saturate(dot(N,E)),2.13f);
       col+=base*(.184+.52*back)*float3(1.2,.97,.66)*(1.-night);
       col+=base*float3(1.04,.798,.24)*b6*(.21+.83*edge6+.33*back)*(1.-night);
       col+=base*float3(.14,.26,.51)*night*(.38+edge6)*b6;
       if(sc==3&&p.y>90.f){
          float glow6=exp(-.129*abs(p.x+107.)-.15*abs(p.z-3.4)-.052*abs(p.y-124.));
          col+=night*glow6*float3(1.,.463,.174)*(.26+edge6*.56)*base;
       }
    }
    if(night>0 && sc==3 && p.y>125. && p.y<157. && k!=10 && abs(p.x+95.)<14.){
        float2 drift=float2(-.68,-.733)*(t-97.);
        float3 bow=float3(float2(-96.37,140.71)+drift,-.15)-p;
        float3 cab=float3(float2(-95.59,142.08)+drift,-.60)-p;
        col+=localLight(bow,float3(2.86,1.076,.217),base,F,N,E,rough);
        col+=localLight(cab,float3(1.63,.438,.08),base,F,N,E,rough);
        col+=float3(.13,.046,.016)*base/(.39+dot(cab,cab));
        if(k==11)col+=al*emit*1.9;
    }
    if(detail7 && rr<13. && p.z>40. && p.z<47.) {
        // Long moon bounce from the roof. The nearest two lanterns rake the copper and the relief.
        float3 lantern7=float3(-6.165,-1.518,43.041)-p;
        float3 slot7=float3(-8.28,-2.97,43.73)-p;
        float w7=.936+.034*sin(9.1*t)+.022*sin(11.74*t);
        float3 gold7=float3(1.,.322,.069)*w7;
        float3 cyan7=float3(.17,.54,1.);
        float rim7=pow(1.-saturate(dot(N,E)),3.f);
        if(k!=16&&k!=11){
          col*=mix(float3(.44,.54,.70),float3(.75,.80,.93),smoothstep(43.2f,44.6f,p.z));
          col+=localLight(lantern7,gold7*.174,base,F,N,E,rough);
          col+=localLight(slot7,gold7*.458,base,F,N,E,rough);
          col+=cyan7*base*(.057+.31*saturate(dot(N,normalize(float3(-.36,1.,.69)))));
          if(k==13||k==15||k==1||k==3){
            float3 S=normalize(slot7);
            
            float lobe7=pow(saturate(dot(R,S)),24.f);
            float line7=softCard5(R,normalize(float3(-.88,.53,.32)),float3(0,1.,0),.081,.59,.12);
            float warm7=softCard5(R,normalize(float3(-.76,-.67,-.25)),float3(0,1.,0),.15,.62,.105);
            float sky7=softCard5(R,normalize(float3(-.50,.08,.87)),float3(0,1.,0),.94,.087,.08);
            float ribbon7=pow(1.-abs(R.z+.17)*.49,24.f);
            col+=((gold7*(1.75*lobe7+.81*warm7+.29*ribbon7)+cyan7*(.59*line7+.49*sky7+.17*rim7))*(.68+rim7)*(.30+sqrt(al)))*(k==15?.64:1.);
          }
        }
    }
    // FILE hearth5
    if(k==10){
       float2 across=p.xy-c.eye.xy;
       float dist0=max(length(across),1.);
       float3 wave=swell(p.xy,t);
       float2 e=across/dist0;
       float3 cr=mix(float3(.089,.178,.186),float3(.011,.032,.065),night);
       col=cr;
       if(t>=90. && p.z< -1.7){
          float2 warp=float2(noise(p.xy*.067),noise(p.yx*.053));
          float2 q=p.xy/24.+.117*warp;
          float2 side=1.-2.*step(1.,fract(q*.5)*2.);
          float2 detail=(waveNorm.sample(lin,1.-abs(fract(.5*q)*2.-1.)).xy*255.-128.)*(.07/127.)*side;
          float2 q2=q.yx*float2(.83,1.42)+float2(.092,.683);
          float2 fine=(waveNorm.sample(lin,fract(q2)).yx*255.-128.)*(.07/127.);
          // Third crossing train breaks up the long paraxial streaks.
          float2 rf=fract(float2(.746*p.x-.666*p.y,.666*p.x+.746*p.y)/17.1+.082*warp+.007*t);
          float2 rn=(waveNorm.sample(lin,1.-abs(rf*2.-1.)).xy*255.-128.)*(.070/127.);
          float2 churn=float2(.746*rn.x+.666*rn.y,-.666*rn.x+.746*rn.y);
          float2 slope=wave.xy*.79-detail*1.09-fine*.83-.62*churn;
          slope+=.016*float2(noise(p.xy*1.74+t*.3),noise(p.yx*1.26-t*.53))-.008;
          float2 leeway=p.xy-float2(-93.6,143.5)+float2(.68,.733)*(t-97.);
          float along=dot(leeway,float2(.68,.733));
          float beam=dot(leeway,float2(-.733,.68));
          float curl=abs(beam)-.242*along-1.41;
          float wake=sc==3 ? exp(-abs(curl)*.86-abs(along-3.)*.158)*smoothstep(-4.f,1.f,along) : 0.;
          slope+=wake*float2(.041,-.037)*cos(curl*13.-t*3.7);
          float run=dot(slope,e),crossSlope=dot(slope,float2(-e.y,e.x));
          float3 W=normalize(float3(-slope,1));
          float3 refl=reflect(-E,W);
          float f0=0.021+.979*pow(1.-saturate(dot(W,E)),5.f);
          float2 uv=v.pos.xy/(1.5*float2(mirror.get_width(),mirror.get_height()));
          float2 off=float2(crossSlope*.205,run*1.49+wave.z/dist0*2.);
          off*=smoothstep(1.f,16.f,dist0);
          float2 bx=float2(.0007,.0028);
          float3 ref=mirror.sample(lin,uv+off).rgb*.52;
          ref+=.23*mirror.sample(lin,uv+off+bx).rgb;
          ref+=.25*mirror.sample(lin,uv+off-bx).rgb;
          float crest=saturate(.49+run*7.9);
          float3 reflectedSky=float3(.014,.042,.094)+float3(.021,.027,.034)*crest;
          float moon=pow(saturate(dot(refl,normalize(float3(.9,-.46,.16)))),8.f);
          reflectedSky+=float3(.041,.053,.069)*moon;
          float3 vcol=cr*(.38+.27*crest)+reflectedSky*(.38+.47*crest);
          float zone=smoothstep(90.f,92.33f,t);
          col=mix(cr,vcol*.40+ref*(.49+.44*f0),zone);
          float2 ray=across/max(.08,-across.y);
          float ix=c.eye.x+(c.eye.y-117.)*ray.x;
          float yy=155.-.094*ix+.00019*ix*ix+6.*sin(ix/74.)-35.35-3.*sin(ix/48.)-2.*cos(ix/27.);
          float hx=c.eye.x+(c.eye.y-yy)*ray.x;
          float az7=hx+crossSlope*51.;float lamp7=floor(az7/17.+.5);
          float phase7=hash(float2(lamp7,2.511));
          float dd=abs(az7-lamp7*17.+(phase7-.5)*7.3);
          float band=pow(saturate(crest*1.12-.116),3.f);
          float streak=exp(-1.87*dd*dd)*band*smoothstep(6.f,29.f,dist0);
          col+=float3(.92,.384,.091)*streak*zone*(.42+.58*phase7)*(sc==5?.17:.37)*smoothstep(124.f,140.f,p.y);
          if(sc==3){
             float gateRay=c.eye.x+(c.eye.y-125.1)*ray.x;
             float k1=gateRay+109.+crossSlope*76.;
             float spread=exp(-abs(abs(k1)-3.14)*.68)+.36*exp(-abs(k1)*.63);
             col+=float3(1.34,.443,.079)*spread*(band*.84+.16*crest)*zone*smoothstep(125.f,132.f,p.y);
             float2 bow=float2(-96.37,140.71)+float2(-.68,-.733)*(t-97.)-c.eye.xy;
             float bb=dot(bow,float2(e.y,-e.x));
             float ahead=dot(bow,e)-dist0;
             float smear=exp(-abs(bb+crossSlope*14.)*3.41)*smoothstep(.8f,3.f,ahead)*(1.-smoothstep(5.f,16.f,ahead));
             col+=float3(1.52,.524,.102)*smear*band*zone;
             col+=wake*float3(.054,.064,.083)*crest;
          }
          col+=float3(.089,.132,.178)*pow(saturate((run+.008)*14.4),8.f)*(.16+.84*moon);
       }
    }
    float density=mix(.00126,.00098,night)*mix(.23,1.,smoothstep(15.f,132.f,rr));
    float fog=1.-exp(-max(0.,dist-42.)*density*(.46+.66*exp(-max(0.,p.z)*.043)));
    if(k==10)fog*=.29;
    if(sc==5&&rr>202.&&k!=9)fog*=.74;
    float3 mist=mix(float3(.356,.436,.553),float3(.62,.367,.271),dayend);
    mist=mix(mist,sc==5?float3(.017,.041,.057):float3(.017,.056,.124),night);
    if(k==9&&rr>543&&p.z>0.){
       float3 hills=mix(float3(.039,.098,.146),float3(.003,.009,.026),night);
       float h=fbm(p.xy*.023);
       col=hills*(.52+.8*h+.23*saturate(dot(N,L)));
       fog=saturate(fog+.061+.23*exp(-p.z*.028));
    }
    float falloff=exp(-max(0.,p.z-3.)*.068);
    float haze=falloff*(.36+.64*fbm(p.xy*.015))*smoothstep(55.f,236.f,dist);
    fog+=haze*(.113-.051*night);
    if(sc==3 && night>.0 && k!=10){
         float down=exp(-max(0.f,p.z-5.)*.071);
         float bankH=smoothstep(74.f,253.f,dist);
         float vapour=fbm(p.xy*.018+float2(-.008*t,.011*t)+p.z*.028);
         float filaments=1.0-smoothstep(7.f,32.f,p.z-12.*vapour);
         float f5=.39*bankH*down*smoothstep(.26f,.86f,vapour);
         fog+=night*(f5+.116*filaments*bankH);
         float across=smoothstep(220.f,540.f,dist);
         mist+=night*(float3(.004,.016,.027)*down+float3(.033,.03,.029)*across*(.36+vapour)*(.48+.52*down));
         if(k==9&&rr>543.){
             float ridge5=fbm(p.xy*.008+p.z*.002);
             float tier5=smoothstep(634.f,1142.f,rr);
             mist*=.56+ridge5*.40;
             mist+=night*(float3(.057,.056,.073)*tier5+float3(.024,.014,.013)*falloff);
             fog=mix(fog,.62+.26*tier5-.08*ridge5,night);
             col+=night*float3(.006,.022,.043)*(.26+.53*vapour+.41*ridge5);
             mist+=float3(.017,.006,.004)*exp(-abs(p.z-45.)*.017)*night;
         }
         if(rr<15. && p.z>4.){
           float soft5=pow(.5+.5*cos(6.283*(p.z-8.6)/6.72),2.f);
           col+=night*base*(.53+soft5*.33)*float3(.162,.271,.405);
         }
       }
       if(sc==3 && t>=44. && t<62.){
         float garden6=smoothstep(138.f,260.f,dist);
         if(k==9 && rr<187.)col*=float3(.84,.91,.87);
         if(k==9 && rr>240.)col*=float3(.69,.911,.961);
         if(rr>200.)fog*=.69+.14*garden6;
         if(k!=10 && p.z<23. && rr<187.)col*=mix(.81,1.,smoothstep(1.f,26.f,p.z));
       }
       col=mix(col,mist,min(.976,fog));
 }
 if((k==1||k==13)&&dist<6.f && (sc<3 || (sc==3&&(t<43.f||(t>=62.f&&t<80.f))))){
    col=enamel5(col,N,E,p,v.local,a.color.rgb,rough,sc,t,dist,wear5,pool5,crack5);
    // Suppress studio reflections where the key is cut by the artist's hands.
    float holder=smoothstep(26.6f,28.f,t)*(1.-smoothstep(32.f,34.9f,t)) + smoothstep(35.1f,37.f,t)*(1.-smoothstep(39.f,41.f,t));
    if(holder>.001){
      float3 light5=sc==2?normalize(float3(.49,-.5,.74)):sun(t);
      float shade5=occl(sh,p,sc,t,dot(N,light5));
      col*=mix(float3(1.),float3(.71,.666,.64),holder*(1.-shade5)*smoothstep(.13f,.75f,dot(N,light5)));
    }
 }
 return float4(max(col,0.),coverage);
}
struct Quad {float4 pos [[position]];float2 uv;};
vertex Quad postVertex(uint id [[vertex_id]]){
 float2 v=float2(id==2?2:0,id==1?2:0);
 return {float4(v.x*2-1,1-v.y*2,0.,1.),v};
}
fragment float4 bright(Quad q [[stage_in]],texture2d<float> c [[texture(0)]]){
 float2 d=1./float2(c.get_width(),c.get_height());float3 val=0;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
    float3 a=c.sample(lin,q.uv+float2(i,j)*d*1.42).rgb;
    val+=clamp(a-.31,0.,9.);
 }
 return float4(val/9,1);
}
float3 film(float3 c){
 c*=.89;
 float3 v=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
 return pow(saturate(v),float3(1./2.2));
}
// FILE optics5
fragment float4 grade(Quad q [[stage_in]],texture2d<float> zones [[texture(5)]],texture2d<float> c [[texture(0)]],depth2d<float> dep [[texture(1)]],texture2d<float> halo [[texture(2)]],device const Camera &cam [[buffer(1)]],texture2d<float> air [[texture(3)]],texture2d<float> dusk [[texture(4)]]){
 float2 uv=q.uv,px=1./float2(c.get_width(),c.get_height()),center=uv-.5;
 float t=cam.up.w,sc=cam.fwd.w;
 float4 core=c.sample(lin,uv);float3 rgb=develop5(uv,px,core,c,zones);
 float invZ=dep.sample(lin,uv);
 float z=.003/max(invZ,.00000001);
 float r0=hash(q.pos.xy);
 float2 rot=float2(cos(r0*2*pi),sin(r0*2*pi));
 float3 glow=0;
 float2 a=rot;float ao=0.;
 if(invZ>0.){
    float2 arc=float2(.903,.4297);
    for(int j=0;j<14;j++){
       float f=(float(j)+.64)/14.;
       float2 off=arc*float2(1.,1.7778);
       float sampleZ=.003/max(dep.sample(lin,uv+off*(px.x*1.12+.0118*f*f)),.00000001);
       float h=(z-sampleZ)/z;
       ao+=smoothstep(.0017f,.012f,h)*(1.-smoothstep(.023f,.14f,h));
       arc=float2(-.73737*arc.x-.67549*arc.y,.67549*arc.x-.73737*arc.y);
    }
    float reach=smoothstep(26.f,27.8f,t)*(1.-smoothstep(32.f,34.1f,t)) + smoothstep(35.1f,37.f,t)*(1.-smoothstep(39.f,41.f,t));
    if (reach>.002 && abs(core.w)<4.f) {
       float contact=0.;
       float2 dir5=float2(.897,.442);
       // Depth deltas in metres. Tight range for finger/brick and garment overlaps.
       float span=clamp(.015*cam.eye.w/(36.*max(z,.35f)),.0035f,.023f);
       for(int i=0;i<21;i++){
          float u5=(i+.35)/21.;
          float2 probe=uv+float2(1.,1.7778)*dir5*span*sqrt(u5);
          float nz=.003/max(dep.sample(lin,probe),.00000001);
          float dz=z-nz;
          contact+=smoothstep(.003f,.012f,dz)*(1.-smoothstep(.021f,.046f,dz))*(1.-.61*u5);
          dir5=float2(-.73737*dir5.x-.67549*dir5.y,.67549*dir5.x-.73737*dir5.y);
       }
       rgb*=1.-reach*min(.48f,contact*.073f)*(1.-smoothstep(.91f,4.f,abs(core.w)));
    }
    rgb*=max(.45,1.-ao*.072*(1.-smoothstep(140.f,430.f,z))*(1.-.84*smoothstep(.52f,4.31f,abs(core.w))));
 }
 for(int j=0;j<14;j++){
    float f=(float(j)+.35)/14.;
    glow+=halo.sample(lin,uv+a*float2(.022,.0391)*f*f).rgb*(1.6-f);
    a=float2(-.73737*a.x-.67549*a.y,.67549*a.x-.73737*a.y);
 }
 rgb+=glow*(sc<=2?.014:.016+.011*smoothstep(71.f,86.f,t));
 if(sc>=3){
    float night=smoothstep(75.f,89.f,t);
    float day=smoothstep(40.f,53.f,t)*(1.-smoothstep(63.f,71.f,t));
    rgb+=day*float3(.069,.037,.015)*exp(-distance(uv,float2(.016,.227))*3.31);
    rgb+=night*float3(.018,.011,.006)*exp(-distance(uv,float2(.117,.631))*7.2);
 }
 if(sc==3){
    float break7=smoothstep(47.f,54.f,t)*(1.-smoothstep(59.7f,62.f,t));
    if(break7>.001){
        float v7=uv.x-.49*uv.y+.067*sin(.43*t);
        float beams7=.14+.39*exp(-abs(v7-.096)*13.)+.29*exp(-abs(v7+.14)*24.)+.12*exp(-abs(v7+.042)*56.);
        float veil7=exp(-3.*length(uv-float2(-.021,.114)));
        float range7=smoothstep(4.f,46.f,z);
        rgb*=1.+break7*float3(.07,.024,-.013);
        rgb+=break7*float3(.78,.51,.258)*veil7*(beams7+.23)*(.13+.87*range7);
    }
    if(t>56.3 && t<60.2){
        float3 jewel=float3(-.52,-.62,77.55)-cam.eye.xyz;
        float2 gl=float2(dot(jewel,cam.right.xyz),-dot(jewel,cam.up.xyz))*cam.eye.w/(dot(jewel,cam.fwd.xyz)*float2(36.,20.25));
        float2 ray=(uv-.5-gl)*float2(1.,.5625);
        float z7=exp(-pow(abs(t-58.42)*2.36,2.f));
        float hot7=exp(-length(ray)*182.);
        float shaft7=exp(-abs(ray.x)*23.-abs(ray.y+.027*ray.x)*1883.);
        rgb+=float3(1.,.73,.34)*z7*(2.72*hot7+.41*shaft7+.22*exp(-length(ray)*22.));
    }
    float late=smoothstep(66.f,75.f,t)*(1.-smoothstep(78.f,85.f,t));
    if(t>=62. && t<80.)rgb*=mix(float3(.94,1.,1.025),float3(.84,.88,.98),smoothstep(70.f,76.f,t));
    float sunGlow=exp(-5.*distance(uv,float2(.046,.269)));
    rgb+=late*sunGlow*float3(.23,.079,.021);
 }
 if(sc==1){
    float glass=1.-smoothstep(11.f,12.f,t);
    float streak=exp(-abs(uv.x+.13*uv.y-.91-.046*t)*19.)+.39*exp(-abs(uv.x+.19*uv.y-.17+.051*t)*63.);
    rgb+=float3(.016,.038,.054)*streak*glass;
    float wall=exp(-abs(uv.x-.036-.038*t+.031*uv.y)*97.);
    float beam=exp(-abs(uv.x-.27+.38*uv.y+.071*t)*11.)*pow(1.-uv.y,2.f);
    rgb+=float3(.015,.041,.066)*beam*glass;
    rgb+=float3(.082,.157,.19)*wall*(1.-smoothstep(.5f,4.7f,t));
    rgb+=float3(2.87,.716,.071)*smoothstep(13.11f,15.f,t)*exp(-dot(center,center)*3.9);
 }
 if(sc==2){
    rgb+=float3(2.12,.51,.06)*(1.-smoothstep(14.92f,16.f,t));
    float plume=fbm(uv*float2(3.6,1.84)+float2(.042,.18)*t);
    rgb+=float3(.19,.081,.014)*plume*plume*(1.-smoothstep(17.3f,23.f,t))*pow(saturate(1.-uv.y),2.f);
    float pane=uv.x+.42*uv.y-.13*sin(t*.28);
    float ray=.8*exp(-151.*pow(abs(pane-.723),2.f))+.52*exp(-490.*pow(abs(pane-.966),2.f));
    ray*=smoothstep(18.f,23.f,t)*(1.-smoothstep(29.f,34.f,t));
    rgb+=float3(.127,.156,.177)*ray*(.41+plume)*pow(1.-uv.y,2.5f);
    rgb+=float3(.021,.04,.055)*exp(-length(uv-float2(.9,.012))*3.59)*smoothstep(18.f,22.f,t);
    rgb+=float3(.137,.033,.003)*exp(-length(uv-float2(.13,.51))*5.14)*smoothstep(24.f,28.f,t)*(1.-smoothstep(31.f,33.f,t));
    rgb*=float3(.86,.909,.95);
 }
 if(sc<=2){
   for(int i=0;i<3;i++){
     float2 v=uv*float2(17,9)*(1.+float(i)*.43)+float2(.072*t,.114*t)*float(i+1);
     float2 cell=floor(v);
     float factor=hash(cell+23.8);
     float2 pos=.19+.62*float2(hash(cell+1.03),hash(cell+1.94));
     pos.x+=.114*sin(t*1.23+factor*18.2);
     float dust=exp(-distance(fract(v),pos)*(57.-i*11.));
     float glint=.17+.83*pow(abs(sin(factor*29.-t*.84)),3.f);
     rgb+=float3(.14,.116,.099)*smoothstep(.72f,.98f,factor)*dust*glint;
   }
 }
 rgb*=max(.44,1.-(sc<3?1.27:.94)*dot(center,center));
 float3 col=film(rgb);
 float lifted=dot(col,float3(.267,.67,.063));
 float vsNight=smoothstep(76.f,89.f,t);
 float3 neg=mix(float3(.023,.029,.034),float3(.006,.023,.036),vsNight);
 col=col*1.035-neg*saturate(lifted*11.)*(1.-lifted);
 col=mix(col,float3(lifted),.035+vsNight*.025);
 float lum=dot(col,float3(.245,.65,.105));
 col=mix(float3(lum),col,sc>2?.965:.936);
 col+=float3(.0,.011,.014)*(1.-lum)*smoothstep(.02f,.21f,lum);
 col*=float3(1.017,1.,.981);
 col+=float3(.005,.013,.021)*pow(1.-col,float3(3.));
 col+=(hash(q.pos.xy+fract(t*.614)*13.)-.5)*.014;
 return float4(col,1.);
}
