#pragma once
// Bake directional reflectance from MoonRay's own compensated GGX sampler.
// The view grid is quadratic to resolve the grazing peak. No lobe fitting at runtime.
inline int generateTable(){
 const Vec3f n(0,0,1);
 std::cout<<std::fixed<<std::setprecision(7);
 for(int k=0;k<9;k++)for(int j=0;j<=16;j++){
  float eta=1.1f+.125f*k,r=.12f+.055f*j;
  DielectricFresnel f(1,eta);
  GGXCookTorranceBsdfLobe l(n,r,Color(averageFresnelReflectance(eta)));l.setFresnel(&f);
  for(int i=0;i<=24;i++){
   float mu=std::max(.0001f,float(i*i)/576);
   BsdfSlice s(n,dir(mu,0),true,true,ShadowTerminatorFix(0));
   double sum=0;
   for(int a=0;a<512;a++)for(int b=0;b<48;b++){
    Vec3f w;float pdf=0;
    float val=l.sample(s,(a+.5f)/512,(b+.5f)/48,w,pdf).r;
    if(pdf>0)sum+=val/pdf;
   }
   // At weight zero only the azimuth-independent compensation survives.
   f.setWeight(0.f);
   double residual=0;
   for(int a=0;a<512;a++)residual+=l.eval(s,dir((a+.5f)/512,0)).r;
   f.setWeight(1.f);
   std::cout<<sum/(512*48)<<" "<<residual*2*benchPi/512<<" ";
  }
  std::cout<<"\n";
 }
 return 0;
}
