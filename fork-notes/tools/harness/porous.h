#pragma once
#ifdef COMPARE_VMF
#include "Vmf.h"
inline int porousTest(){
 std::cout<<"mu albedo EON VMF\n";
 for(float mu:{1.f,.70710678f,.258819f,.01f,.0001f})for(float a:{1.f,.63f,.3f}){
  Lobes lobes(Vec3f(0,0,1),Color(a),1,1);
  BsdfSlice s(Vec3f(0,0,1),dir(mu,0),true,true,ShadowTerminatorFix(0));
  double eon=0,vmf=0;
  for(int j=0;j<512;j++)for(int k=0;k<256;k++){
   Vec3f w=dir((j+.5f)/512,(k+.5f)*(2*benchPi/256));
   vmf+=w.z*vmfEval(mu,w.z,w.x*s.getWo().x,1,a);
   eon+=lobes.d.eval(s,w).r;
  }
  std::cout<<mu<<" "<<a<<" "<<eon*2*benchPi/131072<<" "<<vmf*2*benchPi/131072<<"\n";
 }
 return 0;
}
#endif
