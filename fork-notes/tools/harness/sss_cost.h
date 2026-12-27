#pragma once
#include <random>
inline int walkCost(){
 const int n=262144;
 std::mt19937 rng(456);
 std::vector<float> x(n);
 for(float& a:x)a=(float((rng()>>9)+.5f)/8388608);
 using Clock=std::chrono::steady_clock;
 auto ns=[](auto t){return std::chrono::duration<double,std::nano>(Clock::now()-t).count()/n;};
 float total=0;
 for(int k:{0,1,2}){
  auto t=Clock::now();
  for(float a:x){
   if(!k){
    VolumeSubsurface m(Color(a),Color(.01f),0,nullptr,nullptr,Vec3f(0,0,1),true);
    total+=m.getSigmaT().r;
   }else total+=makeWalkMedium(a,1,1,.4f,k==2).extinction;
  }
  std::cout<<"setup "<<k<<" ns "<<ns(t)<<" sum "<<total<<"\n";
 }
 for(int k:{0,1}){
  auto t=Clock::now();double sum=0,sq=0;
  for(float a:x){
   float d=k?walkFlight(a,500.f):-std::log(1.f-a)/500.f;
   sum+=d;sq+=d*d;
  }
  std::cout<<"flight "<<k<<" ns "<<ns(t)<<" mean "<<sum/n<<" variance "<<sq/n-sum*sum/n/n<<"\n";
 }
 int bad=0;
 for(float scale:{.01f,1.f})for(float t:{0.f,.3f,1.f}){
  Color sigma(0.f),weight(1.f/3);
  for(int c=0;c<3;c++)sigma[c]=makeWalkMedium(1,c==0?0.f:c==1?.5f:2.f,scale,.5f,false).extinction;
  Color in(0.f),out(0.f);
  const float width=.001f/scale;
  auto tr=exp(-width*sigma);
  for(int i=0;i<n;++i){
   const float d=walkFlight(x[i],sigma[i%3]);
   if(d<width){
    auto density=exp(-d*sigma)*sigma;
    in+=density*(3.f/(density.r+density.g+density.b));
   }else out+=tr*(3.f/(tr.r+tr.g+tr.b));
  }
  auto energy=(in+out)*((1.f-t)/n)+Color(t);
  std::cout<<"rgbMIS "<<scale<<" transmission "<<t<<" energy "<<energy.r<<" "<<energy.g<<" "<<energy.b<<"\n";
  for(int i=0;i<3;i++)bad+=!(std::abs(energy[i]-1)<.005);
 }
 auto nan=makeWalkMedium(NAN,NAN,NAN,NAN,false);
 return bad+!std::isfinite(nan.albedo+nan.g+nan.extinction);
}
