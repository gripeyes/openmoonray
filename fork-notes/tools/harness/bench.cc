// MoonRay material bench for the Houdini 22 checkout, Apple Silicon.
// From this folder run bash build, then out/bench. No install or scene required.
// The build regenerates only individual ISPC declarations and compiles source
// lobes in place. Installed libraries provide supporting code. Rebuild whenever
// a lobe, layout or ISPC file changes. Use FLAGS="" bash build for legacy only.
// The output models 0, 1, 2, 3 are DWA flat diffuse, EON, velvet and LTC.
// Each row integrates f*cos and the solid-angle PDF on 256x512 midpoints.
// Compare sample with energy, sampled first moments with integrated PDF
// moments and the C++ and ISPC eval/sample pairs (error divided by 1+abs).
// Only EON tests reciprocal BRDF values. LTC is directional. Timings are ns,
// one scalar sample versus an ISPC eval and sample per lane including I/O.
// out/bench edges checks rotated normals, endpoints, scale and grazing.
// out/bench cost compares importance and cosine proposals on the same BRDF.
// ns times variance estimates independent-sample cost at fixed furnace MSE.
// out/bench stack [legacy] integrates actual lobes in DWA order, including
// delta events, using measured [legacy approximate] under-layer attenuation.
// This isolates a lossless common-normal stack, no refraction or absorption.
// out/bench table | python3 make_table.py regenerates GgxLayer.h to stdout.
// out/bench porous integrates the published roughness-one vMF approximation.
// For paired images run out/bench preview with both builds and then
// python3 preview_sheet.py (requires oiiotool). MOONRAY_PREVIEW_SPP sets spp.
// The harness traces one indirect bounce. No Hydra, scene edits or renderer
// integration are exercised. Check shared machine load before running.
#include <moonray/rendering/shading/bsdf/npr/BsdfFlatDiffuse.h>
#include <moonray/rendering/shading/bsdf/fabric/BsdfFabric.h>
#include <iostream>
#ifdef NEW_MODELS
#include <moonray/rendering/shading/Intersection.h>
#endif
using namespace moonray::shading;
using namespace scene_rdl2::math;
#include <chrono>
#include <vector>
#include <iomanip>
#include <fstream>
#include <algorithm>
#include <cmath>
extern "C" void checkLanes(int,float,float,float,float*,float*,int);
constexpr float benchPi=3.14159265359f;
Vec3f dir(float z,float phi){float s=sqrtf(fmaxf(0,1-z*z));return Vec3f(s*cosf(phi),s*sinf(phi),z);}
struct Lobes {
 FlatDiffuseBsdfLobe d; FabricVelvetBsdfLobe v;
 Lobes(Vec3f n,Color c,float rough,int m):d(n,c,rough,0,0,0,true),v(n,rough,c){
#ifdef NEW_MODELS
 d.setUseEon(m==1); if(m==3)v.setLtcRoughness(rough);
#endif
 }
 const BsdfLobe& at(int m) const {return m<2?static_cast<const BsdfLobe&>(d):static_cast<const BsdfLobe&>(v);}
};
using Clock=std::chrono::steady_clock;
double elapsed(Clock::time_point t,int n){return std::chrono::duration<double,std::nano>(Clock::now()-t).count()/n;}
#ifdef NEW_MODELS
#include "stack.h"
#include "edges.h"
#include "cost.h"
#include "ggx_table.h"
#endif
#include "preview.h"
#include "porous.h"
#ifdef NEW_MODELS
#include "pigment.h"
#endif
int main(int argc,char**argv){
#ifdef NEW_MODELS
 if(argc>1 && std::string(argv[1])=="pigment")return pigmentTest();
#endif
 if(argc>1 && std::string(argv[1])=="preview")return preview();
#ifdef COMPARE_VMF
 if(argc>1 && std::string(argv[1])=="porous")return porousTest();
#endif
#ifdef NEW_MODELS
 if(argc>1 && std::string(argv[1])=="cost")return costs();
 if(argc>1 && std::string(argv[1])=="edges")return edges();
 if(argc>1 && std::string(argv[1])=="stack")return stackTest(argc==2||std::string(argv[2])!="legacy",argc>2&&std::string(argv[2])!="legacy"?std::atof(argv[2]):1.f);
 if(argc>1 && std::string(argv[1])=="table")return generateTable();
#endif
 constexpr int S=256,P=512,K=S*P;
 std::vector<float> in(5*K),out(7*K);
 for(int j=0;j<K;j++){
 float u=(j/P+.5f)/S,t=(j%P+.5f)/P;Vec3f w=dir(u,2*benchPi*t);
 float *p=&in[j*5];p[0]=w.x;p[1]=w.y;p[2]=u;p[3]=u;p[4]=t;
 }
 Vec3f n(0,0,1);
 std::cout<<"model rough mu alb energy pdf sample momentErr evalErr directionErr densityErr sampleEvalErr reciprocity nsSample nsVectorPair\n";
 for(int m:{0,2,1,3}){
#ifndef NEW_MODELS
 if(m%2)continue;
#endif
 for(float r:{0.f,.5f,1.f})for(float mu:{1.f,.70710678f,.258819f,.01f,.0001f})for(float a:{1.f,0.f,.3f}){
  Lobes objs(n,Color(a),r,m);auto& l=objs.at(m);
  BsdfSlice s(n,dir(mu,0),true,true,ShadowTerminatorFix(0));
  auto start=Clock::now();checkLanes(m,r,mu,a,in.data(),out.data(),K);double vecTime=elapsed(start,K);
  double energy=0,pdf=0,sample=0,mx=0,mz=0,x=0,z=0;
  float ee=0,de=0,pe=0,se=0,rec=0;
  auto err=[](float f,float g){return fabsf(f-g)/(1+fabsf(f));};
  start=Clock::now();
  for(int j=0;j<K;j++){float p;Vec3f w;float f=l.sample(s,in[j*5+3],in[j*5+4],w,p).r;
    if(p>0)sample+=f/p;else if(f!=0) return 2;
  }
  double ns=elapsed(start,K);
  for(int j=0;j<K;j++){
   float* v=&out[7*j];float* t=&in[5*j];Vec3f wi(t[0],t[1],t[2]),w;
   float p,q;float f=l.eval(s,wi,&p).r,g=l.sample(s,t[3],t[4],w,q).r;
   if(!std::isfinite(f+p+g+q+v[0]+v[1]+v[2]+v[3]+w.z)||w.z<0||p<0||q<0)return 3;
   energy+=f;pdf+=p;mx+=p*wi.x;mz+=p*wi.z;x+=w.x;z+=w.z;
   ee=std::max({ee,err(f,v[0]),err(p,v[1])});
   de=std::max(de,length(w-Vec3f(v[4],v[5],v[6])));
   pe=std::max({pe,err(g,v[2]),err(q,v[3])});
   float pq;float fg=l.eval(s,w,&pq).r;se=std::max({se,err(g,fg),err(q,pq)});
   if(m==1 && j%17==0){BsdfSlice rev(n,wi,false,true,ShadowTerminatorFix(0));rec=std::max(rec,err(f/wi.z,l.eval(rev,s.getWo()).r));}
  }
  std::cout<<std::setprecision(8)<<m<<" "<<r<<" "<<mu<<" "<<a<<" "<<energy*2*benchPi/K<<" "<<pdf*2*benchPi/K<<" "<<sample/K<<" "<<std::max(fabs(mx*2*benchPi-x),fabs(mz*2*benchPi-z))/K<<" "<<ee<<" "<<de<<" "<<pe<<" "<<se<<" "<<rec<<" "<<ns<<" "<<vecTime<<std::endl;
 }
 }
}
