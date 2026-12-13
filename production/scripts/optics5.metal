// Sensor is 36 mm wide. Blender perspective projection + a thin aperture at
// the camera origin. A positive signed disk projects in FRONT of the focus.
float signedDisk(float iz,float2 optic){
    float x=(iz-optic.x)*optic.y;
    // Limit pathological depths continuously at the macro end of a move.
    return x*rsqrt(sqrt(1.+x*x*x*x));
}
float circleAt(float rz,float2 optic,float limit){
    return limit*signedDisk(rz/.003f,optic);
}
float2 project6(float3 p,device const Camera &cam){
 float3 delta=p-cam.eye.xyz;
 return float2(dot(delta,cam.right.xyz),-dot(delta,cam.up.xyz))*cam.eye.w/(max(dot(cam.fwd.xyz,delta),.012f)*float2(36.,20.25));
}
fragment float4 negative5(Quad q [[stage_in]],texture2d<float> c [[texture(0)]],depth2d<float> dep [[texture(1)]],device const Camera &cam [[buffer(1)]],texture2d<float> air [[texture(3)]],texture2d<float> dusk [[texture(4)]],constant float &stop [[buffer(4)]],device const Camera &earlier [[buffer(5)]],device const Camera &later [[buffer(6)]]){
    float2 uv=q.uv;
    float w=float(c.get_width());
    float limit=w*.0063;
    float2 opt=float2(1./max(.012f,cam.right.w),cam.eye.w*cam.eye.w/(72000.*max(stop,1.f)*.0063));
    float4 raw=c.sample(lin,uv);
    float z=dep.sample(lin,uv);
    if(z<=.000000005){
       float2 u=uv-.5;
       float3 dir=normalize(cam.fwd.xyz+(cam.right.xyz*u.x-cam.up.xyz*u.y*.5625)*36/cam.eye.w);
       raw.rgb=sky(dir,cam.up.w,air,dusk);
    }
    // Exposure on the moving dolly. Reproject geometry only; no temporal
    // accumulation, no transport through discontinuities, no double images.
    if(z>.000000005 && cam.up.w>41.0){
       float2 delta=uv-.5;
       float3 pos=cam.eye.xyz+(.003/z)*(cam.fwd.xyz+(cam.right.xyz*delta.x-cam.up.xyz*delta.y*.5625)*(36./cam.eye.w));
       float2 d=(project6(pos,later)-project6(pos,earlier))*.5;
       float speed=length(d*float2(w,w*.5625));
       bool onTile8=cam.fwd.w==3 && cam.eye.z>41. && cam.eye.z<45.3 && cam.eye.x> -10. && cam.eye.x< -7.8;
       float span6=onTile8?min(3.6f*w/3840.f,speed*.267f):min(11.f*w/3840.f,speed*.298f);
       if(span6>.62){
           d*=span6/max(.001f,speed);
           float3 sum=raw.rgb;
           float norm=1.;
           for(int i=-4;i<5;i++){
              if(!i)continue;
              float2 at=uv+d*(i*.11111f);
              float zi=dep.sample(lin,at);
              float weight=(1.-smoothstep(.006f,.051f,abs(z-zi)/z))*(1.-.018*i*i);
              sum+=weight*c.sample(lin,at).rgb;
              norm+=weight;
           }
           raw.rgb=mix(raw.rgb,sum/norm,smoothstep(.62f,1.78f,span6)*smoothstep(41.f,42.8f,cam.up.w));
       }
    }
    // Guard against individual hot specular samples lighting a whole disk.
    float top=max(max(raw.r,raw.g),raw.b);
    raw.rgb*=min(1.f,(3.6f+sqrt(max(0.f,top))*.7f)/max(.01f,top));
    return float4(raw.rgb,circleAt(z,opt,limit));
}
// Dilate foreground disks in tiles for scatter-as-gather without a fixed edge.
fragment float4 bounds5(Quad q [[stage_in]],texture2d<float> c [[texture(0)]]){
    float2 d=1./float2(c.get_width(),c.get_height());
    float val=0.;
    for(int y=-7;y<=7;y+=2)for(int x=-7;x<=7;x+=2)
       val=max(val,c.sample(lin,q.uv+float2(x,y)*d).w);
    return float4(val,0,0,1);
}
constexpr sampler point5(filter::nearest,address::clamp_to_edge);
constexpr sampler mip5(filter::linear,mip_filter::linear,address::clamp_to_edge);
float3 develop5(float2 uv,float2 px,float4 origin, texture2d<float> c, texture2d<float> zones){
    float maxFront=0.; float2 unit=1./float2(zones.get_width(),zones.get_height());
    // 16px tiles. The limit is about 24px at UHD.
    for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)
       maxFront=max(maxFront,zones.sample(point5,uv+float2(x,y)*unit).x);
    float rad=abs(origin.w);
    float stretch=max(maxFront,rad);
    if(stretch<.55f)return origin.rgb;
    // Primary disk. Reject samples unable to cover the requested pixel.
    float3 fg=0, bg=0; float fw=0.,bw=0.,extra=0.;
    // Sample along a Fermat spiral. Anchoring the pattern to the pixel lattice
    // avoids time-varying dithering at a rack focus.
    float2 u=float2(.99932,.03687);
    float maxR=max(rad,.5f);
    int count=(maxR<2.8f?16:(maxR<8.f?32:48));
    float stepR=1./float(count);
    float lod=clamp(log2(maxR*.139),0.f,1.94f);
    float centerW=.5+3.*(1.-smoothstep(.6f,1.6f,maxR));
    bg=origin.rgb*centerW;bw=centerW;
    for(int j=0;j<count;j++){
       float s=sqrt((float(j)+.69)*stepR);
       float r=maxR*s;
       float2 loc=uv+px*u*r;
       float4 light=c.sample(lin,loc);
       float disk=light.w;
       if(lod>.04f && abs(disk-origin.w)<2.5f){
           float4 low=c.sample(mip5,loc,level(lod));
           light.rgb=mix(light.rgb,low.rgb,1.-smoothstep(.38f,1.87f,abs(low.w-disk)));
       }
       float cover=1.-smoothstep(-.62f,.62f,r-abs(disk));
       float zGate=1.-smoothstep(.67f,2.15f,disk-origin.w);
       float sameSide=1.-smoothstep(1.2f,3.35f,abs(origin.w-disk));
       // Foreground defocus cannot borrow distant surface color for its core.
       float w=cover*mix(zGate,sameSide,smoothstep(-.25f,.79f,origin.w));
       bg+=light.rgb*w;bw+=w;
       if(maxFront<=rad+1.6 && disk>origin.w+.65){
          float v=cover*smoothstep(.65f,2.f,disk-origin.w)*min(1.f,rad*rad/(disk*disk+.01));
          fg+=light.rgb*v;fw+=v;
       }
       u=float2(-.7373689*u.x-.6754903*u.y,.6754903*u.x-.7373689*u.y);
    }
    float3 val=mix(origin.rgb,bg/max(bw,.01f),smoothstep(.55f,1.32f,rad));
    float alpha=saturate(fw*stepR);
    if(maxFront>rad+1.6f){
       float lod2=clamp(log2(maxFront*.177),0.f,2.f);
       for(int j=0;j<32;j++){
         float rr=maxFront*sqrt((float(j)+.28)/32.);
         float2 pos=uv+u*px*rr;
         float4 b=c.sample(mip5,pos,level(lod2));
         float w=(1.-smoothstep(-1.f,1.f,rr-b.w))*smoothstep(rad+.45f,rad+2.0f,b.w);
         w*=min(3.2f,maxFront*maxFront/max(.37f,b.w*b.w));
         fg+=b.rgb*w;extra+=w;
         u=float2(-.7373689*u.x-.6754903*u.y,.6754903*u.x-.7373689*u.y);
       }
       alpha=saturate(extra/32.);
    }
    return mix(val,fg/max(fw+extra,.001f),alpha);
}
