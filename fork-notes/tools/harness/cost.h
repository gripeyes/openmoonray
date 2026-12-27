#pragma once
extern "C" void checkEnergy(float*,float*,int);
inline int costs(){
 constexpr int K=1<<18;
 std::vector<float> x(3*K),y(K);
 for(int i=0;i<3*K;i++)x[i]=float((unsigned(i)*2654435761u)>>8)/16777216;
 for(int i=0;i<K;i++) x[i*3+2]=1+1.2f*x[i*3+2];
 auto start=Clock::now();
 checkEnergy(x.data(),y.data(),K);
 double vt=elapsed(start,K);float err=0;
 start=Clock::now();
 for(int i=0;i<K;i++){
  float t=ggxLayerTransmission(x[3*i],x[3*i+1],x[3*i+2],.4f,x[3*i]);
  err=std::max(err,fabsf(t-y[i]));
 }
 std::cout<<"lookup scalar+comparison ns "<<elapsed(start,K)<<" vector ns "<<vt<<" max error "<<err<<"\n";
 const Vec3f n(0,0,1);
 for(int m:{1,3})for(float mu:{1.f,.258819f,.01f})for(int cosine:{0,1}){
  Lobes o(n,Color(1.f),m==1?1.f:.55f,m);const auto& l=o.at(m);
  BsdfSlice s(n,dir(mu,0),true,true,ShadowTerminatorFix(0));
  double sum=0,sq=0;
  start=Clock::now();
  for(int i=0;i<K;i++){
   float u=(i/512+.5f)/512,v=(i%512+.5f)/512,p,f;
   Vec3f wi;
   if(cosine){wi=dir(sqrtf(u),2*benchPi*v);f=l.eval(s,wi).r;p=wi.z/benchPi;}
   else f=l.sample(s,u,v,wi,p).r;
   double value=p>0?f/p:0;sum+=value;sq+=value*value;
  }
  double ns=elapsed(start,K),mean=sum/K,var=std::max(0.,sq/K-mean*mean);
  std::cout<<m<<" "<<mu<<" "<<cosine<<" mean "<<mean<<" variance "<<var<<" ns "<<ns<<" ns*variance "<<ns*var<<"\n";
 }
 return err>1e-5f;
}
