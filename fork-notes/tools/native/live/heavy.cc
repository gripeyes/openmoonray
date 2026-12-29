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
#include <functional>
#include <chrono>
#include <thread>
#include <cstdio>
#include <cstring>
#include <memory>
#include <algorithm>
#include <vector>
#include <sys/sysctl.h>
#include <libproc.h>
#include <pxr/usd/usdGeom/bboxCache.h>
#include <pxr/usd/usdGeom/xformable.h>
#include <pxr/usd/usdShade/shader.h>
#include <pxr/usd/usd/primRange.h>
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
 bool done(){return e->IsConverged();}
 V4 finish(double lim=9000){auto t=steady_clock::now(); V4 v; do{v=draw(); std::this_thread::sleep_for(milliseconds(8));}while(ms(t)<lim&&!(ms(t)>60&&done())); if(!done())printf("   NOT CONVERGED "); return draw();}
};
static double dist(const V4&a,const V4&b){double d=0;for(int i=0;i<4;i++)d=std::max(d,std::abs(a[i]-b[i]));return d;}
static void show(const char*n,const V4&v,double t){printf("%-22s %.4f %.4f %.4f %.4f  %.0f ms\n",n,v[0],v[1],v[2],v[3],t);fflush(stdout);}

// memory of the helper processes of this renderer
static double helpers(double&cpu){ int pids[4096]; int n=proc_listallpids(pids,sizeof pids); double m=0; cpu=0; std::vector<int> all{getpid()}; bool more=true; std::vector<int> par(n);
 for(int i=0;i<n;i++){proc_bsdshortinfo b; par[i]=proc_pidinfo(pids[i],PROC_PIDT_SHORTBSDINFO,0,&b,sizeof b)>0?(int)b.pbsi_ppid:0;}
 while(more){more=false; for(int i=0;i<n;i++) if(std::count(all.begin(),all.end(),par[i])&&!std::count(all.begin(),all.end(),pids[i])){all.push_back(pids[i]);more=true;}}
 for(int p:all){rusage_info_v4 r; if(!proc_pid_rusage(p,RUSAGE_INFO_V4,(rusage_info_t*)&r)){ if(p!=getpid())m+=r.ri_phys_footprint/1048576.; cpu+=(r.ri_user_time+r.ri_system_time)*125./3/1e9; }} return m; }
int main(){
 auto s=UsdStage::Open(getenv("S")?getenv("S"):"veiled.usdc"); s->SetEditTarget(s->GetSessionLayer());
 if(getenv("SUB")) for(auto n:{"sculpt","cloth"}) s->GetPrimAtPath(SdfPath(std::string("/sopcreate1/")+n)).GetAttribute(TfToken("subdivisionScheme")).Set(TfToken("catmullClark"));
 int W=getenv("W")?atoi(getenv("W")):480,H=W; UsdGeomBBoxCache bb(UsdTimeCode::EarliestTime(),{UsdGeomTokens->default_,UsdGeomTokens->render}); auto box=bb.ComputeWorldBound(s->GetPrimAtPath(SdfPath("/sopcreate1"))).ComputeAlignedRange(); auto c=box.GetMidpoint(); double R=box.GetSize()[1]*.62;
 View v(s,W,H); if(getenv("SUB")) v.p.complexity=1.f+.1f*atoi(getenv("SUB")); auto cam=[&](double a){GfFrustum f; f.SetPerspective(35,1,.01,1000); double d=R/tan(35*M_PI/360); f.SetPosition(c+GfVec3d(d*sin(a),0,d*cos(a))); f.SetRotation(GfRotation(GfVec3d(0,1,0),a*180/M_PI)); v.e->SetCameraState(f.ComputeViewMatrix(),f.ComputeProjectionMatrix());}; cam(0);
 auto light=s->GetAttributeAtPath(SdfPath("/lights/light1.inputs:intensity")); float L=1; light.Get(&L);
 UsdAttribute rough; for(auto p:s->Traverse()) if(p.GetTypeName()=="Shader"&&p.GetPath().HasPrefix(SdfPath("/materials/VeiledFace_DwaBase_Start"))) for(auto n:{"inputs:roughness","inputs:specular_roughness"}) if(!rough&&p.GetAttribute(TfToken(n))) rough=p.GetAttribute(TfToken(n));
 printf("ROW material control %s\n",rough?rough.GetPath().GetText():"none"); auto sculpt=UsdGeomXformCommonAPI(s->GetPrimAtPath(SdfPath("/sopcreate1/cloth")));
 if(getenv("PS")) v.e->SetRendererSetting(TfToken("sceneVariable_pixel_samples"),VtValue(atoi(getenv("PS")))); double cpu0,cpu1; auto t0=steady_clock::now(); V4 z{}; auto a=v.draw(); while(dist(a,z)==0&&ms(t0)<40000){std::this_thread::sleep_for(milliseconds(2)); a=v.draw();}
 printf("ROW first picture %.0f ms, longest host call %.0f ms\n",ms(t0),v.worst);
 double D=getenv("SEC")?atof(getenv("SEC")):4; int step=100;
 auto drag=[&](const char*n,std::function<void(double)> f){ auto t=steady_clock::now(); int e=0,seen=0; double gap=0; auto ls=t; V4 last=v.draw(); std::vector<double> calls;
   while(ms(t)<D*1000){ auto u=steady_clock::now(); auto k0=u; f(sin(e++*.5)); bool one=false; while(ms(u)<step||!one){ one=true; auto k=steady_clock::now(); auto b=v.draw(); calls.push_back(ms(k)); if(getenv("TRACE")){ static V4 o{}; if(dist(b,o)>0){ printf("T %.0f x %.3f v %.8f %.8f\n",ms(t),sin((e-1)*.5),b[0],b[1]); o=b; } } if(dist(b,last)>1e-7){seen++;last=b;gap=std::max(gap,ms(ls));ls=steady_clock::now();} std::this_thread::sleep_for(milliseconds(8)); } }
   std::sort(calls.begin(),calls.end()); f(0); auto t1=steady_clock::now(); V4 b=v.draw(); auto q=b; double first=ms(t1); while(dist(q,b)==0&&ms(t1)<15000){std::this_thread::sleep_for(milliseconds(2));q=v.draw();}
   printf("ROW drag %-9s edits/s %.1f pictures/s %.1f longest gap %.0f ms, host call median %.1f 95%% %.0f worst %.0f ms, one edit to picture %.0f ms\n",n,e/D,seen/D,gap,calls[calls.size()/2],calls[calls.size()*95/100],calls.back(),ms(t1)); fflush(stdout); };

 auto still=[&](int k){ for(int i=0;i<k;i++){ cam(.01*(i+1)); helpers(cpu0); auto t=steady_clock::now(); v.finish(40000); helpers(cpu1); printf("ROW still %s %.2f s, CPU %.1f s\n",v.done()?"done":"unfinished",ms(t)/1000,cpu1-cpu0); fflush(stdout);} };
 if(getenv("STILL")){ still(atoi(getenv("STILL"))); _exit(0); }
 if(getenv("SOAK")){ double T=atof(getenv("SOAK"))*1000, next=15000, x; auto t=steady_clock::now(); long n=0,seen=0,moves=0; V4 last=v.draw(); while(ms(t)<T){ x=sin(n*.37); switch(n%4){case 0:light.Set(float(L*(1.2+x)));break; case 1:cam(x*.3);break; case 2:if(rough)rough.Set(float(.5+.3*x));break; case 3:if(n%20==3){sculpt.SetTranslate(GfVec3d(x*.02*R,0,0));moves++;}} n++; auto u=steady_clock::now(); while(ms(u)<120){ auto b=v.draw(); if(dist(b,last)>1e-7){seen++;last=b;} std::this_thread::sleep_for(milliseconds(8)); }
   if(ms(t)>next){ double m=helpers(cpu0); printf("ROW soak %.0f s, %ld edits, %ld moves, %ld pictures, here %.0f MB, helpers %.0f MB, together %.0f MB\n",ms(t)/1000,n,moves,seen,mb(),m,mb()+m); fflush(stdout); next+=15000; } } _exit(0); }
 if(getenv("MOVE")){ printf("ROW R %.5f moves %d\n",R,(int)bool(sculpt)); if(getenv("FAR")) R*=20;  drag("move",[&](double x){sculpt.SetTranslate(GfVec3d(x*.02*R,0,0));}); fflush(stdout); _exit(0);} drag("light",[&](double x){light.Set(float(L*(1.2+x)));}); drag("camera",[&](double x){cam(x*.3);}); if(rough) drag("material",[&](double x){rough.Set(float(.5+.3*x));}); drag("move",[&](double x){sculpt.SetTranslate(GfVec3d(x*.02*R,0,0));});
 { std::vector<double> d; for(int i=0;i<6;i++){ auto t=steady_clock::now(); while(ms(t)<700){v.draw();std::this_thread::sleep_for(milliseconds(8));} double o=v.draw()[1]; auto u=steady_clock::now(); light.Set(L*(i%2?1.f:6.f)); double r=1; while(ms(u)<5000){ r=v.draw()[1]/o; if(r>1.12||r<1/1.12)break; std::this_thread::sleep_for(milliseconds(2)); } d.push_back(ms(u)); } std::sort(d.begin(),d.end()); printf("ROW light edit to new picture, 6 times: %.0f to %.0f ms, middle %.0f ms\n",d[0],d[5],(d[2]+d[3])/2); light.Set(L); }
  cam(.01); helpers(cpu0); auto t=steady_clock::now(); double lim=getenv("FIN")?atof(getenv("FIN")):12; v.finish(lim*1000); double m=helpers(cpu1);
 printf("ROW still picture %s %.1f s, CPU use %.1f cores, memory here %.0f MB, helpers %.0f MB, together %.0f MB\n",v.done()?"done":"unfinished after",ms(t)/1000,(cpu1-cpu0)/ms(t)*1000,mb(),m,mb()+m); auto e=v.draw(); printf("ROW values %.5f %.5f %.5f %.5f\n",e[0],e[1],e[2],e[3]); fflush(stdout);
}
