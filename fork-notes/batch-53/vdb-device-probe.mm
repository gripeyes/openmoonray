// SPDX-License-Identifier: Apache-2.0
// Compile with the topic NativeSparseGrid.h and the renderer's OpenVDB dependency.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include "NativeSparseGrid.h"
#include <openvdb/tools/Interpolation.h>
#include <array>
#include <cmath>
#include <cstdio>

struct Query { float x, y, z, mode; };

static NSString* excerpt(NSString* path, NSString* start, NSString* end)
{
    NSError* error = nil;
    NSString* file = [NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&error];
    if (!file) { NSLog(@"%@", error); return nil; }
    NSRange a = [file rangeOfString:start], b = [file rangeOfString:end];
    if (a.location == NSNotFound || b.location == NSNotFound || b.location <= a.location) return nil;
    return [file substringWithRange:NSMakeRange(a.location, b.location - a.location)];
}

int main(int argc, char** argv)
{
    if (argc != 2 && argc != 3) return 2;
    const bool oblique = argc == 3 && std::string(argv[2]) == "oblique";
    const bool frustum = oblique || (argc == 3 && std::string(argv[2]) == "frustum");
    if (argc == 3 && !frustum) return 2;
    @autoreleasepool {
        NSString* dir = [NSString stringWithUTF8String:argv[1]];
        NSString* rows = excerpt([dir stringByAppendingPathComponent:@"NativeLight.h"],
                                 @"inline float3 rowsTimes(", @"inline float3 curveAt(");
        NSString* sampler = excerpt([dir stringByAppendingPathComponent:@"NativeGrid.metal.h"],
                                    @"inline float sparseVoxel(", @"inline float densityRamp(");
        NSString* frustumFile = [dir stringByAppendingPathComponent:@"NativeFrustumGrid.h"];
        NSString* inverse = [NSString stringWithContentsOfFile:frustumFile
            encoding:NSUTF8StringEncoding error:nil];
        if (!rows || !sampler || !inverse) return 2;
        sampler = [sampler stringByReplacingOccurrencesOfString:@"#include \"NativeFrustumGrid.h\""
                                                     withString:inverse];
        NSString* source = [NSString stringWithFormat:
            @"#include <metal_stdlib>\nusing namespace metal;\n%@\n%@\n"
             "kernel void sampleGrid(const device float* grid [[buffer(0)]],"
             " const device float4* q [[buffer(1)]], device float* out [[buffer(2)]],"
             " uint i [[thread_position_in_grid]]) {out[i]=grid[12]<0.f?sparseFrustumSample(grid,q[i].xyz,uint(q[i].w)):sparseSample(grid,q[i].xyz,uint(q[i].w));}",
             rows, sampler];
        auto device = MTLCreateSystemDefaultDevice();
        NSError* error = nil;
        auto lib = [device newLibraryWithSource:source options:nil error:&error];
        if (!lib) { NSLog(@"%@", error); return 1; }
        auto pipe = [device newComputePipelineStateWithFunction:[lib newFunctionWithName:@"sampleGrid"] error:&error];
        if (!pipe) { NSLog(@"%@", error); return 1; }
        openvdb::initialize();
        auto grid = openvdb::FloatGrid::create(-.4f);
        auto xf = frustum ? openvdb::math::Transform::createFrustumTransform(
            openvdb::BBoxd(openvdb::Vec3d(-12),openvdb::Vec3d(20)),
            oblique ? .7245 : .65, oblique ? 3.83 : 5., oblique ? .237 : .25)
            : openvdb::math::Transform::createLinearTransform(.25);
        if (oblique) xf->postRotate(.382,openvdb::math::Y_AXIS);
        xf->postTranslate(oblique ? openvdb::Vec3d(12.137,-53.98,.517) : openvdb::Vec3d(2,-1,.5));
        grid->setTransform(xf);
        auto& tree = grid->tree();
        tree.addTile(1, openvdb::Coord(8,0,0), .675f, true);
        for (int x = -6; x <= 5; ++x)
            for (int y = -4; y <= 3; ++y)
                for (int z = -3; z <= 3; ++z) {
                    const openvdb::Coord key(x,y,z);
                    const float value = .01f * float(7*x + 5*y - 3*z);
                    if ((x+y+z)%3) tree.setValueOn(key, value);
                    else tree.setValueOff(key, value);
                }
        std::vector<float> packed, refs;
        std::vector<Query> queries;
        if (!moonray::rndr::sparse::pack(*grid, packed, [](float value) { return value; }, true)) return 1;
        if (frustum != (packed[12] < 0.f)) return 3;
        for (int x=-17; x<=34; ++x)
            for (int y=-12; y<=19; ++y)
                for (int z=-8; z<=18; ++z) {
                    const openvdb::Vec3d requested(x*.5,y*.5,z*.5);
                    const openvdb::Vec3s world(grid->indexToWorld(requested));
                    // Match the precise world position that the device actually receives.
                    const auto index = grid->worldToIndex(openvdb::Vec3d(world));
                    for (int mode=0; mode<3; ++mode) {
                        queries.push_back({float(world.x()),float(world.y()),float(world.z()),float(mode)});
                        using namespace openvdb::tools;
                        refs.push_back(mode==0 ? PointSampler::sample(tree,index) :
                                       mode==1 ? BoxSampler::sample(tree,index) : QuadraticSampler::sample(tree,index));
                    }
                }
        auto data = [device newBufferWithBytes:packed.data() length:packed.size()*sizeof(float)
                                      options:MTLResourceStorageModeShared];
        auto input = [device newBufferWithBytes:queries.data() length:queries.size()*sizeof(Query)
                                       options:MTLResourceStorageModeShared];
        auto output = [device newBufferWithLength:refs.size()*sizeof(float) options:MTLResourceStorageModeShared];
        auto queue = [device newCommandQueue];
        auto command = [queue commandBuffer];
        auto encoder = [command computeCommandEncoder];
        if (!data || !input || !output || !encoder) return 1;
        [encoder setComputePipelineState:pipe];
        [encoder setBuffer:data offset:0 atIndex:0];
        [encoder setBuffer:input offset:0 atIndex:1];
        [encoder setBuffer:output offset:0 atIndex:2];
        [encoder dispatchThreads:MTLSizeMake(refs.size(),1,1)
             threadsPerThreadgroup:MTLSizeMake(pipe.threadExecutionWidth,1,1)];
        [encoder endEncoding];
        [command commit];
        [command waitUntilCompleted];
        if (command.status != MTLCommandBufferStatusCompleted) { NSLog(@"%@",command.error); return 1; }
        auto values = static_cast<const float*>(output.contents);
        std::array<float,3> worst{};
        std::array<unsigned,3> over{};
        for (size_t i=0; i<refs.size(); ++i) {
            if (!std::isfinite(values[i])) return 1;
            const float delta = std::abs(refs[i]-values[i]);
            worst[i%3] = std::max(worst[i%3], delta);
            if (delta > 1e-6f) ++over[i%3];
        }
        std::printf("%s: %zu lookups, maximum absolute errors point %.8g, box %.8g, quadratic %.8g\n",
                    device.name.UTF8String, refs.size(), worst[0], worst[1], worst[2]);
        std::printf("over 1e-6: %u / %u / %u\n",over[0],over[1],over[2]);
        return *std::max_element(worst.begin(),worst.end()) > 1e-6f;
    }
}
