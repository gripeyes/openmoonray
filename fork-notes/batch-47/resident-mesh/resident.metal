#include <metal_stdlib>
using namespace metal;
#include "film.h"
kernel void mega(constant Job& j [[buffer(0)]],device Film* film [[buffer(1)]],raytracing::primitive_acceleration_structure tree [[buffer(8)]],const device packed_float3* points [[buffer(9)]],const device packed_uint3* triangles [[buffer(10)]],uint i [[thread_position_in_grid]]) {
    const Mesh mesh={tree,points,triangles};
    Params p=j.p;
    Film f=p.sampleIndex ? film[i] : Film{};
    for(uint s=0;s<j.count && !f.stopped;s++,p.sampleIndex++) {
        Path ray=cameraRay(p,i);
        for(uint d=0;d<6 && ray.alive;d++) bounce(ray,p,mesh,d);
        f=addSample(f,ray,j.adaptive);
    }
    film[i]=f;
}
// Each pixel owns one path. Only live indices move between queues.
struct Queue { atomic_uint size; uint x,y,z; };
kernel void beginPaths(constant Job& j [[buffer(0)]], device Film* film [[buffer(1)]],
                       device Path* paths [[buffer(2)]], device uint* ids [[buffer(3)]],
                       device Queue& q [[buffer(4)]],uint i [[thread_position_in_grid]]) {
    if(!j.p.sampleIndex) film[i]=Film{};
    if(!film[i].stopped) {
        paths[i]=cameraRay(j.p,i);
        ids[atomic_fetch_add_explicit(&q.size,1,memory_order_relaxed)]=i;
    }
}
kernel void prepare(device Queue& q [[buffer(0)]],device Queue& next [[buffer(1)]]) {
    q.x=max(1u,(atomic_load_explicit(&q.size,memory_order_relaxed)+63u)/64u);
    q.y=1;q.z=1;
    atomic_store_explicit(&next.size,0,memory_order_relaxed);
}
kernel void stepPaths(constant Job& j [[buffer(0)]],device Film* film [[buffer(1)]],
                      device Path* paths [[buffer(2)]],device uint* ids [[buffer(3)]],
                      device Queue& q [[buffer(4)]], device uint* outIds [[buffer(5)]],
                      device Queue& next [[buffer(6)]],raytracing::primitive_acceleration_structure tree [[buffer(8)]],const device packed_float3* points [[buffer(9)]],const device packed_uint3* triangles [[buffer(10)]],uint lane [[thread_position_in_grid]]) {
    if(lane>=atomic_load_explicit(&q.size,memory_order_relaxed)) return;
    uint i=ids[lane];
    Path ray=paths[i];
    bounce(ray,j.p,Mesh{tree,points,triangles},j.depth);
    if(ray.alive && j.depth<5) {
        paths[i]=ray;
        outIds[atomic_fetch_add_explicit(&next.size,1,memory_order_relaxed)]=i;
    } else film[i]=addSample(film[i],ray,j.adaptive);
}
