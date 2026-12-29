#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <dispatch/dispatch.h>

#include <algorithm>
#include <chrono>
#include <cstddef>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <type_traits>
#include <vector>

#include "film.h"

namespace {

constexpr uint maxWidth = 512;
constexpr size_t maxPixels = maxWidth * maxWidth;
constexpr uint pathsPerGroup = 64;
constexpr uint samplesPerCommand = 4;
constexpr uint maxDepth = 6;
constexpr size_t cpuWorkers = 4;

struct WaveQueue {
    uint count;
    MTLDispatchThreadgroupsIndirectArguments grid;
};

static_assert(sizeof(uint) == 4);
static_assert(sizeof(Params) == 36 && sizeof(Job) == 48);
static_assert(sizeof(WaveQueue) == 16 && offsetof(WaveQueue, grid) == 4);
static_assert(std::is_trivially_copyable<Film>::value);
static_assert(sizeof(Film) == 64 && offsetof(Film, mean) == 48);

enum Mode { cpu, mega, wave };

using Clock = std::chrono::steady_clock;

struct Timings {
    double wall = 0;
    double gpu = 0;
    double wait = 0;
    double copy = 0;
    double maxCommand = 0;
};

double milliseconds(Clock::time_point start) {
    return std::chrono::duration<double, std::milli>(Clock::now() - start).count();
}

void printError(const char* operation, NSError* error) {
    const char* message = error.localizedDescription.UTF8String;
    std::fprintf(stderr, "%s: %s\n", operation, message ? message : "unknown error");
}

id<MTLComputePipelineState> loadPipeline(id<MTLDevice> device, id<MTLLibrary> library,
                                        NSString* name) {
    id<MTLFunction> function = [library newFunctionWithName:name];
    if (!function) {
        std::fprintf(stderr, "Missing Metal function %s\n", name.UTF8String);
        return nil;
    }
    NSError* error = nil;
    id<MTLComputePipelineState> pipeline =
        [device newComputePipelineStateWithFunction:function error:&error];
    if (!pipeline) printError(name.UTF8String, error);
    return pipeline;
}

struct MetalState {
    id<MTLCommandQueue> commands;
    id<MTLComputePipelineState> megaPipeline, beginPipeline, preparePipeline, stepPipeline;
    id<MTLBuffer> film, paths, ids[2], queues[2], points, triangles;
    id<MTLAccelerationStructure> tree;

    void useMesh(id<MTLComputeCommandEncoder> encoder) const {
        [encoder setAccelerationStructure:tree atBufferIndex:8];
        [encoder setBuffer:points offset:0 atIndex:9];
        [encoder setBuffer:triangles offset:0 atIndex:10];
    }

    // Builds and compacts the tree. Returns milliseconds.
    double build(const std::vector<float>& p, const std::vector<uint>& t) {
        const auto start = Clock::now();
        id<MTLDevice> device = commands.device;
        points = [device newBufferWithBytes:p.data() length:p.size() * 4 options:MTLResourceStorageModeShared];
        triangles = [device newBufferWithBytes:t.data() length:t.size() * 4 options:MTLResourceStorageModeShared];
        MTLAccelerationStructureTriangleGeometryDescriptor* g = [MTLAccelerationStructureTriangleGeometryDescriptor descriptor];
        g.vertexBuffer = points; g.vertexStride = 12; g.vertexFormat = MTLAttributeFormatFloat3;
        g.indexBuffer = triangles; g.indexType = MTLIndexTypeUInt32; g.triangleCount = t.size() / 3; g.opaque = YES;
        MTLPrimitiveAccelerationStructureDescriptor* d = [MTLPrimitiveAccelerationStructureDescriptor descriptor];
        d.geometryDescriptors = @[g];
        const MTLAccelerationStructureSizes size = [device accelerationStructureSizesWithDescriptor:d];
        id<MTLAccelerationStructure> full = [device newAccelerationStructureWithSize:size.accelerationStructureSize];
        id<MTLBuffer> scratch = [device newBufferWithLength:size.buildScratchBufferSize options:MTLResourceStorageModePrivate];
        id<MTLBuffer> compact = [device newBufferWithLength:4 options:MTLResourceStorageModeShared];
        id<MTLCommandBuffer> command = [commands commandBuffer];
        id<MTLAccelerationStructureCommandEncoder> e = [command accelerationStructureCommandEncoder];
        [e buildAccelerationStructure:full descriptor:d scratchBuffer:scratch scratchBufferOffset:0];
        [e writeCompactedAccelerationStructureSize:full toBuffer:compact offset:0];
        [e endEncoding]; [command commit]; [command waitUntilCompleted];
        if (command.status != MTLCommandBufferStatusCompleted) { printError("Tree build failed", command.error); return -1; }
        tree = [device newAccelerationStructureWithSize:*static_cast<uint*>(compact.contents)];
        command = [commands commandBuffer];
        e = [command accelerationStructureCommandEncoder];
        [e copyAndCompactAccelerationStructure:full toAccelerationStructure:tree];
        [e endEncoding]; [command commit]; [command waitUntilCompleted];
        return milliseconds(start);
    }

    bool initialize(NSString* libraryPath) {
        id<MTLDevice> device = MTLCreateSystemDefaultDevice();
        if (!device) {
            std::fprintf(stderr, "No Metal device found\n");
            return false;
        }
        NSError* error = nil;
        NSURL* url = [NSURL fileURLWithPath:libraryPath];
        id<MTLLibrary> library = [device newLibraryWithURL:url error:&error];
        if (!library) {
            printError(libraryPath.UTF8String, error);
            return false;
        }
        megaPipeline = loadPipeline(device, library, @"mega");
        beginPipeline = loadPipeline(device, library, @"beginPaths");
        preparePipeline = loadPipeline(device, library, @"prepare");
        stepPipeline = loadPipeline(device, library, @"stepPaths");
        if (!megaPipeline || !beginPipeline || !preparePipeline || !stepPipeline) return false;

        std::fprintf(stderr,
                     "device=%s unifiedMemory=%d raytracing=%d maxBufferLength=%llu "
                     "recommendedMaxWorkingSetSize=%llu stepWidth=%lu "
                     "stepMaxThreadsPerGroup=%lu sizeof(Path)=%zu sizeof(Film)=%zu\n",
                     device.name.UTF8String, int(device.hasUnifiedMemory),
                     int(device.supportsRaytracing),
                     static_cast<unsigned long long>(device.maxBufferLength),
                     static_cast<unsigned long long>(device.recommendedMaxWorkingSetSize),
                     static_cast<unsigned long>(stepPipeline.threadExecutionWidth),
                     static_cast<unsigned long>(stepPipeline.maxTotalThreadsPerThreadgroup),
                     sizeof(Path), sizeof(Film));
        if (megaPipeline.maxTotalThreadsPerThreadgroup < pathsPerGroup ||
            beginPipeline.maxTotalThreadsPerThreadgroup < pathsPerGroup ||
            stepPipeline.maxTotalThreadsPerThreadgroup < pathsPerGroup) {
            std::fprintf(stderr, "Metal pipeline cannot dispatch %u threads per group\n",
                         pathsPerGroup);
            return false;
        }

        commands = [device newCommandQueue];
        const MTLResourceOptions shared = MTLResourceStorageModeShared;
        film = [device newBufferWithLength:maxPixels * sizeof(Film) options:shared];
        paths = [device newBufferWithLength:maxPixels * sizeof(Path) options:shared];
        for (size_t i = 0; i < 2; ++i) {
            ids[i] = [device newBufferWithLength:maxPixels * sizeof(uint) options:shared];
            queues[i] = [device newBufferWithLength:sizeof(WaveQueue) options:shared];
        }
        if (!commands || !film || !paths || !ids[0] || !ids[1] || !queues[0] || !queues[1]) {
            std::fprintf(stderr, "Could not allocate Metal rendering resources\n");
            return false;
        }
        return true;
    }

    bool encodeMega(id<MTLCommandBuffer> command, const Job& job, size_t pixels) const {
        id<MTLComputeCommandEncoder> encoder = [command computeCommandEncoder];
        if (!encoder) return false;
        [encoder setComputePipelineState:megaPipeline];
        [encoder setBytes:&job length:sizeof(job) atIndex:0];
        [encoder setBuffer:film offset:0 atIndex:1];
        useMesh(encoder);
        [encoder dispatchThreads:MTLSizeMake(pixels, 1, 1)
           threadsPerThreadgroup:MTLSizeMake(pathsPerGroup, 1, 1)];
        [encoder endEncoding];
        return true;
    }

    bool encodeWaveSample(id<MTLCommandBuffer> command, Job job, size_t pixels) const {
        id<MTLBlitCommandEncoder> clear = [command blitCommandEncoder];
        if (!clear) return false;
        [clear fillBuffer:queues[0] range:NSMakeRange(offsetof(WaveQueue, count), sizeof(uint))
                    value:0];
        [clear endEncoding];

        // Serial dispatch makes each queue write visible before the next dispatch.
        id<MTLComputeCommandEncoder> encoder =
            [command computeCommandEncoderWithDispatchType:MTLDispatchTypeSerial];
        if (!encoder) return false;
        const MTLSize group = MTLSizeMake(pathsPerGroup, 1, 1);
        [encoder setComputePipelineState:beginPipeline];
        [encoder setBytes:&job length:sizeof(job) atIndex:0];
        [encoder setBuffer:film offset:0 atIndex:1];
        [encoder setBuffer:paths offset:0 atIndex:2];
        [encoder setBuffer:ids[0] offset:0 atIndex:3];
        [encoder setBuffer:queues[0] offset:0 atIndex:4];
        [encoder dispatchThreads:MTLSizeMake(pixels, 1, 1) threadsPerThreadgroup:group];

        for (uint depth = 0; depth < maxDepth; ++depth) {
            const uint current = depth % 2;
            const uint next = 1 - current;
            [encoder setComputePipelineState:preparePipeline];
            [encoder setBuffer:queues[current] offset:0 atIndex:0];
            [encoder setBuffer:queues[next] offset:0 atIndex:1];
            [encoder dispatchThreads:MTLSizeMake(1, 1, 1)
               threadsPerThreadgroup:MTLSizeMake(1, 1, 1)];

            [encoder setComputePipelineState:stepPipeline];
            job.depth = depth;
            [encoder setBytes:&job length:sizeof(job) atIndex:0];
            [encoder setBuffer:film offset:0 atIndex:1];
            [encoder setBuffer:paths offset:0 atIndex:2];
            [encoder setBuffer:ids[current] offset:0 atIndex:3];
            [encoder setBuffer:queues[current] offset:0 atIndex:4];
            [encoder setBuffer:ids[next] offset:0 atIndex:5];
            [encoder setBuffer:queues[next] offset:0 atIndex:6];
            useMesh(encoder);
            [encoder dispatchThreadgroupsWithIndirectBuffer:queues[current]
                                      indirectBufferOffset:offsetof(WaveQueue, grid)
                                     threadsPerThreadgroup:group];
        }
        [encoder endEncoding];
        return true;
    }

    bool render(Mode mode, Job job, uint spp, size_t pixels, Film* output,
                Timings& timings) const {
        const auto start = Clock::now();
        for (uint first = 0; first < spp;) {
            @autoreleasepool {
                id<MTLCommandBuffer> command = [commands commandBuffer];
                if (!command) {
                    std::fprintf(stderr, "Could not create Metal command buffer\n");
                    return false;
                }
                const uint count = std::min(samplesPerCommand, spp - first);
                job.p.sampleIndex = first;
                job.count = count;
                bool encoded = true;
                if (mode == mega) {
                    encoded = encodeMega(command, job, pixels);
                } else {
                    job.count = 1;
                    for (uint sample = 0; sample < count && encoded; ++sample) {
                        job.p.sampleIndex = first + sample;
                        encoded = encodeWaveSample(command, job, pixels);
                    }
                }
                if (!encoded) {
                    std::fprintf(stderr, "Could not create Metal command encoder\n");
                    return false;
                }

                [command commit];
                const auto waitStart = Clock::now();
                [command waitUntilCompleted];
                timings.wait += milliseconds(waitStart);
                if (command.status != MTLCommandBufferStatusCompleted) {
                    printError("Metal command buffer failed", command.error);
                    return false;
                }
                const double elapsed = (command.GPUEndTime - command.GPUStartTime) * 1000.0;
                timings.gpu += elapsed;
                timings.maxCommand = std::max(timings.maxCommand, elapsed);
                first += count;
            }
        }
        const auto copyStart = Clock::now();
        std::memcpy(output, film.contents, pixels * sizeof(Film));
        timings.copy = milliseconds(copyStart);
        timings.wall = milliseconds(start);
        return true;
    }
};

void renderCPU(Job job, Mesh mesh, uint spp, size_t pixels, Film* output, Timings& timings) {
    const auto start = Clock::now();
    dispatch_apply(cpuWorkers, dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0),
                   ^(size_t worker) {
        // Distribute rows across workers so the background does not idle a worker.
        Params params = job.p;
        for (size_t y = worker; y < params.height; y += cpuWorkers)
        for (size_t i = y * params.width; i < (y + 1) * params.width; ++i) {
            Film pixel{};
            for (params.sampleIndex = 0; params.sampleIndex < spp && !pixel.stopped;
                 ++params.sampleIndex) {
                Path ray = cameraRay(params, static_cast<uint>(i));
                for (uint depth = 0; depth < maxDepth && ray.alive; ++depth) {
                    bounce(ray, params, mesh, depth);
                }
                pixel = addSample(pixel, ray, job.adaptive);
            }
            output[i] = pixel;
        }
    });
    timings.wall = milliseconds(start);
}

} // namespace

int main(int argc, const char* argv[]) {
    @autoreleasepool {
        if (argc != 3) {
            std::fprintf(stderr, "Usage: %s path/to/resident.metallib mesh.bin\n", argv[0]);
            return 1;
        }
        NSString* libraryPath = argc == 3 ? [NSString stringWithUTF8String:argv[1]]
            : [[NSBundle.mainBundle.executablePath stringByDeletingLastPathComponent]
                stringByAppendingPathComponent:@"resident.metallib"];
        if (!libraryPath) libraryPath = @"resident.metallib";
        MetalState metal{};
        if (!metal.initialize(libraryPath)) return 1;
        std::vector<Film> output(maxPixels);

        std::ifstream in(argv[2], std::ios::binary);
        uint size[2] = {};
        in.read(reinterpret_cast<char*>(size), 8);
        std::vector<float> points(3 * size[0] + 1);  // Embree reads 16 bytes per point
        std::vector<uint> triangles(3 * size[1]);
        in.read(reinterpret_cast<char*>(points.data()), 12ll * size[0]);
        in.read(reinterpret_cast<char*>(triangles.data()), 12ll * size[1]);
        if (!in || !size[1]) { std::fprintf(stderr, "Cannot read %s\n", argv[2]); return 1; }
        const double metalBuild = metal.build(points, triangles);
        if (metalBuild < 0) return 1;
        const auto start = Clock::now();
        RTCDevice embree = rtcNewDevice("threads=4");
        const Mesh mesh = {rtcNewScene(embree), points.data(), triangles.data()};
        RTCGeometry geometry = rtcNewGeometry(embree, RTC_GEOMETRY_TYPE_TRIANGLE);
        rtcSetSharedGeometryBuffer(geometry, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, points.data(), 0, 12, size[0]);
        rtcSetSharedGeometryBuffer(geometry, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, triangles.data(), 0, 12, size[1]);
        rtcCommitGeometry(geometry);
        rtcAttachGeometry(mesh.tree, geometry);
        rtcCommitScene(mesh.tree);
        if (rtcGetDeviceError(embree)) { std::fprintf(stderr, "Embree failed\n"); return 1; }
        std::fprintf(stderr, "triangles=%u metalBuild=%.1f ms metalTree=%.1f MB embreeBuild=%.1f ms\n", size[1],
                     metalBuild, metal.tree.size / 1048576.0, milliseconds(start));

        std::string line;
        size_t lineNumber = 0;
        while (std::getline(std::cin, line)) {
            ++lineNumber;
            std::istringstream input(line);
            input >> std::ws;
            if (input.eof()) continue;

            Job job{};
            int mode = 0;
            uint spp = 0;
            std::string filename;
            if (!(input >> mode >> job.p.scene >> job.p.seed >> job.p.width >> spp
                        >> job.p.brute >> job.adaptive >> job.p.camera >> job.p.roughness
                        >> job.p.scale >> std::quoted(filename)) ||
                mode < cpu || mode > wave || !job.p.width || job.p.width > maxWidth ||
                !spp || filename.empty() || !(input >> std::ws).eof()) {
                std::fprintf(stderr, "Invalid job on input line %zu\n", lineNumber);
                return 1;
            }

            job.p.height = job.p.width;
            const size_t pixels = size_t(job.p.width) * job.p.height;
            Timings timings;
            if (mode == cpu) {
                renderCPU(job, mesh, spp, pixels, output.data(), timings);
            } else if (!metal.render(static_cast<Mode>(mode), job, spp, pixels, output.data(),
                                     timings)) {
                return 1;
            }

            std::ofstream file(filename, std::ios::binary);
            file.write(reinterpret_cast<const char*>(output.data()), pixels * sizeof(Film));
            file.close();
            if (!file) {
                std::fprintf(stderr, "Could not write film %s\n", filename.c_str());
                return 1;
            }
            std::printf("%.6f\t%.6f\t%.6f\t%.6f\t%.6f\n", timings.wall, timings.gpu,
                        timings.wait, timings.copy, timings.maxCommand);
            std::fflush(stdout);
        }
        return std::cin.bad() ? 1 : 0;
    }
}
