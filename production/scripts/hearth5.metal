    // v5. Small occupied rooms and paper shades, outside the northern wall.
    // This surface path is evaluated in the river mirror as well.
    if(sc==3 && k==31){
       float seq=hash(floor(p.xy/float2(3.8,4.1)));
       float burn=smoothstep(75.f+3.f*seq,82.f+4.f*seq,t);
       float grad=pow(.5+.5*sin(p.z*1.47-.5+seq),2.f);
       float shade=.46+.54*grad;
       float flame=.978+.012*sin(5.7*t+seq*32.)+.01*sin(t*9.1+seq*53.);
       float uneven=.51+.69*noise(p.xy*float2(.73,.93)+p.z*.42)+.16*noise(p.xz*1.98);
       float3 trans=al*emit*flame*uneven*shade*float3(1.41,1.156,.81);
       if(emit>3.)trans=al*emit*flame*float3(1.06,.83,.60)*(.56+.46*saturate(dot(N,E)));
       col=(1.-burn)*base*(.311*illumination+.19*sunC*d*occ)+burn*trans;
    }
    if(sc==3 && night>.0001 && k!=10 && k!=31 && p.z<27.){
       float3 amber=float3(1.,.342,.071);
       if(k==11 && p.y>103. && p.y<139. && p.z>0. && emit>5.){
          col*=float3(.356,.177,.081);
       }
       if(p.y>77. && p.y<140.){
           float3 portal5=p-float3(-109.,122.42,1.67);
           float g5=1.56/(1.24+dot(portal5,portal5));
           float3 lamps5=p-float3(-109.+sign(p.x+109.)*3.47,124.84,3.21);
           g5+=.53/(.79+dot(lamps5,lamps5));
           float3 step5=p-float3(-109.+sign(p.x+109.)*2.96,127.35,1.49);
           g5+=.44/(.64+dot(step5,step5));
           float3 wash=amber*g5*(base+.037);
           if(p.z>4. && p.y<119.){
              float3 c5=p-float3(-119.5,113.67,6.65);
              float3 b5=p-float3(-65.,115.68,6.42);
              float3 a5=p-float3(-51.,100.44,7.32);
              float3 d5=p-float3(-79.,106.58,6.95);
              float3 e5=p-float3(9.,104.26,7.55);
              float g=8.42/(3.+dot(c5,c5))+8.95/(3.+dot(b5,b5))+10.26/(3.+dot(a5,a5))+9.2/(4.+dot(d5,d5))+8.5/(3.+dot(e5,e5));
              wash+=amber*(.059+.45*base)*g;
           }
           col+=wash*night;
           if(k==9 && p.z>1.1)col*=mix(float3(1.),float3(.62,.65,.72),night*.82);
       }
       if(k==11 && p.y<86. && rr>31.)col*=float3(1.54,1.12,.86);
       if((k==8||k==13)&&rr>22.)col+=night*float3(.012,.031,.051)*saturate(N.z*.82+.14);
    }
