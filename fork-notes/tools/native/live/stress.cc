#include <functional>
// Direct or Arras renderer, without a window: PLUG picks the renderer, S the scene, T the tests.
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
#include <chrono>
#include <thread>
#include <cstdio>
#include <cstring>
#include <memory>
#include <map>
#include <string>
#include <algorithm>
#include <vector>
#include <sys/sysctl.h>
#include <libproc.h>
PXR_NAMESPACE_USING_DIRECTIVE
using namespace std::chrono;
using V4=std::array<double,4>;
static double ms(steady_clock::time_point t){return duration<double,std::milli>(steady_clock::now()-t).count();}
static double mb(){task_vm_info_data_t i; mach_msg_type_number_t n=TASK_VM_INFO_COUNT; task_info(mach_task_self(),TASK_VM_INFO,(task_info_t)&i,&n); return i.phys_footprint/1048576.;}
static int threads(){thread_act_array_t a; mach_msg_type_number_t n=0; task_threads(mach_task_self(),&a,&n); vm_deallocate(mach_task_self(),(vm_address_t)a,n*sizeof(*a)); return n;}
static const TfToken col("color");
struct View {
 UsdStageRefPtr s; std::unique_ptr<UsdImagingGLEngine> e; UsdImagingGLRenderParams p; int W,H; double worst=0;
 View(UsdStageRefPtr st,int w,int h):s(st),W(w),H(h){
  TfToken id(getenv("PLUG")); e.reset(new UsdImagingGLEngine(HdDriver(),id,false)); if(e->GetCurrentRendererId()!=id||!e->SetRendererAov(col)){puts("NO RENDERER");exit(3);}
  e->SetEnablePresentation(false); size(w,h); cam(0); }
 void size(int w,int h){W=w;H=h; e->SetRenderViewport(GfVec4d(0,0,w,h)); e->SetRenderBufferSize(GfVec2i(w,h));}
 void cam(double x){GfFrustum f; f.SetPerspective(12.2,W/double(H),.1,100); f.SetPosition(GfVec3d(x,0,11)); e->SetCameraState(f.ComputeViewMatrix(),f.ComputeProjectionMatrix());}
 V4 draw(){auto t=steady_clock::now(); e->Render(s->GetPseudoRoot(),p); auto r=e->GetAovRenderBuffer(col); V4 v{}; if(r){r->Resolve(); int w=r->GetWidth(),h=r->GetHeight();
   if(r->GetFormat()==HdFormatFloat32Vec4){auto q=(float*)r->Map(); if(q){for(int j=0;j<w*h;j++) v[(j%w)*4/w]+=(q[4*j]+q[4*j+1]+q[4*j+2])/(w*h/4.); r->Unmap();}}}
   worst=std::max(worst,ms(t)); return v;}
 double grain(){ auto r=e->GetAovRenderBuffer(col); double g=0,m=0; int w=r->GetWidth(),h=r->GetHeight(); if(r->GetFormat()!=HdFormatFloat32Vec4) return -1; auto q=(float*)r->Map(); for(int j=1;j<w*h;j++) if(j%w){ g+=std::abs(q[4*j+1]-q[4*j-3]); m+=q[4*j+1]; } r->Unmap(); return g/m; }
 bool done(){return e->IsConverged();}
 V4 finish(double lim=9000){auto t=steady_clock::now(); V4 v; do{v=draw(); std::this_thread::sleep_for(milliseconds(8));}while(ms(t)<lim&&!(ms(t)>60&&done())); if(!done())printf("   NOT CONVERGED "); return draw();}
};
static double dist(const V4&a,const V4&b){double d=0;for(int i=0;i<4;i++)d=std::max(d,std::abs(a[i]-b[i]));return d;}
static void show(const char*n,const V4&v,double t){printf("%-22s %.4f %.4f %.4f %.4f  %.0f ms\n",n,v[0],v[1],v[2],v[3],t);fflush(stdout);}
int main(){
 auto s=UsdStage::Open(getenv("S")?getenv("S"):"t.usda"); s->SetEditTarget(s->GetSessionLayer());
 auto light=s->GetAttributeAtPath(SdfPath("/l1.inputs:intensity")); std::string T=getenv("T")?getenv("T"):"basic,drag,pause,two,cycle,geo";
 auto on=[&](const char*n){return T.find(n)!=std::string::npos;}; bool ok=true; auto check=[&](bool c,const char*n){printf("%s %s\n",c?"PASS":"FAIL",n);ok&=c;fflush(stdout);};
 auto t0=steady_clock::now(); auto v=std::make_unique<View>(s,384,96); V4 z{}; auto a=v->draw(); double first=0; while(dist(a,z)==0&&ms(t0)<20000){a=v->draw();std::this_thread::sleep_for(milliseconds(2));} first=ms(t0);
 auto ref=v->finish(20000); printf("first picture %.0f ms, finished %.0f ms, longest call %.0f ms, %.0f MB, %d threads\n",first,ms(t0),v->worst,mb(),threads());
 if(on("basic")){ light.Set(120.f); auto b=v->finish(); light.Set(60.f); auto c=v->finish(); show("light x2",b,0); show("back",c,0); check(std::abs(b[2]/ref[2]-2)<.15&&dist(c,ref)<.003,"light edit and back"); }
 if(on("drag")) for(int step:{40,100}){ light.Set(60.f); v->finish(); V4 last=v->draw(); int seen=0,n=0; v->worst=0; std::vector<double> calls; auto t=steady_clock::now(); double gap=0; auto lastseen=t;
   while(ms(t)<4000){ auto u=steady_clock::now(); light.Set(float(60+50*sin(n++*.4))); while(ms(u)<step){ auto k=steady_clock::now(); auto b=v->draw(); calls.push_back(ms(k)); if(dist(b,last)>.0015){seen++;last=b;gap=std::max(gap,ms(lastseen));lastseen=steady_clock::now();} std::this_thread::sleep_for(milliseconds(8)); } }
   light.Set(60.f); auto k=steady_clock::now(); auto b=v->finish(); double back=ms(k); std::sort(calls.begin(),calls.end());
   printf("drag every %3d ms: %d edits, %d pictures, longest without picture %.0f ms, host call median %.1f, 99%% %.1f, worst %.1f ms, settled in %.0f ms\n",step,n,seen,gap,calls[calls.size()/2],calls[calls.size()*99/100],calls.back(),back); check(dist(b,ref)<.003&&seen>n/4,"drag ends right"); }
 if(on("pause")){ light.Set(20.f); v->draw(); v->e->PauseRenderer(); light.Set(120.f); for(int i=0;i<20;i++){v->draw();std::this_thread::sleep_for(milliseconds(10));} v->e->ResumeRenderer(); auto b=v->finish(); check(std::abs(b[2]/ref[2]-2)<.15,"edit while paused shows after resume"); light.Set(60.f); v->finish();
   for(int i=0;i<30;i++){v->e->PauseRenderer();v->draw();v->e->ResumeRenderer();v->draw();} check(dist(v->finish(),ref)<.003,"30 fast pauses");
   v->e->InvokeRendererCommand(TfToken("restart_arras")); check(dist(v->finish(),ref)<.003,"restart"); v->e->InvokeRendererCommand(TfToken("reload_textures")); check(dist(v->finish(),ref)<.003,"reload textures"); }
 if(on("size")){ int w[]={512,200,640,384}; for(int x:w){v->size(x,x/4); v->draw(); v->draw();} check(dist(v->finish(),ref)<.004,"resize"); v->cam(1); v->draw(); v->cam(0); check(dist(v->finish(),ref)<.003,"camera"); }
 if(on("denoise")){ TfToken k("enableDenoise"); double g0=v->grain(); v->e->SetRendererSetting(k,VtValue(true)); auto b=v->finish(); double g1=v->grain(); v->e->SetRendererSetting(k,VtValue(false)); auto c=v->finish(); double g2=v->grain();
   printf("grain plain %.4f denoised %.4f plain again %.4f\n",g0,g1,g2); check(g1<g0*.93&&std::abs(g2/g0-1)<.02,"denoising on and off after the picture is done"); check(dist(b,ref)<.01&&dist(c,ref)<.003,"denoising keeps the brightness");
   v->e->SetRendererSetting(k,VtValue(!getenv("NODN"))); for(int W:{384,1280}){ v->size(W,W==384?96:720); v->finish(1500); std::vector<double> calls; int n=0,seen=0; V4 last=v->draw(); auto t=steady_clock::now(); while(ms(t)<4000){ auto u=steady_clock::now(); light.Set(float(60+50*sin(n++*.4))); while(ms(u)<60){ auto k=steady_clock::now(); auto q=v->draw(); calls.push_back(ms(k)); if(dist(q,last)>.0015){seen++;last=q;} std::this_thread::sleep_for(milliseconds(8)); } }
     std::sort(calls.begin(),calls.end()); light.Set(60.f); auto q=v->finish(2500); printf("light drag denoised %d wide: %d pictures in 4 s, host call median %.1f, 95%% %.1f, worst %.1f ms, grain %.4f\n",W,seen,calls[calls.size()/2],calls[calls.size()*95/100],calls.back(),v->grain()); }
   v->size(384,96); v->e->SetRendererSetting(k,VtValue(false)); auto tb=steady_clock::now(); auto z=v->finish(25000); printf("grain back %.4f after %.0f ms, done %d, brightness %.4f instead of %.4f\n",v->grain(),ms(tb),v->done(),z[1],ref[1]); check(dist(z,ref)<.003,"back to plain"); }
 if(on("aov")){ for(auto n:{"depth","normal","primId","instanceId","elementId","cameraDepth"}){ TfToken k(n); bool set=v->e->SetRendererAov(k); if(!set){printf("aov %s not offered\n",n);continue;} auto t=steady_clock::now(); for(int i=0;i<4000&&!(ms(t)>60&&v->done())&&ms(t)<8000;i++){v->draw();std::this_thread::sleep_for(milliseconds(5));} v->draw();
   auto r=v->e->GetAovRenderBuffer(k); std::map<std::string,int> d; int w=0,h=0; if(r){ r->Resolve(); w=r->GetWidth();h=r->GetHeight(); size_t b=HdDataSizeOfFormat(r->GetFormat()); auto q=(char*)r->Map(); if(q) for(int j=0;j<w*h;j++) d[std::string(q+j*b,b)]++; r->Unmap(); }
   printf("grain aov %-12s %dx%d, %zu different values, done %d\n",n,w,h,d.size(),v->done()); fflush(stdout); check(d.size()>1&&v->done(),n); }
   v->e->SetRendererAov(col); check(dist(v->finish(),ref)<.003,"back to color"); }
 if(on("mode")){ TfToken k("sceneVariable_sampling_mode"); auto g=[&](int m){ v->e->SetRendererSetting(k,VtValue(m)); return v->finish(20000); }; v->e->SetRendererSetting(TfToken("sceneVariable_max_adaptive_samples"),VtValue(32)); v->e->SetRendererSetting(TfToken("sceneVariable_min_adaptive_samples"),VtValue(8));
   auto a=g(1); double n1=v->grain(); auto u=g(0); double n0=v->grain(); printf("grain uniform %.4f, adaptive %.4f\n",n0,n1); check(std::abs(n1-n0)>.004,"adaptive from the viewport panel (the number is the place in the menu)"); check(dist(a,ref)<.01&&dist(u,ref)<.003,"same brightness");
   auto t=steady_clock::now(); v->e->SetRendererSetting(k,VtValue(7)); while(ms(t)<1500){v->draw();std::this_thread::sleep_for(milliseconds(10));} check(true,"invalid mode does not end the program"); check(dist(g(0),ref)<.003,"works again after the error"); }
 if(on("switch")){ std::string own=getenv("PLUG"); const char* P[]={"HdMoonrayRendererPlugin","HdMoonrayRendererDebugPlugin"}; double m0=0; bool same=true; for(int i=0;i<6;i++){ v.reset(); setenv("PLUG",P[i%2],1); v.reset(new View(s,384,96)); if(i==3){v->draw();continue;} auto t=steady_clock::now(); auto b=v->finish(14000); double d=dist(b,ref); same&=d<.004; printf("grain switch %d to %s: %.0f ms, difference %.4f, %.0f MB\n",i,P[i%2],ms(t),d,mb()); fflush(stdout); if(i==2)m0=mb(); }
   check(same,"switching between both renderers"); check(mb()<m0+80,"memory after switching"); v.reset(); setenv("PLUG",own.c_str(),1); v.reset(new View(s,384,96)); }
 if(on("instances")){
   const TfToken id("instanceId");
   auto readIds=[&] {
     if (!v->e->SetRendererAov(id)) return false;
     v->finish(20000);
     auto r=v->e->GetAovRenderBuffer(id);
     if (!r || r->GetFormat()!=HdFormatInt32 || !v->done()) return false;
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
   check(dist(v->finish(),ref)<.003,"back to beauty after picking");
   auto blend=s->GetAttributeAtPath(SdfPath("/mat/mt/blend.inputs:blend_amount"));
   blend.Set(.9f);
   auto changed=v->finish();
   check(dist(changed,ref)>.001,"textured blend edit");
   blend.Clear();
   check(dist(v->finish(),ref)<.003,"textured blend reset");
   auto copies=s->GetPrimAtPath(SdfPath("/copies"));
   copies.SetActive(false);
   auto removed=v->finish();
   auto fresh=std::make_unique<View>(s,384,96);
   check(dist(removed,ref)>.001 && dist(removed,fresh->finish())<.003,"deleted instances match fresh view");
   fresh.reset();
   copies.SetActive(true);
   check(dist(v->finish(),ref)<.003 && readIds(),"restore instances and picking IDs");
   v->e->SetRendererAov(col);
 }
 if(on("geo")){ auto b0=UsdGeomSphere(s->GetPrimAtPath(SdfPath("/b0"))); for(int i=0;i<25;i++){ b0.GetRadiusAttr().Set(1.+.3*(i%2)); v->draw(); } b0.GetRadiusAttr().Set(1.); check(dist(v->finish(),ref)<.003,"25 geometry edits");
   s->GetPrimAtPath(SdfPath("/b3")).SetActive(false); auto b=v->finish(); check(b[3]<.02,"delete object"); s->GetPrimAtPath(SdfPath("/b3")).SetActive(true); check(dist(v->finish(),ref)<.003,"undo delete"); }
 if(on("look")){ auto P=[&](const char*p){return s->GetAttributeAtPath(SdfPath(p));}; show("start",ref,0);
  check(ref[1]>2*ref[2],"UDIM tiles in the right place");
  P("/mat/mt/t.inputs:texture").Set(SdfAssetPath(std::string(getenv("TX"))+"/B.<UDIM>.exr")); auto b=v->finish(); show("texture B",b,0); check(b[2]>2*b[1]&&std::abs(b[0]-ref[0])<.004,"other texture");
  P("/mat/mt/t.inputs:texture").Set(SdfAssetPath(std::string(getenv("TX"))+"/A.<UDIM>.exr")); check(dist(v->finish(),ref)<.003,"first texture again");
  auto h=P("/mat/md/d.inputs:height"); h.Set(.2f); b=v->finish(); show("displaced",b,0); check(b[0]>ref[0]*1.2,"displacement"); h.Set(0.f); check(dist(v->finish(),ref)<.003,"displacement back to none");
  v->worst=0; for(int i=0;i<20;i++){h.Set(.02f*(i%10)); v->draw(); std::this_thread::sleep_for(milliseconds(40));} h.Set(0.f); check(dist(v->finish(),ref)<.003,"20 fast displacement edits"); printf("first displacement edits: longest call %.0f ms\n",v->worst);
  auto c=P("/mat/md/s.inputs:albedo"); c.Set(GfVec3f(.1f)); b=v->finish(); show("dark",b,0); check(b[0]<ref[0]*.5,"material color"); for(int i=0;i<30;i++){c.Set(GfVec3f(.1f+.02f*i)); v->draw();} c.Set(GfVec3f(.5f)); check(dist(v->finish(),ref)<.003,"30 fast color edits and back");
  auto rel=s->GetPrimAtPath(SdfPath("/b0")).GetRelationship(TfToken("material:binding")); rel.SetTargets({SdfPath("/mat/m3")}); b=v->finish(); show("other material",b,0); check(std::abs(b[0]-ref[0])>.004,"other material on object"); rel.SetTargets({SdfPath("/mat/md")}); check(dist(v->finish(),ref)<.003,"first material again");
  auto mt=s->GetPrimAtPath(SdfPath("/mat/mt")); mt.SetActive(false); b=v->finish(); show("material deleted",b,0); { auto w=std::make_unique<View>(s,384,96); auto f=w->finish(); show("fresh view, deleted",f,0); check(dist(b,f)<.004,"deleted material same as fresh view"); }
  mt.SetActive(true); check(dist(v->finish(),ref)<.003,"material back"); auto qr=s->GetPrimAtPath(SdfPath("/q")).GetRelationship(TfToken("material:binding")); qr.SetTargets({}); b=v->finish(); show("unbound",b,0); qr.ClearTargets(true); check(dist(v->finish(),ref)<.003,"bound again"); }
 if(on("moved")){ auto q=UsdGeomXformCommonAPI(s->GetPrimAtPath(SdfPath("/q"))); auto b3=UsdGeomXformCommonAPI(s->GetPrimAtPath(SdfPath("/b3")));
  for(auto k:{0,1,2}){ int seen=0; V4 last=v->draw(); auto t=steady_clock::now(); for(int i=0;i<40;i++){ double a=.01*(i+1); if(k==0) q.SetTranslate(GfVec3d(a,a,0)); if(k==1) q.SetRotate(GfVec3f(0,0,float(60*a))); if(k==2) b3.SetTranslate(GfVec3d(3.3,-a,2*a)); for(int j=0;j<10;j++){auto b=v->draw(); if(dist(b,last)>.0003){seen++;last=b;} std::this_thread::sleep_for(milliseconds(10));} }
   double sec=ms(t)/1000; auto b=v->finish(); auto w=std::make_unique<View>(s,384,96); auto f=w->finish(); printf("moved %d: %.1f pictures/s\n",k,seen/sec); show("after moving",b,0); show("fresh view",f,0); check(dist(b,f)<.003,"moved object same as fresh view"); }
  s->GetSessionLayer()->Clear(); check(dist(v->finish(),ref)<.003,"moved back"); }
 if(on("feature")){ std::this_thread::sleep_for(seconds(getenv("WAIT")?atoi(getenv("WAIT")):0)); auto P=[&](const char*p,SdfValueTypeName t){ return s->GetPrimAtPath(SdfPath("/mat/md/s")).CreateAttribute(TfToken(std::string("inputs:")+p),t);}; V4 last=v->finish();
  auto edit=[&](const char*n,std::function<void()> f){ v->worst=0; f(); auto t=steady_clock::now(); V4 b=v->draw(); while(dist(b,last)<.0005&&ms(t)<40000){std::this_thread::sleep_for(milliseconds(5)); b=v->draw();} double first=ms(t); b=v->finish(); auto w=std::make_unique<View>(s,384,96); auto fr=w->finish(40000); printf("feature %-12s first change %.0f ms, longest call %.0f ms, value %.4f fresh %.4f\n",n,first,v->worst,b[0],fr[0]); check(dist(b,fr)<.003,n); last=b; };
  edit("clearcoat",[&]{P("show_clearcoat",SdfValueTypeNames->Bool).Set(true); P("clearcoat",SdfValueTypeNames->Float).Set(1.f); P("clearcoat_roughness",SdfValueTypeNames->Float).Set(.3f);});
  edit("fuzz",[&]{P("show_fuzz",SdfValueTypeNames->Bool).Set(true); P("fuzz",SdfValueTypeNames->Float).Set(.8f);});
  edit("translucency",[&]{P("transmission_color",SdfValueTypeNames->Color3f).Set(GfVec3f(.5f)); P("diffuse_transmission",SdfValueTypeNames->Color3f).Set(GfVec3f(.6f));});
  edit("glass",[&]{P("transmission",SdfValueTypeNames->Float).Set(.9f);});
  edit("plain",[&]{P("diffuse_transmission",SdfValueTypeNames->Color3f).Set(GfVec3f(0.f)); for(auto n:{"transmission","fuzz","clearcoat"}) P(n,SdfValueTypeNames->Float).Set(0.f);}); check(dist(last,ref)<.003,"plain as before"); }
 if(on("two")){ auto w=std::make_unique<View>(s,256,64); auto b=w->finish(); auto c=v->finish(); check(dist(b,ref)<.006&&dist(c,ref)<.003,"two viewports"); light.Set(120.f); for(int i=0;i<6;i++){v->draw();w->draw();std::this_thread::sleep_for(milliseconds(15));} for(int i=0;i<900&&!(v->done()&&w->done());i++){v->draw();w->draw();std::this_thread::sleep_for(milliseconds(10));} b=w->draw();c=v->draw(); show("second x2",b,0); show("first x2",c,0); check(v->done()&&w->done()&&std::abs(b[2]/ref[2]-2)<.15&&std::abs(c[2]/ref[2]-2)<.15,"edit in both"); w.reset(); light.Set(60.f); check(dist(v->finish(),ref)<.003,"close second"); }
 if(on("cycle")){ v.reset(); std::this_thread::sleep_for(milliseconds(300)); printf("closed: %.0f MB, %d threads\n",mb(),threads()); double m0=0; int N=getenv("N")?atoi(getenv("N")):8; for(int i=0;i<N;i++){ v.reset(new View(s,384,96)); if(i%3==1){v->draw();} else if(i%3==2){for(int k=0;k<6;k++){v->draw();std::this_thread::sleep_for(milliseconds(20));}} else {auto b=v->finish(); if(dist(b,ref)>.003)check(false,"picture after reopen");} v.reset(); std::this_thread::sleep_for(milliseconds(100)); if(i==1)m0=mb(); if(i==1||i==N-1)printf("cycle %d: %.0f MB, %d threads\n",i,mb(),threads()); } check(mb()-m0<8.*N,"reopen memory"); }
 v.reset(); puts(ok?"ALL PASS":"SOME FAILED"); fflush(stdout);
}
