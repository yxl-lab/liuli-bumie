// 南城 • facade returns, silhouettes and a restrained night palette.
// 40 apartment panels | 41 trim | 42 glass | 43 occupied rooms | 44 crown
// 45 office and storefront interiors | 46 curtain wall
float3 city7(float3 p,float3 local,float3 N,float3 E,float3 tint,float emit,float dist,int k){
    float grazing=pow(1.-saturate(dot(N,E)),3.f);
    float moon=saturate(dot(N,normalize(float3(-.83,-.37,.72))));
    float3 view=reflect(-E,N);
    float haze=smoothstep(205.f,1600.f,dist);
    float top=smoothstep(1.f,55.f,p.z);
    float street=exp(-max(0.f,p.z-3.f)*.13f)*(.1+.9*noise(.08*p.xy));
    float3 veil=float3(.015,.033,.054)+float3(.024,.013,.006)*(1.-top);
    float3 sky=float3(.038,.088,.129);
    float3 lamp=float3(.089,.043,.014);
    float3 c;
    float u=abs(N.x)>abs(N.y)?local.y:local.x;
    // Avoid high frequency contrast on thin mullions at long focal distances.
    float pixel=saturate((dist-180.)/1200.);
    float fHeight=k==45||k==46?3.78:3.13;
    float floorPhase=fract(p.z/fHeight);
    if(k==43 || k==45){
        // Blinds and the bright top strip of a ceiling seen behind dark sills.
        float sheers=noise(float2(u*1.3,p.z*.32+dot(p.xy,float2(.62,.24))));
        float ceiling=smoothstep(.33f,.68f,floorPhase);
        float os=sin(4.47*u+.03);
        float mullion=1.-(.47f-.31f*pixel)*smoothstep(.69f,.999f,os);
        float shade=(.23+sheers*.93)*(.37+.92*ceiling);
        float roomShade=mix(shade,.63f,.47f*pixel);
        c=tint*emit*roomShade*mullion*(k==43?.97:1.03);
        c*=.94+.15*moon-.33*grazing;
        c+=sky*.063;
    }else if(k==44){
        c=emit*tint*(.93-.51*grazing);
    }else if(k==42 || k==46){
        float reflection=noise(view.xy*4.2+float2(local.z*.064,2.4));
        float env=.048+.24*grazing+.12*moon+.26*reflection*reflection;
        c=sky*env+lamp*street*.55+tint*.02;
        if(k==46){
            float shade=noise(float2(u*.55+2.5,p.z*.61));
            c*=.63+shade*.62;
            c+=sky*(.025+.12*top)*smoothstep(.65f,.91f,floorPhase);
        }
    }else{
        float brightness=.27+.86*moon+.29*grazing+.45*top;
        c=tint*(sky*brightness+lamp*street*1.6)+float3(.002,.004,.006);
        c*=.72+.35*noise(p.xy*.094+p.z*.139);
        c+=.033*lamp*(noise(p.xy*.24+float2(0,p.z*.031)));
    }
    c+=lamp*street*.11;
    return mix(c,veil,.047+.79*haze);
}
