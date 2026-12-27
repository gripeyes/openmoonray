#include <cassert>
#include <vector>
#include <atomic>
#include <memory>
#include <algorithm>
#include <cstring>
#include <cstdio>
#define MNRY_ASSERT assert
#define EXCL_ACCUMULATOR_PROFILE(...)
#define SCOPED_MEM(...)
#define CACHE_LINE_SIZE 64
namespace scene_rdl2 {namespace rdl2 {struct Light{};} namespace alloc {struct Arena {void *items[32768];template<class T>T*allocArray(int n,int){assert(n<=32768);return (T*)items;}};}}
namespace pbr {
struct BundledOcclRay {int mShadowReceiverId,mDataPtrHandle;bool isValid()const{return true;}};
struct Light{scene_rdl2::rdl2::Light* getRdlLight(){return nullptr;}};
struct BundledOcclRayData {Light* mLight;};
}
namespace rt {struct GPURay {int mShadowReceiverId;intptr_t mLightId;};
struct GPUAccelerator {mutable GPURay gpu[32768];mutable pbr::BundledOcclRay in[32768];
GPURay* getGPURaysBufUMA(int)const{return gpu;}
void* getBundledOcclRaysBufUMA(int,unsigned n,size_t)const{assert(n==32768);return in;}
}acc;}
namespace pbr {struct FS{rt::GPUAccelerator*mGPUAccel=&rt::acc;}fs;
struct TLState{FS*mFs=&fs;void*getListItem(int,int){static Light l;static BundledOcclRayData d{&l};return &d;}};}
namespace mcrt_common {struct ThreadLocalState{int mThreadIdx=0,mHandlerStackDepth=0;std::unique_ptr<pbr::TLState>mPbrTls{new pbr::TLState};scene_rdl2::alloc::Arena mArena;};}
namespace pbr {
#include "body.h"
int calls=0,cpu=0,next=0;
void fallback(mcrt_common::ThreadLocalState*t,unsigned n,BundledOcclRay** r,void*){assert(t->mHandlerStackDepth==1);cpu+=n;for(unsigned i=0;i<n;i++)assert(r[i]->mShadowReceiverId==next++);}
bool dispatch(mcrt_common::ThreadLocalState*t,unsigned n,BundledOcclRay*r,const rt::GPURay*g,std::atomic<int>&){assert(r==rt::acc.in);if(++calls%2)return false;for(unsigned i=0;i<n;i++)assert(g[i].mShadowReceiverId==next++);return true;}
}
int main(){using namespace pbr;mcrt_common::ThreadLocalState t;XPUOcclusionRayQueue q(1,32768,&rt::acc,fallback,dispatch,nullptr);
std::vector<BundledOcclRay> r(98317);for(int i=0;i<r.size();i++)r[i].mShadowReceiverId=i;
q.addEntries(&t,17,r.data());q.reset();q.addEntries(&t,32768,r.data());q.addEntries(&t,22,r.data()+32768);q.addEntries(&t,r.size()-32790,r.data()+32790);
assert(q.flush(&t,&t.mArena)==13);assert(q.flush(&t,&t.mArena)==0);assert(next==98317&&calls==3&&cpu==65549&&t.mHandlerStackDepth==0);puts("98317 entries in order, 65549 CPU, 32768 GPU, reset and drain passed");}
