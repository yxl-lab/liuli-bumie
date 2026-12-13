       // Night facade. All illumination here is in scene-linear radiance.
       // Pass 2 supplies fully resolved opaque steel, stairs, windows and lights.
       // Pass 1 remains the river reflection. Treat its tiny panels as a mixture.
       float3 ice8=float3(.46,.76,1.);
       float3 fire8=float3(1.,.518,.199);
       float a8=atan2(p.y,p.x);
       float ang8=round(a8*(4./pi))*(pi*.25);
       float2 side8=float2(cos(ang8),sin(ang8));
       float dep8=dot(p.xy,side8);
       float u8=dot(p.xy,side8.yx*float2(-1.,1.));
       float phase8=fract((p.z-10.7)/7.416);
       float inset8=1.-smoothstep(3.82f,5.49f,rr);
       float shine8=pow(saturate(dot(R,normalize(float3(-.61,.76,.22)))),16.f);
       float wing8=(1.-smoothstep(.025f,.225f,phase8))*step(10.699f,p.z);
       float axis8=abs(dot(N,E));
       float trim8=exp(-abs(R.z-.047)*12.);
       float turn8=pow(saturate(dot(R,normalize(float3(-.067,.978,.206)))),42.f);
       float inboard8=(1.-smoothstep(.84f,1.f,phase8))*smoothstep(.04f,.4f,phase8);
       if(k==7){
          // Follow a ray through parallel laminates, with a view-dependent
          // lateral shift in screen coordinates. No depth-ordered alpha dither.
          float ior8=1.515;
          float cosT8=sqrt(saturate(1.-(1.-axis8*axis8)/(ior8*ior8)));
          float rs8=(axis8-ior8*cosT8)/(axis8+ior8*cosT8);
          float rp8=(ior8*axis8-cosT8)/(ior8*axis8+cosT8);
          float base8=.5*(rs8*rs8+rp8*rp8);
          float fres8=2.*base8/(1.+base8);
          float3 absorb8=exp(-float3(.112,.026,.016)/cosT8);
          float3 transmittedColor8=fire8*(.023+.207*inset8)+ice8*.044;
          if(v.passID==0){
             float2 size8=float2(transmitted8.get_width(),transmitted8.get_height());
             float2 spos8=v.pos.xy/size8;
             float2 dn8=float2(dot(N,c.right.xyz),-dot(N,c.up.xyz));
             float thick8=mix(.028,.014,smoothstep(7.6f,10.6f,p.z));
             float2 shift8=-dn8*thick8*(1.-axis8/(ior8*cosT8))*c.eye.w/(float2(36.,20.25)*max(dist,.7f));
             float2 off8=spos8+shift8;
             float2 delta8=float2(.42,.34)/size8;
             float2 cross8=float2(-delta8.y,delta8.x)*float2(.5625,1.777778);
             transmittedColor8=transmitted8.sample(lin,off8).rgb*.48;
             transmittedColor8+=(transmitted8.sample(lin,off8+delta8).rgb+
                  transmitted8.sample(lin,off8-delta8).rgb+
                  transmitted8.sample(lin,off8+cross8).rgb+
                  transmitted8.sample(lin,off8-cross8).rgb)*.13;
          }
          // Dusk reflected off the panels; include layered sky, a distant
          // riverfront luminance profile and a few defocused architectural keys.
          float variance8=.91+.19*saturate((rough-.038)*40.);
          float3 reflected8=sky(R,t,air,dusk)*float3(1.52,2.1,2.49);
          float bearing8=atan2(R.y,R.x);
          float nearby8=exp(-abs(R.z+.082)*13.);
          float veil8=pow(saturate(.5+.5*cos(bearing8*7.6+.71)),6.f);
          float low8=exp(-abs(R.z+.132+.024*sin(13.*bearing8))*33.);
          float glint8=pow(saturate(dot(R,normalize(float3(-.341,.909,.233)))),83.f);
          reflected8+=ice8*(.051+.241*trim8+.174*shine8+.82*glint8+.372*turn8);
          reflected8+=fire8*((.035+.49*veil8)*nearby8+.262*low8);
          float view8=pow(saturate(1.-axis8),3.f);
          float eyeline8=exp(-abs(R.z-.151)*43.);
          float rim8=exp(-abs(R.z+.018)*58.);
          reflected8+=float3(.74,.907,1.)*(rim8*.262+eyeline8*.418)*(.18+.82*shine8);
          float3 shade8=transmittedColor8*absorb8*(1.-fres8);
          float3 env8=reflected8*fres8*variance8;
          // Tall sources at the riverfront skim each adjacent octagonal facet.
          float sk8=exp(-abs(R.x+.642)*32.-abs(R.z-.121)*4.9);
          env8+=ice8*sk8*.229*(.32+.68*inboard8);
          float flank8=exp(-abs(abs(u8)/max(.03,dep8)-.413)*71.);
          float line8=exp(-abs(phase8-.087)*68.);
          col=shade8+env8+flank8*ice8*(.021+.21*view8);
          col+=float3(.045,.103,.133)*view8+ice8*.092*line8*wing8;
          col+=fire8*.019*exp(-abs(phase8-.165)*17.)*inset8;
          coverage=1.;
       }else if(k==25){
          col=al*(emit*.67+.073)*(.66+.18*pow(axis8,2.f));
       }else if(k==26){
          col=sqrt(al)*(.13+.18*trim8+.235*turn8+.282*shine8);
          col+=float3(.88,.966,1.)*emit*(.36+1.26*hot+.36*shine8);
          col+=fire8*(.049+.097*hot);
       }else if(k==24){
          if(emit<1.)col=sqrt(al)*(.24+.14*hot+.095*shine8);
          else col=al*(.31*emit+.14)+float3(.022,.011,.009);
       }else if(k>=21 || (k==3 && inset8<=.97)){
          float val8=k==22?.11:(k==23?.41:.64);
          float3 metal8=sqrt(max(al,0.));
          float rise8=.5+.5*dot(N,normalize(float3(-.734,.437,.78)));
          col=metal8*val8*(ice8*(.108+.211*rise8+.39*trim8+.35*turn8+.45*shine8)
                    +fire8*(.056+.35*hot+.244*wing8));
          col+=metal8*val8*pow(saturate(dot(R,normalize(float3(-.51,.49,-.435)))),76.f);
          col*=.74+.26*axis8;
       }else if(k==12){
          if(p.z<81.8)col=al*(.116+.472*emit)*(.33+.49*inboard8);
          else col=fire8*(.69+.414*axis8);
       }else if(k==3){
          col=fire8*(.024+.057*hot+.092*inboard8)*(.4+.6*axis8);
          if(p.z>81.5)col=fire8*(.65+.56*shine8);
       }
