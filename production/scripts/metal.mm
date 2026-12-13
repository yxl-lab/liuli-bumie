#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <chrono>
#include <vector>
#include <string>
#include <cstdio>
using namespace std;
id<MTLDevice> dev;
int samples=1;
id<MTLLibrary> lib;
id<MTLTexture> tex(MTLPixelFormat format,int w,int h,MTLTextureUsage usage) {
 auto t=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format width:w height:h mipmapped:NO];t.usage=usage;t.storageMode=MTLStorageModePrivate;return [dev newTextureWithDescriptor:t];
}
id<MTLTexture> envmap(const char *path){
 FILE *f=fopen(path,"rb");if(!f){fprintf(stderr,"Run scripts/sky.py first");exit(4);}
 int w,h;fread(&w,4,1,f);fread(&h,4,1,f);vector<short>b(w*h*4);fread(b.data(),8,w*h,f);fclose(f);
 auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA16Float width:w height:h mipmapped:NO];
 d.usage=MTLTextureUsageShaderRead;d.storageMode=MTLStorageModeShared;auto im=[dev newTextureWithDescriptor:d];
 [im replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:b.data() bytesPerRow:8*w];return im;
}
id<MTLRenderPipelineState> pipe(NSString *vert,NSString *frag,MTLPixelFormat fmt,bool depth) {
 auto d=[MTLRenderPipelineDescriptor new];if([vert isEqualToString:@"draw"]&&samples>1){d.rasterSampleCount=samples;d.alphaToCoverageEnabled=YES;}d.vertexFunction=[lib newFunctionWithName:vert];
 if(frag){d.fragmentFunction=[lib newFunctionWithName:frag];d.colorAttachments[0].pixelFormat=fmt;}
 if(depth)d.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
 NSError *e=nil;auto p=[dev newRenderPipelineStateWithDescriptor:d error:&e];if(!p){NSLog(@"%@",e);exit(2);}return p;
}
int main(int argc,char **argv){@autoreleasepool{
 if(argc<6){fprintf(stderr,"stream w h fromGlobalFrame toGlobalFrame [step]\n");return 1;}
 dev=MTLCreateSystemDefaultDevice();auto q=[dev newCommandQueue];
 NSError *error=nil;bool gray=strstr(argv[1],"gray");
 auto code=[NSString stringWithContentsOfFile:gray?@"scripts/clay.metal":@"scripts/light.metal" encoding:NSUTF8StringEncoding error:&error];
 if(!gray){
    for (NSString *unit in @[@"optics5",@"enamel5",@"hearth5",@"city7"]){
       NSString *file=[NSString stringWithFormat:@"scripts/%@.metal",unit];
       NSString *src=[NSString stringWithContentsOfFile:file encoding:NSUTF8StringEncoding error:&error];
       if(src)code=[code stringByReplacingOccurrencesOfString:[@"// FILE " stringByAppendingString:unit] withString:src];
    }
 }
 lib=[dev newLibraryWithSource:code options:nil error:&error];if(!lib){NSLog(@"%@",error);return 2;}
 FILE *in=fopen(argv[1],"rb");if(!in)return 3;
 int H[5];fread(H,4,5,in);
 int n=H[0],k=H[1],m=H[2],s=H[3],e=H[4],w=atoi(argv[2]),h=atoi(argv[3]),start=max(s,atoi(argv[4])),end=min(e,atoi(argv[5])),step=argc>6?atoi(argv[6]):1;
 fprintf(stderr,"%s %d tris, %d tracks, %d materials | %d x %d  %d..%d\n",dev.name.UTF8String,n/3,k,m,w,h,start,end);
 auto getbuf=[&](size_t size){auto b=[dev newBufferWithLength:size options:MTLResourceStorageModeShared];if(!b||fread(b.contents,1,size,in)!=size)abort();return b;};
 auto mats=getbuf(m*32);auto geo=getbuf((size_t)n*32);auto frames=getbuf(size_t(e-s)*(k+1)*64);fclose(in);
 // Positions and normals are evaluated by Blender before flattening the loop triangles.
 FILE *skin=fopen((string(argv[1])+".skin").c_str(),"rb");
 struct IndexMap {unsigned dst,src;};
 struct Sample {float p[3],n[3];};
 vector<IndexMap> refs;
 vector<Sample> verts;
 int skin0=0,skin1=0,last=-1;
 if(skin){
    int shd[5];if(fread(shd,4,5,skin)!=5||shd[0]!=0x534b4934)return 10;
    skin0=shd[1];skin1=shd[2];verts.resize(shd[3]);refs.resize(shd[4]);
    if(fread(refs.data(),sizeof(IndexMap),refs.size(),skin)!=refs.size())return 11;
    for(auto p:refs)if(p.src>=verts.size()||p.dst>=n)return 12;
    fprintf(stderr,"Blender deformations: %zu vertices %d..%d\n",verts.size(),skin0,skin1);
 }

 // Rest position for deformed hands and sleeves. Index by original
 // triangle vertex, without a full second copy of the architecture.
 unsigned limits[2]={0,0};
 if(!refs.empty()){
    limits[0]=refs.front().dst; limits[1]=refs.back().dst+1;
    for(auto ref:refs) if(ref.dst<limits[0]||ref.dst>=limits[1]) return 22;
 }
 auto rest6=[dev newBufferWithLength:max(16u,(limits[1]-limits[0])*16) options:MTLResourceStorageModeShared];
 if(limits[1]){
   auto *from=(float*)geo.contents,*to=(float*)rest6.contents;
   memset(to,0,(limits[1]-limits[0])*16);
   for(auto r:refs){
      float *pt=to+4*(r.dst-limits[0]);
      memcpy(pt,from+8*r.dst,12);pt[3]=1.f;
   }
 }
 // Conservative view culling. Static groups use local-space hulls, skinned
 // groups remain live. No change to draw order, shadow maps or mesh data.
 struct Section {
   int index,first,end;
   float lo[3],hi[3];
   bool animate;
 };
 vector<Section> chunks;
 auto *G=(float*)geo.contents;
 vector<bool> dynamic(k,false);
 for(auto v:refs)dynamic[int(G[8*v.dst+7])]=true;
 int plane=-1;
 if(s==0&&!gray) for(int i=0;i<n;i+=3)
    if(int(((float*)mats.contents)[8*int(G[8*i+3])+3])==32){plane=int(G[8*i+7]);break;}
 bool clip=!gray && !getenv("LIULI_ALL");
 if(clip)for(int i=0;i<n;){
    int id=int(G[8*i+7]);
    Section u{id,i,i,{1e16f,1e16f,1e16f},{-1e16f,-1e16f,-1e16f},dynamic[id]};
    do{
       for(int j=0;j<3;j++){float v=G[8*i+j];u.lo[j]=min(u.lo[j],v);u.hi[j]=max(u.hi[j],v);}
       ++i;
    }while(i<n && i-u.first<12288 && int(G[8*i+7])==id);
    u.end=i;chunks.push_back(u);
 }
 vector<float> stops(e-s,8.f);
 if(!gray){
    FILE *op=fopen((string(argv[1])+".iris").c_str(),"rb");
    if(op){
        if(fread(stops.data(),4,e-s,op)!=e-s)return 19;
        fclose(op);
    }else fprintf(stderr,"V5: test aperture f/8 (no iris sidecar)\n");
 }
 auto readback=[dev newBufferWithLength:w*h*4 options:MTLResourceStorageModeShared];
 auto rgba=MTLPixelFormatBGRA8Unorm,fmt=gray?rgba:MTLPixelFormatRGBA16Float;
 auto use=MTLTextureUsage(MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead);
 auto color=tex(fmt,w,h,use),depth=tex(MTLPixelFormatDepth32Float,w,h,use);
 auto finalTex=gray?color:tex(rgba,w,h,use);
 samples=(!gray&&w>=1000)?4:1;
 auto multi=[&](MTLPixelFormat format){auto a=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format width:w height:h mipmapped:NO];
 a.sampleCount=samples;a.textureType=MTLTextureType2DMultisample;a.storageMode=MTLStorageModeMemoryless;a.usage=MTLTextureUsageRenderTarget;
 return [dev newTextureWithDescriptor:a];};
 auto mscol=samples==1?nil:multi(fmt),msz=samples==1?nil:multi(MTLPixelFormatDepth32Float);
 auto pd=pipe(@"draw",@"surface",fmt,true);
 auto d=[MTLDepthStencilDescriptor new];d.depthCompareFunction=MTLCompareFunctionGreater;d.depthWriteEnabled=YES;auto dep=[dev newDepthStencilStateWithDescriptor:d];
 int dim=w<1000?1536:(w<1920?4096:5120);
 auto shadow=tex(MTLPixelFormatDepth32Float,dim,dim,use);
 auto broad=tex(fmt,w/4,h/4,use);
 auto cast=gray?nil:pipe(@"cast",nil,rgba,true);
 auto bloom=gray?nil:pipe(@"postVertex",@"bright",fmt,false);
 auto negative=gray?nil:pipe(@"postVertex",@"negative5",fmt,false);
 auto range=gray?nil:pipe(@"postVertex",@"bounds5",fmt,false);
 auto lm=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:YES];
 lm.storageMode=MTLStorageModePrivate;lm.usage=use;lm.mipmapLevelCount=3;
 auto plate=gray?nil:[dev newTextureWithDescriptor:lm];
 auto zones=gray?nil:tex(fmt,(w+15)/16,(h+15)/16,use);
 auto post=gray?nil:pipe(@"postVertex",@"grade",rgba,false);
 auto sky=gray?nil:envmap("tmp/sky0.raw"),dusk=gray?nil:envmap("tmp/sky1.raw");
 auto stub=tex(fmt,1,1,use);
 int mw=s>=840?w*2/3:w/2, mh=s>=840?h*2/3:h/2;
 auto mirror=tex(fmt,mw,mh,use),mz=tex(MTLPixelFormatDepth32Float,mw,mh,use);
 const bool urban8=!gray && int(((float*)frames.contents)[15])==5;
 auto behind8=urban8?tex(fmt,w,h,use):stub;
 int ms=samples;samples=1;auto reflect=gray?nil:pipe(@"draw",@"surface",fmt,true);samples=ms;
 // Bump-normal frames actually photographed in Blender Cycles.
 FILE *raw=nullptr;
 vector<unsigned char> patch(512*512*2,128);
 auto sd=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRG8Unorm width:512 height:512 mipmapped:NO];
 sd.usage=MTLTextureUsageShaderRead;sd.storageMode=MTLStorageModeShared;
 auto ripple=[dev newTextureWithDescriptor:sd];
 if(!gray && end>3000){
    raw=fopen("tmp/ripples.raw","rb");
    if(!raw){fprintf(stderr,"Missing Cycles water, run scripts/ripple_pass.py.\n");return 6;}
 }
 auto t0=chrono::steady_clock::now();int count=0;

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
 if(!selection8[f])continue;
 if(skin){
    int frame=max(skin0,min(skin1-1,skin0==840 && f>=1008 ? max(1007,f-288) : f));
    if(frame!=last){
       fseek(skin,20+refs.size()*sizeof(IndexMap)+(frame-skin0)*verts.size()*sizeof(Sample),SEEK_SET);
       if(fread(verts.data(),sizeof(Sample),verts.size(),skin)!=verts.size())return 13;
       float *g=(float*)geo.contents;
       // Each command buffer completes before this shared buffer is touched again.
       for(auto t:refs){
          const auto &v=verts[t.src];float *dst=g+8*t.dst;
          memcpy(dst,v.p,12);memcpy(dst+4,v.n,12);
       }
       last=frame;
    }
 }
 if(raw && f>=3000){
    fseek(raw,long(f-3000)*patch.size(),SEEK_SET);
    if(fread(patch.data(),1,patch.size(),raw)!=patch.size()){fprintf(stderr,"Missing ripple frame %d\n",f);return 6;}
    [ripple replaceRegion:MTLRegionMake2D(0,0,512,512) mipmapLevel:0 withBytes:patch.data() bytesPerRow:1024];
 }
 auto cb=[q commandBuffer];int off=(k+1)*64*(f-s);

 auto paint=[&](id<MTLRenderCommandEncoder> dst,int rev){
    if(!clip||rev>=3){[dst drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:n];return;}
    auto *c=(float*)((char*)frames.contents+off);
    int a=-1,b=0;
    auto flush=[&](){ if(a>=0){[dst drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:a vertexCount:b-a];a=-1;} };
    float hAngle=18.f/c[3];
    for(const auto &u:chunks){
        float *v=c+16*(u.index+1);
        int reject=31;
        if(u.animate)reject=0;
        for(int i=0;i<8 && reject;i++){
          float x=(i&1?u.hi:u.lo)[0],y=(i&2?u.hi:u.lo)[1],z=(i&4?u.hi:u.lo)[2];
          float X=x*v[0]+y*v[4]+z*v[8]+v[12]-c[0],Y=x*v[1]+y*v[5]+z*v[9]+v[13]-c[1];
          float Z=x*v[2]+y*v[6]+z*v[10]+v[14];if(rev==1)Z=-3.96f-Z;Z-=c[2];
          auto proj=[&](int i){return X*c[i]+Y*c[i+1]+Z*c[i+2];};
          float U=proj(4),V=proj(8),D=proj(12),H=D*hAngle+.21f,T=D*hAngle*.5625f+.21f;
          reject&=int(U>H) | int(U< -H)*2 | int(V>T)*4 | int(V< -T)*8 | int(D<-.15f)*16;
        }
        if(reject)flush();else{if(a<0)a=u.first;b=u.end;}
    }
    flush();
 };
 auto pass=[&](id<MTLTexture> c,id<MTLTexture> z,id<MTLRenderPipelineState> p){
 auto r=[MTLRenderPassDescriptor renderPassDescriptor];
 if(c){auto a=r.colorAttachments[0];a.texture=c;a.loadAction=MTLLoadActionClear;float nt=gray?0:min(1.,max(0.,(f/24.-95.)/10.));a.clearColor=MTLClearColorMake(.76-.746*nt,.78-.746*nt,.81-.74*nt,1);if(p==reflect&&plane>=0)a.clearColor=MTLClearColorMake(.002,.004,.006,1);a.storeAction=MTLStoreActionStore;}
 if(z){r.depthAttachment.texture=z;r.depthAttachment.loadAction=MTLLoadActionClear;r.depthAttachment.clearDepth=0;r.depthAttachment.storeAction=MTLStoreActionStore;}
 if(p==pd && samples>1){
 auto a=r.colorAttachments[0];a.texture=mscol;a.resolveTexture=c;a.storeAction=MTLStoreActionMultisampleResolve;
 r.depthAttachment.texture=msz;r.depthAttachment.resolveTexture=z;r.depthAttachment.storeAction=MTLStoreActionMultisampleResolve;r.depthAttachment.depthResolveFilter=MTLMultisampleDepthResolveFilterMax;
 }
 auto enc=[cb renderCommandEncoderWithDescriptor:r];[enc setRenderPipelineState:p];
 if(z)[enc setDepthStencilState:dep];
 [enc setVertexBuffer:geo offset:0 atIndex:0];[enc setVertexBuffer:frames offset:off atIndex:1];
 [enc setFragmentBuffer:mats offset:0 atIndex:0];[enc setFragmentBuffer:frames offset:off atIndex:1];return enc;
 };
 if(!gray && (proof8 || !count || (f>=528&&f<=1440) || (f>=1896&&f<=2353))){
 auto sh=pass(nil,shadow,cast);[sh setVertexBuffer:mats offset:0 atIndex:2];[sh drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:n];[sh endEncoding];}
 int mir=0;
 auto lit=[&](id<MTLRenderCommandEncoder> a){
 [a setVertexBuffer:rest6 offset:0 atIndex:4];[a setVertexBytes:limits length:8 atIndex:5];
 [a setVertexBytes:&mir length:4 atIndex:3]; [a setFragmentTexture:sky atIndex:3];[a setFragmentTexture:dusk atIndex:4];
 [a setFragmentTexture:(mir==0||mir==2?mirror:stub) atIndex:5];
 [a setFragmentTexture:(mir==0?behind8:stub) atIndex:7];[a setFragmentTexture:ripple atIndex:6];[a setFragmentTexture:shadow atIndex:0];[a setVertexBuffer:mats offset:0 atIndex:2];};
 if(!gray&&plane>=0&&f<180){
    mir=3+plane; auto r=pass(mirror,mz,reflect);lit(r);paint(r,mir);[r endEncoding];mir=0;
 }
 if(!gray && f>=3000){
 mir=1;auto r=pass(mirror,mz,reflect);lit(r);paint(r,mir);[r endEncoding];mir=0;}
 if(urban8){
    mir=2;auto g=pass(behind8,depth,pd);lit(g);paint(g,2);[g endEncoding];mir=0;
 }
 auto enc=pass(color,depth,pd);
 if(!gray)lit(enc);
 if(!gray){[enc setFragmentTexture:shadow atIndex:0];[enc setVertexBuffer:mats offset:0 atIndex:2];}
 paint(enc,0);[enc endEncoding];
 if(!gray){
 auto o=pass(plate,nil,negative);
 [o setFragmentTexture:color atIndex:0];[o setFragmentTexture:depth atIndex:1];[o setFragmentTexture:sky atIndex:3];[o setFragmentTexture:dusk atIndex:4];
 [o setFragmentBytes:&stops[f-s] length:4 atIndex:4];
 // Never sample a projection on the other side of an edit.
 int lo=s,hi=e;
 for (int cut:{0,360,840,1008,1152,1296,1920,2064,2208,2352,2496,2616,3600}){
    if(cut<=f)lo=max(lo,cut); else hi=min(hi,cut);
 }
 [o setFragmentBuffer:frames offset:(max(f-1,lo)-s)*(k+1)*64 atIndex:5];
 [o setFragmentBuffer:frames offset:(min(f+1,hi-1)-s)*(k+1)*64 atIndex:6];
 [o drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[o endEncoding];
 auto mip=[cb blitCommandEncoder];[mip generateMipmapsForTexture:plate];[mip endEncoding];
 auto zpass=pass(zones,nil,range);
 [zpass setFragmentTexture:plate atIndex:0];[zpass drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[zpass endEncoding];
 auto l=pass(broad,nil,bloom);
 [l setFragmentTexture:color atIndex:0];[l drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[l endEncoding];
 auto p=pass(finalTex,nil,post);
 [p setFragmentTexture:sky atIndex:3];[p setFragmentTexture:dusk atIndex:4];[p setFragmentTexture:plate atIndex:0];[p setFragmentTexture:zones atIndex:5];[p setFragmentTexture:depth atIndex:1];[p setFragmentTexture:broad atIndex:2];
 [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[p endEncoding];}
 auto bl=[cb blitCommandEncoder];[bl copyFromTexture:finalTex sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0) sourceSize:MTLSizeMake(w,h,1) toBuffer:readback destinationOffset:0 destinationBytesPerRow:w*4 destinationBytesPerImage:w*h*4];[bl endEncoding];
 [cb commit];[cb waitUntilCompleted];if(cb.error){NSLog(@"%@",cb.error);return 5;}
 fwrite(readback.contents,1,w*h*4,stdout);count++;
 if(count==1||count%96==0||f+step>=end)fprintf(stderr,"%d rendered in %.3fs (%.2f ms last GPU)\n",count,chrono::duration<double>(chrono::steady_clock::now()-t0).count(),(cb.GPUEndTime-cb.GPUStartTime)*1000);
 }}
}}
