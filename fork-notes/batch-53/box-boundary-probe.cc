// Numeric snapshot of the scalar boundary callback and Metal interval at 845b915.

#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <limits>
#include <vector>
using std::abs; using std::max; using std::min;
namespace scene_rdl2 { namespace rdl2 { constexpr unsigned ALL_VISIBLE=1, sNumVisibilityTypes=1; } }
struct Vec3f { float x,y,z; Vec3f(float p=0): x(p),y(p),z(p) {} Vec3f(float a,float b,float c): x(a),y(b),z(c) {}
  const float& operator[](int i) const { return i==0?x:i==1?y:z; }
  float& operator[](int i) { return i==0?x:i==1?y:z; }
};
using float3=Vec3f; using uint=unsigned;
struct Box { Vec3f getMinCorner() const { return Vec3f(-1); } Vec3f getMaxCorner() const { return Vec3f(1); } int getP2L() const { return 0; } };
namespace math { Vec3f transformNormal(int,Vec3f v) { return v; } }
struct RTCRay { uint mask; float tnear,tfar; }; struct RTCRayHit { RTCRay ray; };
struct RTCHit { float Ng_x,Ng_y,Ng_z; uint primID,geomID; };
using RTCRayN=RTCRay; using RTCHitN=RTCHit;
struct RTCIntersectFunctionNArguments { uint N; void* rayhit; void* geometryUserPtr; void* context; uint primID,geomID; };
struct RTCFilterFunctionNArguments { int* valid; void* user; void* context; RTCRayN* ray; RTCHitN* hit; uint N; };
std::vector<float> hits;
void rtcInvokeIntersectFilterFromGeometry(const RTCIntersectFunctionNArguments*,const RTCFilterFunctionNArguments* a) { hits.push_back(a->ray->tfar); }
struct Medium { uint visibility=1; float3 halfSize=Vec3f(1); float3 toLocal; };
Vec3f rowsTimes(Vec3f s, Vec3f p, float) { return Vec3f(s.x*p.x,s.y*p.y,s.z*p.z); }
inline bool
collectBoxVolumeBoundaries(const RTCIntersectFunctionNArguments* args, const Box& box,
                          const Vec3f& localOrigin, const Vec3f& localDirection)
{
    using namespace scene_rdl2;
    constexpr unsigned volumeMask = rdl2::ALL_VISIBLE << rdl2::sNumVisibilityTypes;
    // The volume probe in Scene::intersectVolumes uses a scalar ray and
    // deliberately traces beyond the endpoint to classify starting interiors.
    if (args->N != 1) return false;
    auto& ray = reinterpret_cast<RTCRayHit*>(args->rayhit)->ray;
    if (!(ray.mask & volumeMask)) return false;

    const Vec3f pMin = box.getMinCorner();
    const Vec3f pMax = box.getMaxCorner();
    float entry = -std::numeric_limits<float>::infinity();
    float exit = std::numeric_limits<float>::infinity();
    Vec3f entryNormal(0.f), exitNormal(0.f);
    for (int axis = 0; axis < 3; ++axis) {
        const float direction = localDirection[axis];
        if (direction == 0.f) {
            if (localOrigin[axis] <= pMin[axis] || localOrigin[axis] >= pMax[axis]) return true;
            continue;
        }
        const float sign = direction > 0.f ? 1.f : -1.f;
        const float t0 = ((direction > 0.f ? pMin : pMax)[axis] - localOrigin[axis]) / direction;
        const float t1 = ((direction > 0.f ? pMax : pMin)[axis] - localOrigin[axis]) / direction;
        if (t0 > entry) {
            entry = t0;
            entryNormal = Vec3f(0.f);
            entryNormal[axis] = -sign;
        }
        if (t1 < exit) {
            exit = t1;
            exitNormal = Vec3f(0.f);
            exitNormal[axis] = sign;
        }
    }
    if (!(exit > entry)) return true;

    const auto report = [&](float t, const Vec3f& localNormal) {
        if (t < ray.tnear || t > ray.tfar) return;
        RTCRay candidateRay = ray;
        candidateRay.tfar = t;
        RTCHit candidateHit{};
        const Vec3f normal = math::transformNormal(box.getP2L(), localNormal);
        candidateHit.Ng_x = normal.x;
        candidateHit.Ng_y = normal.y;
        candidateHit.Ng_z = normal.z;
        candidateHit.primID = args->primID;
        candidateHit.geomID = args->geomID;
        int valid = -1;
        const RTCFilterFunctionNArguments filterArgs{
            &valid, args->geometryUserPtr, args->context,
            reinterpret_cast<RTCRayN*>(&candidateRay), reinterpret_cast<RTCHitN*>(&candidateHit), 1
        };
        rtcInvokeIntersectFilterFromGeometry(args, &filterArgs);
    };
    report(entry, entryNormal);
    report(exit, exitNormal);
    return true;
}

inline bool mediumInterval(const Medium& m, float3 origin, float3 dir, uint mask,
                           float& begin, float& end)
{
    if (!(m.visibility & mask)) return false;
    const float3 p = rowsTimes(m.toLocal, origin, 1.f);
    const float3 d = rowsTimes(m.toLocal, dir, 0.f);
    const float3 extent(m.halfSize);
    for (uint i = 0; i != 3; ++i) {
        if (d[i] == 0.f) {
            if (abs(p[i]) >= extent[i]) return false;
        } else {
            const float a = (-extent[i] - p[i]) / d[i], b = (extent[i] - p[i]) / d[i];
            begin = max(begin, min(a, b));
            end = min(end, max(a, b));
        }
    }
    return end - begin > 1e-6f;
}


void probe(Vec3f p, Vec3f dir, Vec3f scale, float expectedBegin, float expectedEnd) {
    hits.clear();
    RTCRayHit ray{{2,0,100}};
    RTCIntersectFunctionNArguments args{1,&ray,nullptr,nullptr,0,0};
    assert(collectBoxVolumeBoundaries(&args,Box{},rowsTimes(scale,p,1),rowsTimes(scale,dir,0)));
    float begin=0,end=100; bool result=mediumInterval(Medium{1,Vec3f(1),scale},p,dir,1,begin,end);
    assert(result == (expectedEnd>expectedBegin));
    if (result) {
       assert(begin==expectedBegin && end==expectedEnd);
       assert(hits.size()==(begin==0 ? 1u : 2u));
       assert(hits.back()==end && (begin==0 || hits.front()==begin));
    } else assert(hits.empty());
}
int main() {
    probe({1,0,3},{0,0,-1},{1,1,1},0,0);
    probe({std::nextafter(1.f,0.f),0,3},{0,0,-1},{1,1,1},2,4);
    probe({std::nextafter(1.f,2.f),0,3},{0,0,-1},{1,1,1},0,0);
    probe({0,0,0},{0,0,1},{1,1,1},0,1);
    probe({0,0,3},{0,0,-1},{1,1,.5},1,5);
    std::puts("Five CPU/Metal volume interval probes passed");
}
