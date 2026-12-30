// Invoke with the NativeRampColor.metal.h from the candidate renderer topic.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <scene_rdl2/common/math/ColorSpace.h>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

struct Packet { float x, y, z, space; };

int main(int argc, char** argv)
{
    if (argc != 2) return 2;
    @autoreleasepool {
        NSError* error = nil;
        auto path = [NSString stringWithUTF8String:argv[1]];
        auto body = [NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&error];
        if (!body) { NSLog(@"%@",error); return 1; }
        auto source = [NSString stringWithFormat:
            @"#include <metal_stdlib>\nusing namespace metal;\n"
             "constant float kMapEpsilon = 1.1920928955078125e-7f;\n%@\n"
             "kernel void testRamp(device const float4* in [[buffer(0)]], "
             "device float4* out [[buffer(1)]], uint i [[thread_position_in_grid]]) {"
             "out[i] = float4(decodeRampColor(in[i].xyz, int(in[i].w)), 0.f);}", body];
        auto device = MTLCreateSystemDefaultDevice();
        auto library = [device newLibraryWithSource:source options:nil error:&error];
        if (!library) { NSLog(@"%@", error); return 1; }
        auto fn = [library newFunctionWithName:@"testRamp"];
        auto pipeline = [device newComputePipelineStateWithFunction:fn error:&error];
        if (!pipeline) { NSLog(@"%@",error); return 1; }
        std::vector<Packet> values;
        for (int h = -20; h <= 20; ++h)
            for (int s = -10; s <= 20; ++s)
                for (int v = -10; v <= 20; ++v)
                    for (int space = 1; space <= 2; ++space)
                        values.push_back({h/10.1f, s/10.f, v/10.f, float(space)});
        const auto bytes = values.size() * sizeof(Packet);
        auto input = [device newBufferWithBytes:values.data() length:bytes options:MTLResourceStorageModeShared];
        auto output = [device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
        auto queue = [device newCommandQueue];
        auto command = [queue commandBuffer];
        auto encoder = [command computeCommandEncoder];
        if (!input || !output || !encoder) return 1;
        [encoder setComputePipelineState:pipeline];
        [encoder setBuffer:input offset:0 atIndex:0];
        [encoder setBuffer:output offset:0 atIndex:1];
        [encoder dispatchThreads:MTLSizeMake(values.size(), 1, 1)
            threadsPerThreadgroup:MTLSizeMake(pipeline.threadExecutionWidth, 1, 1)];
        [encoder endEncoding];
        [command commit];
        [command waitUntilCompleted];
        if (command.status != MTLCommandBufferStatusCompleted) { NSLog(@"%@",command.error); return 1; }
        auto gpu = static_cast<const Packet*>(output.contents);
        float worst = 0.f, unitWorst = 0.f;
        size_t count = 0, index = 0;
        for (size_t i = 0; i < values.size(); ++i) {
            const auto v = values[i];
            const scene_rdl2::math::Color c(v.x, v.y, v.z);
            const auto ref = v.space == 1.f ? hsvToRgb(c) : hslToRgb(c);
            const auto &p = gpu[i];
            if (!std::isfinite(p.x) || !std::isfinite(p.y) || !std::isfinite(p.z)) return 1;
            const float delta = std::max({std::abs(ref.r-p.x), std::abs(ref.g-p.y), std::abs(ref.b-p.z)});
            if (delta > worst) { worst = delta; index = i; }
            if (delta > 1e-6f) ++count;
            if (v.x >= 0 && v.x <= 1 && v.y >= 0 && v.y <= 1 && v.z >= 0 && v.z <= 1)
                unitWorst = std::max(unitWorst, delta);
        }
        std::printf("%s: %zu HSV/HSL values, max absolute RGB delta %.8g\n",
                    device.name.UTF8String, values.size(), worst);
        const auto v = values[index];
        std::printf("over tolerance %zu, unit range max %.8g, worst input %.8g %.8g %.8g space %.0f\n",
                    count, unitWorst, v.x, v.y, v.z, v.space);
        return worst > 1e-6f;
    }
}
