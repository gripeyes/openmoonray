#pragma once
inline int edges(){
 int bad=0,count=0;
 float worst=0,unit=0;
 for(float scale:{.01f,1.f})for(float a:{0.f,1.f})for(int m:{1,3})
 for(float rough:{0.f,.5f,1.f})for(float slope:{0.f,1.e-6f,.0001f,1.f,10000.f}){
  Vec3f n=normalize(Vec3f(scale,scale,scale)),wo=normalize(n+Vec3f(slope,-slope,0));
  Lobes obj(n,Color(a),rough,m);
  const auto& l=obj.at(m);BsdfSlice s(n,wo,true,true,ShadowTerminatorFix(0));
  for(float u:{0.f,.00001f,.2f,.5f,.99999f,1.f})for(float v:{0.f,.37f,.99f,1.f}){
   float p=0,q=0;Vec3f w(0.f);
   float f=l.sample(s,u,v,w,p).r,g=l.eval(s,w,&q).r;count++;
   if(!std::isfinite(p+q+f+g+length(w))||p<0||q<0||(a==0&&f!=0))bad++;
   if(p>0){unit=std::max(unit,fabsf(length(w)-1));
    worst=std::max({worst,fabsf(f-g)/(1+f),fabsf(p-q)/(1+p)});}
  }
 }
 std::cout<<count<<" samples "<<bad<<" invalid "<<unit<<" norm error "<<worst<<" sample eval error\n";
 return bad||unit>.0001f||worst>.001f;
}
