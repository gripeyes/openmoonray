#include <pxr/base/gf/frustum.h>
#include <pxr/usdImaging/usdImagingGL/engine.h>
#include <pxr/imaging/hd/renderBuffer.h>
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/usd/attribute.h>
#include <pxr/usd/usd/prim.h>
#include <pxr/usd/usd/relationship.h>
#include <chrono>
#include <thread>
#include <cstdio>
#include <functional>
PXR_NAMESPACE_USING_DIRECTIVE
using namespace std::chrono;
int main(){
 auto s=UsdStage::Open(getenv("S")?getenv("S"):"t.usda"); if(!s)return 2; s->SetEditTarget(s->GetSessionLayer());
 TfToken id("HdMoonrayRendererPlugin"),c("color");
 UsdImagingGLEngine e(HdDriver(),id,false);
 if(e.GetCurrentRendererId()!=id||!e.SetRendererAov(c))return 3;
 const int W=192,H=48; e.SetEnablePresentation(false);e.SetRenderViewport(GfVec4d(0,0,W,H));e.SetRenderBufferSize(GfVec2i(W,H));
 UsdImagingGLRenderParams p; e.PrepareBatch(s->GetPseudoRoot(),p);
 GfFrustum f; f.SetPerspective(12.2,W/double(H),.1,100); f.SetPosition(GfVec3d(0,0,11)); e.SetCameraState(f.ComputeViewMatrix(),f.ComputeProjectionMatrix());
 auto A=[&](const char*m,const char*n){return s->GetPrimAtPath(SdfPath(std::string("/mat/")+m+"/"+m)).GetAttribute(TfToken(std::string("inputs:")+n));};
 auto bind=[&]{return s->GetPrimAtPath(SdfPath("/b3")).GetRelationship(TfToken("material:binding"));};
 std::pair<const char*,std::function<void()>> E[]={
  {"start",[]{}},
  {"fibers 0",[&]{A("m1","walk_fibers").Set(0.f);}},
  {"fibers 0.9",[&]{A("m1","walk_fibers").Set(.9f);}},
  {"direction z",[&]{A("m1","walk_fiber_direction").Set(GfVec3f(0,0,1));}},
  {"direction x",[&]{A("m1","walk_fiber_direction").Set(GfVec3f(1,0,0));}},
  {"accurate off",[&]{A("m3","layer_walk").Set(0);}},
  {"accurate on",[&]{A("m3","layer_walk").Set(1);}},
  {"grains",[&]{A("m3","layer_1_particles").Set(TfToken("Grains"));}},
  {"flakes",[&]{A("m3","layer_1_particles").Set(TfToken("Flakes"));}},
  {"layers off",[&]{A("m3","physical_layers").Set(0);}},
  {"layers on",[&]{A("m3","physical_layers").Set(1);}},
  {"material off",[&]{bind().SetTargets({});}},
  {"material on",[&]{bind().SetTargets({SdfPath("/mat/m3")});}},
  {"clear edits",[&]{s->GetSessionLayer()->Clear();}},
 };
 for(auto&x:E){
  auto t=steady_clock::now(); x.second(); double v[4]; int renders=0;
  for(;;){
   e.Render(s->GetPseudoRoot(),p); ++renders; auto r=e.GetAovRenderBuffer(c); if(r) r->Resolve(); double ms=duration<double,std::milli>(steady_clock::now()-t).count();
   if(ms>9000||(ms>900&&e.IsConverged())){
    std::fill_n(v,4,0.); static int once=0; if(!once++) printf("info fmt %d size %d %d mapped %d type %s\n",r?(int)r->GetFormat():-9,r?(int)r->GetWidth():0,r?(int)r->GetHeight():0,1,e.GetCurrentRendererId().GetText()); if(r&&(r->GetFormat()==HdFormatFloat32Vec4||r->GetFormat()==HdFormatFloat32Vec3)){int n=r->GetFormat()==HdFormatFloat32Vec4?4:3; auto q=(float*)r->Map(); if(q){for(int j=0;j<W*H;j++) v[(j%W)*4/W]+=(getenv("ALPHA")?q[n*j+n-1]*3:q[n*j]+(getenv("ALPHA")?0:q[n*j+1]+q[n*j+2]))/(W*H/4); r->Unmap();}}
    printf("%-13s %.4f %.4f %.4f %.4f  %.1fs%s\n",x.first,v[0],v[1],v[2],v[3],ms/1000,e.IsConverged()?"":" not converged"); fflush(stdout); break;}
   std::this_thread::sleep_for(milliseconds(8));
  }
 }
}
