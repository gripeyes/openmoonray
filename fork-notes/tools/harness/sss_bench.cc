// Run bash sss_build from the harness. Tests real scalar and ISPC volume constructors,
// lane unpacking, HG density and the renderer's calibrated medium functions.
#include <moonray/rendering/shading/bssrdf/VolumeSubsurface.h>
#include <moonray/rendering/pbr/core/VolumePhase.h>
#include <moonray/rendering/pbr/integrator/WalkMedium.h>
#include <chrono>
#include <iostream>
using namespace moonray::pbr;
using namespace moonray::shading;
using namespace scene_rdl2::math;
extern "C" void checkVolume(float,float,VolumeSubsurfacev*);
#include "sss_slabs.h"
#include "sss_cost.h"
int main(){
 int bad=0,count=0;
 const Vec3f n(0,0,1);
 float e=0,physical=0,scaleErr=0;
 for(int k=0;k<=100;k++)for(float d:{0.f,.001f,.1f,1.f,100.f}){
  float a=k*.01f;
  VolumeSubsurfacev v{};
  checkVolume(a,d,&v);
  VolumeSubsurface legacy(Color(a),Color(d),0,nullptr,nullptr,n,true);
  for(int lane=0;lane<4;lane++){
   VolumeSubsurface x(nullptr,v,lane);count++;
   if(!lane){
    e=std::max({e,std::abs(legacy.getAlbedo().r-x.getAlbedo().r),
       std::abs(legacy.getSigmaT().r-x.getSigmaT().r)/legacy.getSigmaT().r});
    bad+=x.getWalkMode()!=0||legacy.getWalkMode()!=0;
   }else{
    bad+=x.getWalkMode()!=(lane==1?1:2)||x.getExitIor()!=1.5f||x.getExitRoughness()!=.4f||
         x.getScatteringColor().r!=a||x.getScatteringRadius().r!=d||std::abs(x.getAnisotropy()-.1f*lane)>1e-6f;
   }
  }
  for(float g:{-.5f,0.f,.4f,.8f}){
   auto x=makeWalkMedium(a,d,1,g,false);
   for(float s:{.000001f,.01f,1.f,100000.f}){
    auto y=makeWalkMedium(a,d,s,g,false);
    scaleErr=std::max(scaleErr,std::abs(y.extinction/s/x.extinction-1));
    if(d>.001f){
     auto z=makeWalkMedium(y.albedo,1000*s/y.extinction,s,g,true);
     physical=std::max(physical,std::abs(z.extinction/y.extinction-1));
    }
    for(float u:{0.f,.2f,.99f,1.f})bad+=!std::isfinite(walkFlight(u,y.extinction));
    bad+=y.albedo<0||y.albedo>1||!std::isfinite(y.albedo);
   }
  }
 }
 std::cout<<"lanes "<<count<<" bad "<<bad<<" legacyErr "<<e<<" scaleErr "<<scaleErr<<" physical "<<physical<<std::endl;
 for(float g:{-.5f,0.f,.2f,.8f}){
  VolumePhase hg(g);
  double norm=0,mean=0,rev=0;
  const int N=65536;
  for(int j=0;j<N;j++){
   float u=(j+.5f)/N;
   Vec3f w=hg.sample(-n,u,.123f);
   float z=2*u-1;
   norm+=hg.eval(-n,Vec3f(sqrtf(1-z*z),0,z))*4*M_PI;
   mean+=w.z;
   rev=std::max(rev,double(std::abs(hg.eval(-n,w)-hg.eval(w,-n))));
  }
  std::cout<<"HG "<<g<<" pdf "<<norm/N<<" mean "<<mean/N<<" reciprocal "<<rev<<std::endl;
  bad+=std::abs(norm/N-1)>.0001||std::abs(mean/N-g)>.0001||rev>1e-6;
 }
 for(float ior:{1.01f,1.4f,2.5f})for(float r:{0.f,.5f,1.f}){
  DielectricFresnel f(1,ior);OneMinusRoughFresnel escape(&f,r);
  float q=walkExitFlux(escape);double sum=0;
  for(int i=0;i<8192;i++){float u=(i+.5f)/8192;sum+=2*u*escape.eval(u).r;}
  std::cout<<"exit "<<ior<<" "<<r<<" white "<<sum/8192/q<<" grazing "<<escape.eval(.01f).r/q<<std::endl;
  bad+=std::abs(sum/8192/q-1)>.001;
 }
 return walkCost()||slabtest::run()||bad||e>.0001||physical>1.e-5||scaleErr>1.e-5;
}
