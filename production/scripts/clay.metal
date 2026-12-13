#include <metal_stdlib>
using namespace metal;
struct Vertex {float4 p,n;};
struct Camera {float4 eye,right,up,fwd;float4x4 obj[1];};
struct Vary {float4 pos [[position]];float3 p,n,local;float mat [[flat]];};
vertex Vary draw(uint i [[vertex_id]],device const Vertex *v [[buffer(0)]],device const Camera &c [[buffer(1)]]){
 Vertex a=v[i];float4x4 m=c.obj[int(a.n.w)];float3 p=(m*float4(a.p.xyz,1)).xyz;
 float3 d=p-c.eye.xyz;float w=dot(d,c.fwd.xyz),l=c.eye.w/18.;
 return {float4(dot(d,c.right.xyz)*l,dot(d,c.up.xyz)*l*1.77777778,.003,w),p,(m*float4(a.n.xyz,0)).xyz,a.p.xyz,a.p.w};
}
struct Material{float4 color,props;};
fragment float4 surface(Vary v [[stage_in]],device const Material *m [[buffer(0)]],device const Camera &c [[buffer(1)]]){
 if(int(m[int(v.mat)].color.w)==32 || (c.fwd.w==1 && int(m[int(v.mat)].color.w)==7))discard_fragment();
 float a=pow(m[int(v.mat)].color.r,.45f);float s=.59+.4*dot(v.n,normalize(float3(-.7,-.2,.7)));
 return float4(float3(a*s+.08),1);
}
