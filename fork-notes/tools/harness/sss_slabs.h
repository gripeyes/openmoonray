#pragma once
#include <moonray/rendering/pbr/integrator/WalkExit.h>
#include <random>
#include <vector>
// Exercise the actual shell crossing loop with sorted analytic ray hits.
namespace slabtest {
struct Segment { float tnear,tfar; int geomID; };
struct Hit { bool front; bool isEntering() const{return front;} const void* getMaterial()const{return this;} };
struct Shell {
 std::vector<std::pair<float,bool>> points;
 bool intersectRay(int*,Segment& ray,Hit& hit,int)const {
    for(auto p:points)if(p.first>=ray.tnear&&p.first<=ray.tfar){
      hit.front=p.second;ray.tfar=p.first;return true;
    }
    return false;
 }
};
int geometry(){
 int bad=0,total=0;
 for(float scale:{1e-6f,.01f,1.f,1e5f})for(bool flipped:{true,false})
 for(int kind:{0,1,2,3}){
  Shell mesh;
  float t=.001f/scale;
  if(kind==1)mesh.points={{t,flipped},{2*t,!flipped},{3*t,!flipped}};
  if(kind==2)mesh.points={{t,!flipped}};
  if(kind==3)mesh.points={{t,flipped},{2*t,!flipped}};
  Segment ray{0,4*t,-1};Hit h{};int depth=1,tls=0;
  bool exit=intersectSubsurfaceExit(mesh,&tls,ray,h,0,true,flipped,t*1e-5f,depth);
  bad+=exit!=(kind==1||kind==2)||(exit&&ray.tfar!=(kind==1?3*t:t));
  total++;
 }
 std::cout<<"shell paths "<<total<<" failures "<<bad<<" (closed, overlapping, uncapped, empty; both windings)\n";
 return bad;
}
struct Result{double r=0,t=0,cost=0;int tail=0;};
inline Result slab(float a,float mm,float g,float thickness,float units,bool layered,int method,int count){
 std::mt19937 rng(1731+method);
 auto u=[&](){return float((rng()>>9)+.5f)/8388608;};
 auto med=makeWalkMedium(a,mm,units,g,false);
 auto core=layered?makeWalkMedium(.42f,2.4f,units,g,false):med;
 auto start=std::chrono::steady_clock::now();
 Result ans;VolumePhase phase(g);
 const float w=thickness/(1000*units),interface=w*.21f;
 for(int k=0;k<count;k++){
  float mu=sqrtf(u()),z=0,weight=1;
  Vec3f d(sqrtf(1-mu*mu),0,mu);
  for(int j=0;j<4096;j++){
   bool bottom=z>interface||(z==interface&&d.z>0);
   auto m=bottom?core:med;
   float t=walkFlight(u(),m.extinction);
   if(layered && ((bottom&&d.z<0)||(!bottom&&d.z>0))){
    float b=(interface-z)/d.z;
    if(t>b){
     auto other=bottom?med:core;
     // Independent reference restarts the exponential after each crossing.
     t=b+(method?walkFlight(u(),other.extinction):(t-b)*m.extinction/other.extinction);
     m=other;
    }
   }
   z+=t*d.z;
   if(z<=0){ans.r+=weight;break;}
   if(z>=w){ans.t+=weight;break;}
   weight*=m.albedo;
   if(weight<1e-6f)break;
   d=phase.sample(-d,u(),u());
   if(j==4095){ans.tail++;ans.r+=weight;}
  }
 }
 ans.r/=count;ans.t/=count;
 ans.cost=std::chrono::duration<double,std::nano>(std::chrono::steady_clock::now()-start).count()/count;
 return ans;
}
int run(){
 int bad=geometry();
 for(float g:{-.5f,0.f,.8f})for(float a:{0.f,.2f,.6f,.9f,1.f}){
  auto x=slab(a,1,g,8,1,false,0,30000);
  auto y=slab(a,1,g,8,.01f,false,0,30000);
  std::cout<<"slab "<<a<<" "<<g<<" R "<<x.r<<" T "<<x.t<<" scaleDelta "<<std::abs(x.r-y.r)+std::abs(x.t-y.t)<<" ns "<<x.cost<<" tail "<<x.tail<<"\n";
  bad+=!(x.r+x.t<=1.00001&&x.r+x.t>=0)||std::abs(x.r-y.r)>.01||(a==1&&x.r+x.t<.99999);
 }
 for(float t:{.1f,2.f,8.f}){
  auto x=slab(.75f,1,.35f,t,1,true,0,150000);
  auto y=slab(.75f,1,.35f,t,1,true,1,150000);
  std::cout<<"two layers mm "<<t<<" residual "<<x.r<<" "<<x.t<<" brute "<<y.r<<" "<<y.t<<" ns "<<x.cost<<" "<<y.cost<<"\n";
  bad+=std::abs(x.r-y.r)>.005||std::abs(x.t-y.t)>.005;
 }
 return bad;
}
}
