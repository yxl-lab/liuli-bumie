// Curved glaze over a diffuse fired body. Separate reflected source geometry,
// pooled pigment, grazing color and neutral surface flashes.
float softCard5(float3 R,float3 A,float3 X,float w,float h,float soft){
    A=normalize(A);
    float3 B=normalize(cross(A,X));
    float3 C=cross(B,A);
    float v=dot(R,A);
    float2 d=abs(float2(dot(R,C),dot(R,B)))/max(.13f,v);
    float2 f=smoothstep(float2(w,h)-soft,float2(w,h)+soft,d);
    return (1.-f.x)*(1.-f.y)*saturate(v*3.);
}
float3 enamel5(float3 lit,float3 N,float3 V,float3 p,float3 local,float3 raw,
               float rough,float sc,float t,float dist,float wear,float pool,float crackline) {
    float eave=float(sc==3 && t>=62. && t<80.);
    float cool=float(sc==1);
    float kiln=float(sc==2);
    float3 R=reflect(-V,N);
    float v=saturate(dot(V,N));
    float side=pow(1.-v,2.25f);
    float F=.042+.82*pow(1.-v,5.f);
    float2 uv=local.xz+local.y*float2(.73,-.37);
    float tint=fbm(uv*32.4+pool*.81);
    float specWt=(1.-smoothstep(.18f,.51f,rough))*(1.-.86*crackline);
    float darkgreen=float(raw.g>1.36*raw.r && raw.b>.53*raw.r);
    float ochre=float(raw.r>.068 && raw.g<.66*raw.r);
    float porcelain=float(raw.b>.211&&raw.r>.43);
    float3 B=float3(1.,0,0);
    if(sc==3) B=float3(0,1.,0);
    float dusk=smoothstep(60.f,76.f,t)*(1.-smoothstep(78.f,85.f,t));
    float3 cn=sc==3?float3(-1.,0.,0.):float3(0.,-1.,0.);
    float3 anchor=sc==1?float3(0,-.046,1.29):float3(.01,-.05,1.07);
    if(sc==3)anchor=eave>.5?float3(-7.65,-.3,44.35):float3(-7.71,-1.24,3.21);
    float3 shift=(p-anchor)*(sc==1?.97f:sc==2?.70f:.12f);
    float3 right=normalize(cn+B*.97+float3(0.,0.,.52)-shift);
    float3 left=normalize(cn-B*.88+float3(0.,0.,.49)-shift);
    float3 up=normalize(cn*.24+float3(0,0,1.)-B*.24-shift);
    float feather=.031+rough*rough*.93;
    float3 x=normalize(B+float3(0,0,.16));
    float a=softCard5(R,right,x,.115,.49,feather);
    float b=softCard5(R,left,B,.12,.76,feather);
    float k=softCard5(R,up,x,.911,.096,feather);
    float m=softCard5(R,cn-.53*B+float3(0,0,.091)-shift,B,.636,.049,feather);
    float3 key=mix(float3(.48,.85,1.),float3(1.,.76,.42),dusk);
    float3 fill=mix(float3(1.,.43,.098),float3(.23,.64,1.),cool);
    float3 rim=float3(1.,.81,.51);
    float3 light=key*(a*5.1+k*7.9)+fill*(b*6.8)+rim*m*3.7;
    float waterline=exp(-abs(R.z+.23+.23*dot(R,B))*9.);
    float3 env=waterline*mix(float3(.11,.67,.67),float3(1.,.38,.068),smoothstep(-.2f,.6f,dot(R,B)));
    float creek=pow(saturate(dot(R,normalize(cn-.55*B+float3(0,0,-.42)))),9.f);
    float skyweight=smoothstep(-.08f,.61f,R.z);
    env+=float3(.083,.29,.63)*skyweight*(.18+.68*pool);
    env+=float3(.115,.71,.58)*creek*(.32+.64*porcelain);
    if(sc==2){
       float3 fire=normalize(float3(-.755,1.011,1.17)-p);
       light+=float3(1.,.197,.012)*pow(saturate(dot(R,fire)),8.f)*6.3;
       light+=float3(1.,.33,.045)*pow(saturate(dot(R,normalize(float3(-1.63,-1.46,1.9)-p))),18.f)*3.65;
    }
    if(sc==1){
       float3 warm=normalize(float3(.108,-.138,1.367)-p);
       light+=float3(1.,.293,.028)*pow(saturate(dot(R,warm)),23.f)*8.72*smoothstep(7.5f,14.2f,t);
    }
    if(sc==3){
       float band=pow(saturate(dot(R,sun(t))),17.f);
       light+=float3(1.,.61,.31)*(band*2.6);
       light+=float3(.128,.677,1.)*softCard5(R,normalize(float3(-.32,-.88,.07)),B,.12,.64,feather)*4.4;
    }
    // A small, non-spectral glancing luster is confined to the clearcoat.
    float phase=2.3*v+.48*tint+.21*pool+.57*dot(R,B);
    float3 play=.56+.44*cos(float3(0.,2.094,4.189)+phase*3.87+.8);
    float tintWeight=(.26+.49*side+.19*eave)*(.98-.56*porcelain);
    float3 polish=mix(float3(1.),play*1.6+.09,tintWeight);
    float3 reflected=(light*.79+env*1.36)*polish*F;
    float grazing=(.81*side+.245*pow(saturate(1.-abs(v-.36)),7.f));
    reflected+=play*play*grazing*(.06+.146*pool)*(.81-.52*porcelain);
    float3 color=lit;
    // Sunset reflected along the convex return and the opposite sky in the recess.
    float three=dot(R,B);
    float duskEdge=pow(saturate(dot(R,normalize(cn*.82+B*.43+float3(0,0,.34)))),10.f);
    float arch=pow(saturate(dot(R,normalize(cn*.48-B*.44+float3(0,0,.017)))),8.f);
    float sweep=exp(-abs(.51*three-R.z+.29)*6.9);
    float3 silk=float3(.205,.042,.012)*duskEdge+
                float3(.026,.04,.187)*arch+float3(.126,.021,.091)*sweep;
    float mask=mix(.18,.85,eave)*(.39+1.07*side)*(.67+.47*tint);
    reflected+=silk*mask*(1.-.85*porcelain);
    if (eave>.5) {
       float large=fbm(p.xy*3.6+p.z*.39);
       float celadon=smoothstep(.266f,.67f,large*.67+.33*pool);
       color*=mix(float3(.67,.55,.88),float3(1.03,1.14,1.),celadon);
       color+=float3(.05,.013,.007)*darkgreen*smoothstep(.43f,.71f,large);
    }
    float cel=(.23+.77*pool)*darkgreen;
    color+=cel*(.27+.49*v)*mix(float3(.0,.014,.05),float3(.002,.067,.048),smoothstep(.29f,.77f,tint));
    color*=1.+float3(-.18,.025,.27)*darkgreen;
    color+=ochre*float3(.058,.015,.0007)*pool;
    color+=porcelain*float3(.021,.035,.049)*(.15+.85*v);
    // Secondary returns from the courtyard: azure skylight above the cornice,
    // amber workshop and wine-coloured wood behind the camera. Driven by R.
    float cold6=softCard5(R,cn*.34-B*.53+float3(0.,0.,.91)-shift,B,.72,.165,feather+.02);
    float copper6=softCard5(R,cn*.71+B*.57-float3(0.,0.,.19)-shift,x,.55,.114,feather);
    float iris6=softCard5(R,cn*.71-B*.78+float3(0.,0.,.15)-shift,x,.30,.74,feather);
    float3 red6=mix(float3(1.,.29,.066),float3(.89,.083,.22),.27+.63*eave);
    float3 coat6=mix(float3(.097,.533,.94),float3(.084,.906,.689),.33+.55*pool)*cold6*3.76+
                 red6*copper6*4.3+float3(.453,.178,.71)*iris6*2.35;
    float3 tilted6=.52+.48*cos(float3(.41,2.51,4.59)+5.73*v+.65*pool+1.42*dot(R,B)+.72*tint);
    float area6=(.33+.64*side+.21*pool)*(1.-.86*porcelain);
    reflected+=F*coat6*mix(.73,1.14,eave)*(.45+area6);
    reflected+=tilted6*tilted6*(.119*area6)*(.31+.69*pool+.40*side);
    color*=mix(float3(.88,.93,.94),float3(1.05,1.,.96),smoothstep(.2f,.81f,tint));
    color*=1.-.14*crackline;
    color+=reflected*(.35+.65*specWt)*(.88+.36*tint)*(.98-.21*wear);
    return mix(lit,color,1.-smoothstep(eave>.5?2.1f:1.6f,eave>.5?5.9f:3.7f,dist));
}
