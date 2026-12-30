// Run from lib/rendering, as documented in README.md.
#import <Metal/Metal.h>
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
static std::string source(const char* name, const char* begin = "", const char* end = "")
{
    std::ifstream in(name);
    assert(in.good());
    std::ostringstream s;
    s << in.rdbuf();
    std::string all = s.str();
    auto i = all.find(begin), j = *end ? all.find(end, i) : all.size();
    assert(i != std::string::npos && j != std::string::npos);
    return all.substr(i, j - i);
}
int main() { @autoreleasepool {
    std::string src = "#include <metal_stdlib>\n#include <metal_pack>\nusing namespace metal;\n";
    src += source("pbr/light/SphericalDisk.hh");
    src += source("pbr/light/SphericalRectangle.hh");
    src += R"(
namespace moonray { namespace native {
enum { LIGHT_RECT, LIGHT_DISK, LIGHT_SPOT, LIGHT_SPREAD = 32 };
struct Light { float3 x,y,z; float halfWidth,halfHeight; int image; uint type,flags; };
)";
    src += source("rt/gpu/metal/native/NativeMath.h", "inline float3 unpackNormal(", "inline float3 transformPoint(");
    src += source("rt/gpu/metal/native/NativeLight.h", "// Match unpackNormal.", "// The same triangle density");
    src += R"(
}}
using namespace moonray::native;
kernel void test(device Light* fixtures [[buffer(0)]], device float4* data [[buffer(1)]], uint id [[thread_position_in_grid]])
{
    const uint c = id / 4096;
    const float radius = c == 3 ? 2.f : 1.f;
    device Light& a = fixtures[id];
    a.x = float3(1,0,0); a.y = float3(0,1,0); a.z = float3(0,0,1);
    a.halfWidth = a.halfHeight = radius;
    a.type = c == 8 ? LIGHT_SPOT : c % 2;
    a.flags = c == 7 ? LIGHT_SPREAD : 0;
    a.image = c == 6 ? 0 : -1;
    const float3 p = c >= 4 && c <= 5 ? float3(0,0,10) :
        (c == 2 || c == 3) ? float3(.8f, .4f, -.3f) * radius : float3(0,0,1);
    const float3 n = c == 9 ? float3(0.f) : normalize(float3(.2f,.4f,p.z > 0 ? -.8f : .8f));
    const uint code = c == 9 ? kNoLightNormal : packLightNormal(n);
    const float3 stored = lightSamplingNormal(code);
    const float2 rnd = (float2(id % 64, (id / 64) % 64) + .5f) / 64.f;
    float2 q(0.f);
    float pdf = closeLightPdf<true>(a, -p, stored, rnd, float3(0.f), q);
    const float3 d = normalize(float3(q,0) - p);
    const float3 ray = d * (-p.z/d.z);
    float back = closeLightPdf<false>(a, -p, stored, rnd, ray, q);
    data[id] = float4(pdf, back, length(stored - n), (a.type == LIGHT_RECT ? max(abs(q.x),abs(q.y)) : length(q))/radius);
}
)";
    id<MTLDevice> dev = MTLCreateSystemDefaultDevice();
    assert(dev);
    NSError* error = nil;
    id<MTLLibrary> lib = [dev newLibraryWithSource:[NSString stringWithUTF8String:src.c_str()] options:nil error:&error];
    if (!lib) { NSLog(@"%@",error); return 1; }
    id<MTLComputePipelineState> pipe = [dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"test"] error:&error];
    if (!pipe) { NSLog(@"%@",error); return 1; }
    const int count = 10*4096;
    id<MTLBuffer> fixtures = [dev newBufferWithLength:80*count options:MTLResourceStorageModeShared];
    id<MTLBuffer> data = [dev newBufferWithLength:16*count options:MTLResourceStorageModeShared];
    id<MTLCommandQueue> queue = [dev newCommandQueue];
    id<MTLCommandBuffer> cb = [queue commandBuffer];
    id<MTLComputeCommandEncoder> enc = [cb computeCommandEncoder];
    [enc setComputePipelineState:pipe];
    [enc setBuffer:fixtures offset:0 atIndex:0];
    [enc setBuffer:data offset:0 atIndex:1];
    [enc dispatchThreads:MTLSizeMake(count,1,1) threadsPerThreadgroup:MTLSizeMake(64,1,1)];
    [enc endEncoding]; [cb commit]; [cb waitUntilCompleted];
    assert(cb.status == MTLCommandBufferStatusCompleted);
    int failed = 0;
    for (int c = 0; c < 10; ++c) {
        double angle = 0.f, worst = 0.f;
        int bad = 0;
        for (int i = 0; i < 4096; ++i) {
            float* d = (float*)data.contents + 4*(4096*c+i);
            if (!(d[2] <= 1.e-4 && d[3] <= 1.00001f)) ++bad;
            if (c >= 4 && c <= 8) { bad += d[0] != 0 || d[1] != 0; continue; }
            if (!(d[0] > 0 && d[1] > 0 && std::isfinite(d[0]) && std::isfinite(d[1]))) { ++bad; continue; }
            angle += 1./(4096*d[0]);
            worst = std::max(worst,std::abs(double(d[1])/d[0]-1.));
        }
        if (c < 2 || c == 9) bad += std::abs(angle - (c ? 2*M_PI*(1-std::sqrt(.5)) : 2*M_PI/3)) > .002;
        printf("case %d  invalid %d  max rel pdf %.7g  angle %.7g\n", c, bad, worst, angle);
        failed += bad + (worst > .002);
    }
    return failed != 0;
} }
