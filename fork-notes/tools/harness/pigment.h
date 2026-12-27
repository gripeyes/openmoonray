extern "C" void mixedPaint(float*);
#include "../batch-05/walk.h"
extern "C" void checkPaint(float*,float*,int);
int pigmentTest(){
 const Vec3f n(0,0,1);
 for(float eta:{std::nextafter(1.f,2.f),1.00001f,1.001f,1.01f,1.52f,3.f}){
  DielectricFresnel f(1,eta);double worst=0;
  for(int j=1;j<=50000;j++){
   float u=j/50000.f;
   worst=std::max(worst,std::abs(f.eval(u).r+coatRay(eta,u).transmission-1.));
  }
  if(supportsPigmentCoat(eta,.1f,0,0,0) && worst>1.e-5)return 3;
  std::cout<<"Fresnel "<<std::setprecision(9)<<eta<<" "<<worst<<"\n";
 }
 double white=0,integral=0,sym=0,same=0,vector=0,ref=0;
 std::vector<float> x,y;
 auto err=[](double &mx,double a,double b){mx=std::max(mx,std::isfinite(a-b)?fabs(a-b):1.e9);};
 float mixed[128];mixedPaint(mixed);
 for(int j=0;j<32;j++){
  float z=(j+.5f)/32;
  BsdfSlice s(n,dir(z,0),true,true,ShadowTerminatorFix(0));
  FlatDiffuseBsdfLobe d(n,Color(.7f),0,0,0,0,true);
  d.setUseEon(j%4==1);
  if(j%4>=2)d.setPigmentCoat(1.5f,z,.3f,Color(0.f,.4f,1.f));
  Vec3f wi;float p;Color c=d.sample(s,.39f,.21f,wi,p);
  for(int k=0;k<3;k++)err(vector,c[k],mixed[4*j+k]);
  err(vector,p,mixed[4*j+3]);
 }
 for(float mu:{0.f,.00018f,.0009f,.001f,.0011f,.5f,1.f}){
  Intersection is;is.setWo(dir(mu,0));is.setNg(n);
  Vec3f delta=is.adaptNormal(n)-n;
  bool use=supportsPigmentCoat(1.5f,mu,0.f,0.f,dot(delta,delta));
  std::cout<<"route "<<mu<<" "<<use<<"\n";
  if(use!=(mu>=.001f))return 2;
 }
 for(float eta:{1.f,1.001f,1.52f,3.f})for(float mu:{1.f,.25f,.01f,.00001f})
 for(float b:{0.f,.67f,1.f})for(float m:{0.f,.38f,1.f})for(float a:{0.f,.4f,1.f})
 for(float scale:{.01f,1.f})for(float h:{0.f,.18f}){
  float t=h/scale*scale;
  BsdfSlice s(n,dir(mu,0),true,true,ShadowTerminatorFix(0)),raw(n,dir(mu,0),false,true,ShadowTerminatorFix(0));
  FlatDiffuseBsdfLobe d(n,Color(b),0,0,0,0,true);
  d.setPigmentCoat(eta,m,t,Color(a));
  DielectricFresnel f(1,eta);f.setWeight(m);
  MirrorReflectionBsdfLobe mirror(n);mirror.setFresnel(&f);
  Vec3f wi;float p,q;
  double delta=eta==1?0:mirror.sample(s,.1,.2,wi,p).r;
  double sum=0;
  for(int j=0;j<2048;j++){
   float z=(j+.5f)/2048;wi=dir(z,0);
   float e=d.eval(s,wi,&p).r;
   sum+=e*(2*benchPi/2048);
   if(j%127)continue;
   BsdfSlice r(n,wi,false,true,ShadowTerminatorFix(0));
   err(sym,d.eval(raw,wi).r,d.eval(r,s.getWo()).r);
   float u=z,v=.73f;
   float sample=d.sample(s,u,v,wi,q).r;
   float pdf;err(same,sample,d.eval(s,wi,&pdf).r);err(same,pdf,q);err(same,p,z/benchPi);
   x.insert(x.end(),{b,mu,z,eta,m,a,t,u,v,0.f});
   y.insert(y.end(),{e,sample,d.albedo(s).r,p,q});
  }
  err(integral,sum,d.albedo(s).r);
  if(b==1 && (a==1 || t==0))err(white,delta+sum,1);
  if(sum+delta>1.0001)err(white,sum+delta,1);
  if(m==1 && eta==1.52f && b==.67f && h>0 && a==.4f && scale==1){
   double k=-std::log(double(a));layer::Mat mat{"smooth",{{eta,0,0,t,{k,k,k}}},layer::Diffuse,{b,b,b}};
   layer::Walk walk(mat,{std::sqrt(1.-double(mu)*mu),0,mu},0);layer::RNG rng{878};
   double avg=0;for(int j=0;j<300000;j++)avg+=walk.sample(rng).w/300000;
   err(ref,avg,sum+delta);std::cout<<"walk "<<mu<<" "<<avg<<" "<<sum+delta<<"\n";
  }
 }
 std::vector<float> out(y.size());checkPaint(x.data(),out.data(),y.size()/5);
 for(int j=0;j<y.size();j++)err(vector,out[j],y[j]);
 std::cout<<"lanes "<<y.size()/5<<" white "<<white<<" integral "<<integral<<" reciprocity "<<sym<<" sample "<<same<<" vector "<<vector<<" walk "<<ref<<"\n";
 for(bool on:{false,true}){
  BsdfSlice s(n,dir(.4f,0),true,true,ShadowTerminatorFix(0));
  volatile float sink=0;int steps=200000;
  auto t=Clock::now();
  FlatDiffuseBsdfLobe d(n,Color(.7f),0,0,0,0,true);
  for(int j=0;j<steps;j++){
   if(on)d.setPigmentCoat(1.52f,1,.1f+j*1.e-7f,Color(.8f,.6f,.3f));
   sink+=d.albedo(s).r+d.albedo(s).g+d.albedo(s).b;
  }
  double prep=elapsed(t,steps);t=Clock::now();
  for(int j=0;j<steps;j++){Vec3f wi;float p;sink+=d.sample(s,(j+.5f)/steps,.43f,wi,p).r;}
  std::cout<<"on "<<on<<" prep+3albedo_ns "<<prep<<" sample_ns "<<elapsed(t,steps)<<"\n";
 }
 return white>.0002||integral>.0002||sym>1.e-6||same>1.e-6||vector>.0001||ref>.004;
}
