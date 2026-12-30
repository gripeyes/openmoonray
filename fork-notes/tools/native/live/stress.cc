#include <functional>
// Offscreen Hydra stress test. PLUG selects the renderer, S the scene, T the tests.
// STRESS_FINISH_MS sets the wait budget for a settled frame (default 40000 ms).
#include <pxr/base/gf/frustum.h>
#include <pxr/usdImaging/usdImagingGL/engine.h>
#include <pxr/imaging/hd/renderBuffer.h>
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/usd/attribute.h>
#include <pxr/usd/usd/prim.h>
#include <pxr/usd/usd/relationship.h>
#include <pxr/usd/usdGeom/sphere.h>
#include <pxr/usd/usdGeom/xformCommonAPI.h>
#include <mach/mach.h>
#include <array>
#include <chrono>
#include <thread>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <map>
#include <string>
#include <algorithm>
#include <vector>
#include <sys/sysctl.h>
#include <libproc.h>
#include <limits>
PXR_NAMESPACE_USING_DIRECTIVE
using namespace std::chrono;
using V4=std::array<double,4>;
static double ms(steady_clock::time_point t){return duration<double,std::milli>(steady_clock::now()-t).count();}
static double mb(){task_vm_info_data_t i; mach_msg_type_number_t n=TASK_VM_INFO_COUNT; task_info(mach_task_self(),TASK_VM_INFO,(task_info_t)&i,&n); return i.phys_footprint/1048576.;}
static int threads(){thread_act_array_t a; mach_msg_type_number_t n=0; task_threads(mach_task_self(),&a,&n); vm_deallocate(mach_task_self(),(vm_address_t)a,n*sizeof(*a)); return n;}
static const TfToken col("color");
static double finishLimit(){
 static const double limit=[] {
  const char* value=std::getenv("STRESS_FINISH_MS");
  if(!value) return 40000.;
  char* end=nullptr;
  double ms=std::strtod(value,&end);
  if(end==value||*end||!std::isfinite(ms)||ms<=0.){
   std::fprintf(stderr,"STRESS_FINISH_MS must be a positive finite number of milliseconds\n");
   std::exit(2);
  }
  return ms;
 }();
 return limit;
}
static constexpr double invalidReadback=std::numeric_limits<double>::quiet_NaN();
static bool finitePixels(const V4& pixels){
 return std::all_of(pixels.begin(),pixels.end(),[](double value){ return std::isfinite(value); });
}
struct SettledFrame {
 V4 pixels;
 bool converged;
 bool ready() const { return converged&&finitePixels(pixels); }
};
struct View {
 UsdStageRefPtr s; std::unique_ptr<UsdImagingGLEngine> e; UsdImagingGLRenderParams p; int W,H; double worst=0;
 View(UsdStageRefPtr st,int w,int h):s(st),W(w),H(h){
  TfToken id(getenv("PLUG")); e.reset(new UsdImagingGLEngine(HdDriver(),id,false)); if(e->GetCurrentRendererId()!=id||!e->SetRendererAov(col)){puts("NO RENDERER");exit(3);}
  e->SetEnablePresentation(false); size(w,h); cam(0); }
 void size(int w,int h){W=w;H=h; e->SetRenderViewport(GfVec4d(0,0,w,h)); e->SetRenderBufferSize(GfVec2i(w,h));}
 void cam(double x){GfFrustum f; f.SetPerspective(12.2,W/double(H),.1,100); f.SetPosition(GfVec3d(x,0,11)); e->SetCameraState(f.ComputeViewMatrix(),f.ComputeProjectionMatrix());}
 V4 draw(){
  auto t=steady_clock::now();
  e->Render(s->GetPseudoRoot(),p);
  auto r=e->GetAovRenderBuffer(col);
  V4 v{invalidReadback,invalidReadback,invalidReadback,invalidReadback};
  if(r){
   r->Resolve();
   if(r->GetWidth()==W&&r->GetHeight()==H&&r->GetFormat()==HdFormatFloat32Vec4){
    const auto* q=static_cast<const float*>(r->Map());
    if(q){
     v={};
     double alpha=0.;
     for(int j=0;j<W*H;j++){
      v[(j%W)*4/W]+=(q[4*j]+q[4*j+1]+q[4*j+2])/(W*H/4.);
      alpha+=q[4*j+3];
     }
     r->Unmap();
     if(!std::isfinite(alpha)) v.fill(invalidReadback);
    }
   }
  }
  worst=std::max(worst,ms(t));
  return v;
 }
 double grain(){
  auto r=e->GetAovRenderBuffer(col);
  if(!r||r->GetWidth()!=W||r->GetHeight()!=H||r->GetFormat()!=HdFormatFloat32Vec4)
   return invalidReadback;
  const auto* q=static_cast<const float*>(r->Map());
  if(!q) return invalidReadback;
  double g=0.,m=0.;
  for(int j=1;j<W*H;j++) if(j%W){
   g+=std::abs(q[4*j+1]-q[4*j-3]);
   m+=q[4*j+1];
  }
  r->Unmap();
  if(!std::isfinite(g)||!std::isfinite(m)||m==0.) return invalidReadback;
  double value=g/m;
  return std::isfinite(value)?value:invalidReadback;
 }
 bool done(){return e->IsConverged();}
 V4 drawUntil(double limit){
  auto t=steady_clock::now();
  do{
   draw();
   std::this_thread::sleep_for(milliseconds(8));
  }while(ms(t)<limit&&!(ms(t)>60&&done()));
  return draw();
 }
 SettledFrame finish(){
  const double limit=finishLimit();
  auto pixels=drawUntil(limit);
  const bool converged=done();
  if(!converged) printf("NOT CONVERGED (%.0f ms wait limit)\n",limit);
  if(!finitePixels(pixels)) puts("INVALID BEAUTY READBACK");
  return {pixels,converged};
 }
};
static double dist(const V4& a,const V4& b){
 double d=0.;
 for(int i=0;i<4;i++){
  const double delta=std::abs(a[i]-b[i]);
  if(!std::isfinite(delta)) return invalidReadback;
  d=std::max(d,delta);
 }
 return d;
}
static bool matches(const SettledFrame& a,const SettledFrame& b,double tolerance){
 return a.ready()&&b.ready()&&dist(a.pixels,b.pixels)<tolerance;
}
static void show(const char*n,const V4&v,double t){printf("%-22s %.4f %.4f %.4f %.4f  %.0f ms\n",n,v[0],v[1],v[2],v[3],t);fflush(stdout);}
int main(){
 auto s=UsdStage::Open(getenv("S")?getenv("S"):"t.usda"); s->SetEditTarget(s->GetSessionLayer());
 auto light=s->GetAttributeAtPath(SdfPath("/l1.inputs:intensity")); std::string T=getenv("T")?getenv("T"):"basic,drag,pause,two,cycle,geo";
 auto on=[&](const char*n){return T.find(n)!=std::string::npos;}; bool ok=true; auto check=[&](bool c,const char*n){printf("%s %s\n",c?"PASS":"FAIL",n);ok&=c;fflush(stdout);};
 auto t0=steady_clock::now(); auto v=std::make_unique<View>(s,384,96); V4 z{}; auto a=v->draw(); double first=0; while((!finitePixels(a)||dist(a,z)==0.)&&ms(t0)<20000){a=v->draw();std::this_thread::sleep_for(milliseconds(2));} first=ms(t0);
 auto ref=v->finish(); printf("first picture %.0f ms, reference %.0f ms, longest call %.0f ms, %.0f MB, %d threads\n",first,ms(t0),v->worst,mb(),threads());
 if(!ref.ready()||dist(ref.pixels,z)==0.){ check(false,"initial reference has converged, finite, nonzero beauty"); puts("SOME FAILED"); return 1; }
 if(on("basic")){ light.Set(120.f); auto b=v->finish(); light.Set(60.f); auto c=v->finish(); show("light x2",b.pixels,0); show("back",c.pixels,0); check(b.ready()&&std::abs(b.pixels[2]/ref.pixels[2]-2)<.15&&matches(c,ref,.003),"light edit and back"); }
 if(on("drag")) for(int step:{40,100}){ light.Set(60.f); auto start=v->finish(); V4 last=v->draw(); int seen=0,n=0; v->worst=0; std::vector<double> calls; auto t=steady_clock::now(); double gap=0; auto lastseen=t;
   while(ms(t)<4000){ auto u=steady_clock::now(); light.Set(float(60+50*sin(n++*.4))); while(ms(u)<step){ auto k=steady_clock::now(); auto b=v->draw(); calls.push_back(ms(k)); if(dist(b,last)>.0015){seen++;last=b;gap=std::max(gap,ms(lastseen));lastseen=steady_clock::now();} std::this_thread::sleep_for(milliseconds(8)); } }
   light.Set(60.f); auto k=steady_clock::now(); auto b=v->finish(); double back=ms(k); std::sort(calls.begin(),calls.end());
   printf("drag every %3d ms: %d edits, %d pictures, longest without picture %.0f ms, host call median %.1f, 99%% %.1f, worst %.1f ms, settled in %.0f ms\n",step,n,seen,gap,calls[calls.size()/2],calls[calls.size()*99/100],calls.back(),back); check(start.ready()&&matches(b,ref,.003)&&seen>n/4,"drag ends right"); }
 if(on("pause")){ light.Set(20.f); v->draw(); v->e->PauseRenderer(); light.Set(120.f); for(int i=0;i<20;i++){v->draw();std::this_thread::sleep_for(milliseconds(10));} v->e->ResumeRenderer(); auto b=v->finish(); check(b.ready()&&std::abs(b.pixels[2]/ref.pixels[2]-2)<.15,"edit while paused shows after resume"); light.Set(60.f); auto beforePauses=v->finish();
   for(int i=0;i<30;i++){v->e->PauseRenderer();v->draw();v->e->ResumeRenderer();v->draw();} check(matches(v->finish(),ref,.003)&&beforePauses.ready(),"30 fast pauses");
   v->e->InvokeRendererCommand(TfToken("restart_arras")); check(matches(v->finish(),ref,.003),"restart"); v->e->InvokeRendererCommand(TfToken("reload_textures")); check(matches(v->finish(),ref,.003),"reload textures"); }
 if(on("size")){ int w[]={512,200,640,384}; for(int x:w){v->size(x,x/4); v->draw(); v->draw();} check(matches(v->finish(),ref,.004),"resize"); v->cam(1); v->draw(); v->cam(0); check(matches(v->finish(),ref,.003),"camera"); }
 if(on("denoise")){ TfToken k("enableDenoise"); const bool plainConverged=v->done(); double g0=v->grain(); v->e->SetRendererSetting(k,VtValue(true)); auto b=v->finish(); double g1=v->grain(); v->e->SetRendererSetting(k,VtValue(false)); auto c=v->finish(); double g2=v->grain();
   printf("grain plain %.4f denoised %.4f plain again %.4f\n",g0,g1,g2); check(plainConverged&&b.ready()&&c.ready()&&std::isfinite(g0)&&std::isfinite(g1)&&std::isfinite(g2)&&g0!=0.&&g1<g0*.93&&std::abs(g2/g0-1)<.02,"denoising on and off after the picture is done"); check(matches(b,ref,.01)&&matches(c,ref,.003),"denoising keeps the brightness");
   v->e->SetRendererSetting(k,VtValue(!getenv("NODN"))); for(int W:{384,1280}){ v->size(W,W==384?96:720); v->drawUntil(1500); std::vector<double> calls; int n=0,seen=0; V4 last=v->draw(); auto t=steady_clock::now(); while(ms(t)<4000){ auto u=steady_clock::now(); light.Set(float(60+50*sin(n++*.4))); while(ms(u)<60){ auto k=steady_clock::now(); auto q=v->draw(); calls.push_back(ms(k)); if(dist(q,last)>.0015){seen++;last=q;} std::this_thread::sleep_for(milliseconds(8)); } }
     std::sort(calls.begin(),calls.end()); light.Set(60.f); v->drawUntil(2500); printf("light drag denoised %d wide: %d pictures in 4 s, host call median %.1f, 95%% %.1f, worst %.1f ms, grain %.4f\n",W,seen,calls[calls.size()/2],calls[calls.size()*95/100],calls.back(),v->grain()); }
   v->size(384,96); v->e->SetRendererSetting(k,VtValue(false)); auto tb=steady_clock::now(); auto z=v->finish(); printf("grain back %.4f after %.0f ms, done %d, brightness %.4f instead of %.4f\n",v->grain(),ms(tb),z.converged,z.pixels[1],ref.pixels[1]); check(matches(z,ref,.003),"back to plain"); }
 if(on("aov")){ for(auto n:{"depth","normal","primId","instanceId","elementId","cameraDepth"}){ TfToken k(n); bool set=v->e->SetRendererAov(k); if(!set){printf("aov %s not offered\n",n);continue;} auto t=steady_clock::now(); for(int i=0;i<4000&&!(ms(t)>60&&v->done())&&ms(t)<8000;i++){v->draw();std::this_thread::sleep_for(milliseconds(5));} v->draw();
   auto r=v->e->GetAovRenderBuffer(k); std::map<std::string,int> d; int w=0,h=0; if(r){ r->Resolve(); w=r->GetWidth();h=r->GetHeight(); size_t b=HdDataSizeOfFormat(r->GetFormat()); auto q=(char*)r->Map(); if(q) for(int j=0;j<w*h;j++) d[std::string(q+j*b,b)]++; r->Unmap(); }
   printf("grain aov %-12s %dx%d, %zu different values, done %d\n",n,w,h,d.size(),v->done()); fflush(stdout); check(d.size()>1&&v->done(),n); }
   v->e->SetRendererAov(col); check(matches(v->finish(),ref,.003),"back to color"); }
 if(on("mode")){ TfToken k("sceneVariable_sampling_mode"); auto g=[&](int m){ v->e->SetRendererSetting(k,VtValue(m)); return v->finish(); }; v->e->SetRendererSetting(TfToken("sceneVariable_max_adaptive_samples"),VtValue(32)); v->e->SetRendererSetting(TfToken("sceneVariable_min_adaptive_samples"),VtValue(8));
   auto a=g(1); double n1=v->grain(); auto u=g(0); double n0=v->grain(); printf("grain uniform %.4f, adaptive %.4f\n",n0,n1); check(a.ready()&&u.ready()&&std::isfinite(n1)&&std::isfinite(n0)&&std::abs(n1-n0)>.004,"adaptive from the viewport panel (the number is the place in the menu)"); check(matches(a,ref,.01)&&matches(u,ref,.003),"same brightness");
   auto t=steady_clock::now(); v->e->SetRendererSetting(k,VtValue(7)); while(ms(t)<1500){v->draw();std::this_thread::sleep_for(milliseconds(10));} check(true,"invalid mode does not end the program"); check(matches(g(0),ref,.003),"works again after the error"); }
 if(on("switch")){ std::string own=getenv("PLUG"); const char* P[]={"HdMoonrayRendererPlugin","HdMoonrayRendererDebugPlugin"}; double m0=0; bool same=true; for(int i=0;i<6;i++){ v.reset(); setenv("PLUG",P[i%2],1); v.reset(new View(s,384,96)); if(i==3){v->draw();continue;} auto t=steady_clock::now(); auto b=v->finish(); double d=dist(b.pixels,ref.pixels); same&=b.ready()&&d<.004; printf("grain switch %d to %s: %.0f ms, difference %.4f, %.0f MB\n",i,P[i%2],ms(t),d,mb()); fflush(stdout); if(i==2)m0=mb(); }
   check(same,"switching between both renderers"); check(mb()<m0+80,"memory after switching"); v.reset(); setenv("PLUG",own.c_str(),1); v.reset(new View(s,384,96)); }
 if(on("instances")){
   const TfToken id("instanceId");
   auto readIds=[&] {
     if (!v->e->SetRendererAov(id)) return false;
     v->drawUntil(finishLimit());
     if(!v->done()) return false;
     auto r=v->e->GetAovRenderBuffer(id);
     if (!r || r->GetFormat()!=HdFormatInt32) return false;
     r->Resolve();
     const int* ids=static_cast<const int*>(r->Map());
     if (!ids) return false;
     int zero=0,one=0,wrong=0;
     for (int j=0;j<r->GetWidth()*r->GetHeight();++j) {
       int x=j%r->GetWidth();
       if(ids[j]==1) { ++one; if(x<r->GetWidth()/2) ++wrong; }
       if(ids[j]==0 && x<r->GetWidth()/2) ++zero;
     }
     r->Unmap();
     printf("instance IDs left zero %d right one %d misplaced %d\n",zero,one,wrong);
     return zero>0 && one>0 && wrong==0;
   };
   check(readIds(),"instance picking IDs");
   v->e->SetRendererAov(col);
   check(matches(v->finish(),ref,.003),"back to beauty after picking");
   auto blend=s->GetAttributeAtPath(SdfPath("/mat/mt/blend.inputs:blend_amount"));
   blend.Set(.9f);
   auto changed=v->finish();
   check(changed.ready()&&dist(changed.pixels,ref.pixels)>.001,"textured blend edit");
   blend.Clear();
   check(matches(v->finish(),ref,.003),"textured blend reset");
   auto copies=s->GetPrimAtPath(SdfPath("/copies"));
   copies.SetActive(false);
   auto removed=v->finish();
   auto fresh=std::make_unique<View>(s,384,96);
   auto freshFrame=fresh->finish();
   check(matches(removed,freshFrame,.003) && dist(removed.pixels,ref.pixels)>.001,"deleted instances match fresh view");
   fresh.reset();
   copies.SetActive(true);
   check(matches(v->finish(),ref,.003) && readIds(),"restore instances and picking IDs");
   v->e->SetRendererAov(col);
 }
 if(on("geo")){ auto b0=UsdGeomSphere(s->GetPrimAtPath(SdfPath("/b0"))); for(int i=0;i<25;i++){ b0.GetRadiusAttr().Set(1.+.3*(i%2)); v->draw(); } b0.GetRadiusAttr().Set(1.); check(matches(v->finish(),ref,.003),"25 geometry edits");
   s->GetPrimAtPath(SdfPath("/b3")).SetActive(false); auto b=v->finish(); check(b.ready()&&b.pixels[3]<.02,"delete object"); s->GetPrimAtPath(SdfPath("/b3")).SetActive(true); check(matches(v->finish(),ref,.003),"undo delete"); }
 if(on("look")){ auto P=[&](const char*p){return s->GetAttributeAtPath(SdfPath(p));}; show("start",ref.pixels,0);
  check(ref.pixels[1]>2*ref.pixels[2],"UDIM tiles in the right place");
  P("/mat/mt/t.inputs:texture").Set(SdfAssetPath(std::string(getenv("TX"))+"/B.<UDIM>.exr")); auto b=v->finish(); show("texture B",b.pixels,0); check(b.ready()&&b.pixels[2]>2*b.pixels[1]&&std::abs(b.pixels[0]-ref.pixels[0])<.004,"other texture");
  P("/mat/mt/t.inputs:texture").Set(SdfAssetPath(std::string(getenv("TX"))+"/A.<UDIM>.exr")); check(matches(v->finish(),ref,.003),"first texture again");
  auto h=P("/mat/md/d.inputs:height"); h.Set(.2f); b=v->finish(); show("displaced",b.pixels,0); check(b.ready()&&b.pixels[0]>ref.pixels[0]*1.2,"displacement"); h.Set(0.f); check(matches(v->finish(),ref,.003),"displacement back to none");
  v->worst=0; for(int i=0;i<20;i++){h.Set(.02f*(i%10)); v->draw(); std::this_thread::sleep_for(milliseconds(40));} h.Set(0.f); check(matches(v->finish(),ref,.003),"20 fast displacement edits"); printf("first displacement edits: longest call %.0f ms\n",v->worst);
  auto c=P("/mat/md/s.inputs:albedo"); c.Set(GfVec3f(.1f)); b=v->finish(); show("dark",b.pixels,0); check(b.ready()&&b.pixels[0]<ref.pixels[0]*.5,"material color"); for(int i=0;i<30;i++){c.Set(GfVec3f(.1f+.02f*i)); v->draw();} c.Set(GfVec3f(.5f)); check(matches(v->finish(),ref,.003),"30 fast color edits and back");
  auto rel=s->GetPrimAtPath(SdfPath("/b0")).GetRelationship(TfToken("material:binding")); rel.SetTargets({SdfPath("/mat/m3")}); b=v->finish(); show("other material",b.pixels,0); check(b.ready()&&std::abs(b.pixels[0]-ref.pixels[0])>.004,"other material on object"); rel.SetTargets({SdfPath("/mat/md")}); check(matches(v->finish(),ref,.003),"first material again");
  auto mt=s->GetPrimAtPath(SdfPath("/mat/mt")); mt.SetActive(false); b=v->finish(); show("material deleted",b.pixels,0); { auto w=std::make_unique<View>(s,384,96); auto f=w->finish(); show("fresh view, deleted",f.pixels,0); check(matches(b,f,.004),"deleted material same as fresh view"); }
  mt.SetActive(true); check(matches(v->finish(),ref,.003),"material back"); }
 // Allow isolated preflight of the default displayColor/displayOpacity pipeline.
 if(on("look") || on("unbind")){
  auto binding=s->GetPrimAtPath(SdfPath("/q")).GetRelationship(TfToken("material:binding"));
  check(binding.SetTargets({}),"clear binding");
  auto start=steady_clock::now();
  auto unbound=v->finish();
  show("unbound",unbound.pixels,ms(start));
  check(unbound.ready()&&dist(unbound.pixels,ref.pixels)>.001,"unbound material changed");
  if(unbound.ready()){
   auto fresh=std::make_unique<View>(s,384,96);
   check(matches(unbound,fresh->finish(),.004),"unbound same as fresh view");
  }
  check(binding.ClearTargets(true),"restore binding");
  check(matches(v->finish(),ref,.003),"bound again");
 }
 if(on("moved")){ auto q=UsdGeomXformCommonAPI(s->GetPrimAtPath(SdfPath("/q"))); auto b3=UsdGeomXformCommonAPI(s->GetPrimAtPath(SdfPath("/b3")));
  for(auto k:{0,1,2}){ int seen=0; V4 last=v->draw(); auto t=steady_clock::now(); for(int i=0;i<40;i++){ double a=.01*(i+1); if(k==0) q.SetTranslate(GfVec3d(a,a,0)); if(k==1) q.SetRotate(GfVec3f(0,0,float(60*a))); if(k==2) b3.SetTranslate(GfVec3d(3.3,-a,2*a)); for(int j=0;j<10;j++){auto b=v->draw(); if(dist(b,last)>.0003){seen++;last=b;} std::this_thread::sleep_for(milliseconds(10));} }
   double sec=ms(t)/1000; auto b=v->finish(); auto w=std::make_unique<View>(s,384,96); auto f=w->finish(); printf("moved %d: %.1f pictures/s\n",k,seen/sec); show("after moving",b.pixels,0); show("fresh view",f.pixels,0); check(matches(b,f,.003),"moved object same as fresh view"); }
  s->GetSessionLayer()->Clear(); check(matches(v->finish(),ref,.003),"moved back"); }
 if(on("feature")){ std::this_thread::sleep_for(seconds(getenv("WAIT")?atoi(getenv("WAIT")):0)); auto P=[&](const char*p,SdfValueTypeName t){ return s->GetPrimAtPath(SdfPath("/mat/md/s")).CreateAttribute(TfToken(std::string("inputs:")+p),t);}; auto last=v->finish();
  if(!last.ready()) check(false,"feature starting frame converged");
  auto edit=[&](const char*n,std::function<void()> f){ v->worst=0; f(); auto t=steady_clock::now(); V4 b=v->draw(); while((!finitePixels(b)||dist(b,last.pixels)<.0005)&&ms(t)<40000){std::this_thread::sleep_for(milliseconds(5)); b=v->draw();} double first=ms(t); auto result=v->finish(); auto w=std::make_unique<View>(s,384,96); auto fr=w->finish(); printf("feature %-12s first change %.0f ms, longest call %.0f ms, value %.4f fresh %.4f\n",n,first,v->worst,result.pixels[0],fr.pixels[0]); check(matches(result,fr,.003),n); last=result; };
  edit("clearcoat",[&]{P("show_clearcoat",SdfValueTypeNames->Bool).Set(true); P("clearcoat",SdfValueTypeNames->Float).Set(1.f); P("clearcoat_roughness",SdfValueTypeNames->Float).Set(.3f);});
  edit("fuzz",[&]{P("show_fuzz",SdfValueTypeNames->Bool).Set(true); P("fuzz",SdfValueTypeNames->Float).Set(.8f);});
  edit("translucency",[&]{P("transmission_color",SdfValueTypeNames->Color3f).Set(GfVec3f(.5f)); P("diffuse_transmission",SdfValueTypeNames->Color3f).Set(GfVec3f(.6f));});
  edit("glass",[&]{P("transmission",SdfValueTypeNames->Float).Set(.9f);});
  edit("plain",[&]{P("diffuse_transmission",SdfValueTypeNames->Color3f).Set(GfVec3f(0.f)); for(auto n:{"transmission","fuzz","clearcoat"}) P(n,SdfValueTypeNames->Float).Set(0.f);}); check(matches(last,ref,.003),"plain as before"); }
 if(on("two")){ auto w=std::make_unique<View>(s,256,64); auto b=w->finish(); auto c=v->finish(); check(matches(b,ref,.006)&&matches(c,ref,.003),"two viewports"); light.Set(120.f); for(int i=0;i<6;i++){v->draw();w->draw();std::this_thread::sleep_for(milliseconds(15));} for(int i=0;i<900&&!(v->done()&&w->done());i++){v->draw();w->draw();std::this_thread::sleep_for(milliseconds(10));} auto second=w->draw();auto first=v->draw(); show("second x2",second,0); show("first x2",first,0); check(v->done()&&w->done()&&finitePixels(first)&&finitePixels(second)&&std::abs(second[2]/ref.pixels[2]-2)<.15&&std::abs(first[2]/ref.pixels[2]-2)<.15,"edit in both"); w.reset(); light.Set(60.f); check(matches(v->finish(),ref,.003),"close second"); }
 if(on("cycle")){ v.reset(); std::this_thread::sleep_for(milliseconds(300)); printf("closed: %.0f MB, %d threads\n",mb(),threads()); double m0=0; int N=getenv("N")?atoi(getenv("N")):8; for(int i=0;i<N;i++){ v.reset(new View(s,384,96)); if(i%3==1){v->draw();} else if(i%3==2){for(int k=0;k<6;k++){v->draw();std::this_thread::sleep_for(milliseconds(20));}} else {auto b=v->finish(); if(!b.ready()||!(dist(b.pixels,ref.pixels)<=.003))check(false,"picture after reopen");} v.reset(); std::this_thread::sleep_for(milliseconds(100)); if(i==1)m0=mb(); if(i==1||i==N-1)printf("cycle %d: %.0f MB, %d threads\n",i,mb(),threads()); } check(mb()-m0<8.*N,"reopen memory"); }
 v.reset(); puts(ok?"ALL PASS":"SOME FAILED"); fflush(stdout);
 return ok?0:1;
}
