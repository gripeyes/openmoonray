// Extract the XPURayQueue class into regular.h and include the branch GPURay.h.
#include <atomic>
#include <cassert>
#include <cstdio>
#include <cstring>
#include <memory>
#include <vector>
#include "GPURay.h"
#define MNRY_ASSERT assert
#define EXCL_ACCUMULATOR_PROFILE(...)
#define SCOPED_MEM(...)
#define CACHE_LINE_SIZE 64
#define VLEN 4
namespace scene_rdl2 {
namespace util {
template<class T> T* alignedMallocArray(unsigned n, int) { return new T[n]; }
template<class T> void alignedFree(T* ptr) { delete[] ptr; }
}
namespace alloc {
struct Arena {
    void* slots[32768];
    template<class T> T* allocArray(unsigned n) { assert(n<=32768); return (T*)slots; }
};
}
}
namespace moonray {
namespace rt {
struct GPUAccelerator {
    GPURegularRay rays[16384];
    GPURegularRay* regularRayBuffer(unsigned,unsigned n) { return n<=16384 ? rays : nullptr; }
} device;
}
namespace pbr {
struct FrameState { rt::GPUAccelerator* mGPUAccel=&rt::device; bool mSimulationMode=false; } fs;
struct TLState { FrameState* mFs=&fs; };
struct RayState {
    struct {
        struct {float x,y,z;} org,dir;
        float tnear,tfar,time;
        int mask;
        struct {int materialID=-1;} ext;
    } mRay;
};
}
namespace mcrt_common {
struct ThreadLocalState {
    int mThreadIdx=0,mHandlerStackDepth=0;
    std::unique_ptr<pbr::TLState> mPbrTls{new pbr::TLState};
    scene_rdl2::alloc::Arena mArena;
};
}
namespace pbr {
#include "regular.h"
using TLS=mcrt_common::ThreadLocalState;
int calls=0,next=0,cpu=0;
void fallback(TLS* t,unsigned n,RayState** r,void* data){
    assert(t->mHandlerStackDepth==1 && data==&cpu);
    for(unsigned i=0;i<n;i++) assert(r[i]->mRay.mask==next++);
    cpu+=n;
}
bool dispatch(TLS* t,unsigned n,RayState** r,const rt::GPURegularRay* g,std::atomic<int>&){
    assert(t->mHandlerStackDepth==1);
    for(unsigned i=0;i<n;i++) assert(g[i].mMask==next+int(i) && g[i].mTime==r[i]->mRay.time);
    if(++calls==1) return false;
    next+=n;
    return true;
}
}
}
int main(){
    using namespace moonray::pbr;
    TLS t;
    XPURayQueue q(1,16384,fallback,dispatch,&cpu);
    std::vector<RayState> rays(98317);
    std::vector<RayState*> ptr;
    for(int i=0;i<rays.size();i++){
        auto& ray=rays[i].mRay;
        ray.mask=i;
        ray.time=i/100000.f;
        ptr.push_back(&rays[i]);
    }
    auto add=[&](int count){q.addEntries(&t,count,ptr.data()+next,&t.mArena);};
    add(127); q.reset();
    add(16384); add(16384);
    fs.mSimulationMode=true; add(16384); fs.mSimulationMode=false;
    rays[next+20].mRay.ext.materialID=42; add(16384);
    add(32768); add(13);
    assert(q.flush(&t,&t.mArena)==13);
    assert(next==98317 && cpu==81933 && calls==2 && !t.mHandlerStackDepth);
    puts("98317 regular rays delivered once, including 81933 via CPU");
}
