#pragma once
#include <moonray/rendering/shading/bsdf/GgxLayer.h>
#include <moonray/rendering/shading/bsdf/under/BsdfUnder.h>
#include <moonray/rendering/shading/bsdf/BsdfMirror.h>
#include <moonray/rendering/shading/bsdf/cook_torrance/BsdfCookTorrance.h>
// DWA order, absorbing white fuzz, no refraction or thickness. The delta terms
// must be sampled separately. Integrating their continuous eval would lose them.
inline int stackTest(bool correct,float weight){
 const Vec3f n(0,0,1);
 std::cout<<"rough mu base mask sheen coat spec diffuse total\n";
 for(float r:{0.f,.45f,.8f,1.f})for(float mu:{1.f,.7071068f,.258819f,.01f,.0001f})
 for(float base:{1.f,0.f})for(float mask:{0.f,.65f,1.f}){
  BsdfSlice s(n,dir(mu,0),true,true,ShadowTerminatorFix(0));
  Lobes cloth(n,Color(1.f),.55f,3), pigment(n,Color(base),1,1);
  cloth.v.setScale(Color(mask));
  OneMinusVelvetFresnel fuzz(.55f,true);fuzz.setWeight(mask);
  DielectricFresnel coat(1,1.52f), spec(1,1.45f);
  coat.setWeight(weight);spec.setWeight(weight);
  OneMinusFresnel tc(&coat),ts(&spec);
  OneMinusRoughFresnel rc(&coat,r),rs(&spec,r);
  if(correct && r){
   rc.setDirectionalTransmission(ggxLayerTransmission(mu,r,1.52f,rc.eval(mu).r,weight));
   rs.setDirectionalTransmission(ggxLayerTransmission(mu,r,1.45f,rs.eval(mu).r,weight));
  }
  MirrorReflectionBsdfLobe mc(n),ms(n);
  GGXCookTorranceBsdfLobe gc(n,r,Color(averageFresnelReflectance(1.52f))),gs(n,r,Color(averageFresnelReflectance(1.45f)));
  BsdfLobe *c=r?static_cast<BsdfLobe*>(&gc):&mc,*p=r?static_cast<BsdfLobe*>(&gs):&ms;
  c->setFresnel(&coat);p->setFresnel(&spec);
  Fresnel *ct=r?static_cast<Fresnel*>(&rc):&tc,*st=r?static_cast<Fresnel*>(&rs):&ts;
  UnderBsdfLobe c1(c,n),p1(p,n),p2(&p1,n),d1(&pigment.d,n),d2(&d1,n),d3(&d2,n);
  c1.setFresnel(&fuzz);p1.setFresnel(ct);p2.setFresnel(&fuzz);
  d1.setFresnel(st);d2.setFresnel(ct);d3.setFresnel(&fuzz);
  double a=0,b=0,h=0,d=0;
  if(!r){Vec3f w;float q;a=c1.sample(s,.5,.5,w,q).r;b=p2.sample(s,.5,.5,w,q).r;}
  const int S=192,P=256;
  for(int j=0;j<S;j++)for(int k=0;k<P;k++){
    const Vec3f w=dir((j+.5f)/S,(2*benchPi/P)*(k+.5f));
    const double dw=2*benchPi/(S*P);
    if(r){a+=c1.eval(s,w).r*dw;b+=p2.eval(s,w).r*dw;}
    h+=cloth.v.eval(s,w).r*dw; d+=d3.eval(s,w).r*dw;
  }
  std::cout<<r<<" "<<mu<<" "<<base<<" "<<mask<<" "<<h<<" "<<a<<" "<<b<<" "<<d<<" "<<a+b+h+d<<std::endl;
 }
 return 0;
}
