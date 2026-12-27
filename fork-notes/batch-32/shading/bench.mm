#import <Metal/Metal.h>
#include "shade.h"
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <random>
#include <vector>
using Clock=std::chrono::steady_clock;
double us(Clock::time_point a,Clock::time_point b){
    return std::chrono::duration<double,std::micro>(b-a).count();
}
using Input=std::array<float,8>;
using Output=std::array<float,6>;
int main(){ @autoreleasepool {
    auto dev=MTLCreateSystemDefaultDevice();
    auto queue=[dev newCommandQueue];
    auto lib=[dev newLibraryWithURL:[NSURL fileURLWithPath:@"shade.metallib"] error:nil];
    if(!lib) return 1;
    auto pipe=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"shade"] error:nil];
    constexpr int cap=262144;
    auto in=[dev newBufferWithLength:cap*sizeof(Input) options:MTLResourceStorageModeShared];
    auto out=[dev newBufferWithLength:cap*sizeof(Output) options:MTLResourceStorageModeShared];
    if(!in || !out || !pipe || !queue) return 2;
    auto* x=(float*)in.contents;
    auto* y=(float*)out.contents;
    std::vector<Input> hits,src(cap);
    FILE* file=fopen("mesh.normals","rb");
    if(!file) return 3;
    Input v{};
    while(fread(v.data(),sizeof(float),3,file)==3){
        float s=std::hypot(v[0],v[1],v[2]);
        if(s>0){for(int k=0;k<3;k++) v[k]/=s; hits.push_back(v);}
    }
    fclose(file);
    if(hits.empty()) return 4;
    std::mt19937 rng(3201);
    for(int i=0;i<cap;i++){
        src[i]=hits[i%hits.size()];
        for(int k=3;k<8;k++) src[i][k]=(rng()>>9)*(1.f/8388608.f);
    }
    std::vector<Output> cpu(cap),gpu(cap);
    puts("n run backend gather_us encode_us wait_us kernel_us scatter_us total_us");
    for(int n=4096;n<=cap;n*=2){
        for(int rep=-1;rep<5;rep++){
            for(int pass=0;pass<2;pass++) @autoreleasepool {
                bool metal=(rep+pass+2)%2;
                auto& dst=metal?gpu:cpu;
                auto t0=Clock::now();
                for(int i=0;i<n;i++) for(int k=0;k<8;k++) x[k*n+i]=src[i][k];
                auto t1=Clock::now(),t2=t1;
                double kernel=0;
                if(metal){
                    auto cb=[queue commandBuffer];
                    auto enc=[cb computeCommandEncoder];
                    if(!enc) return 5;
                    [enc setComputePipelineState:pipe];
                    [enc setBuffer:in offset:0 atIndex:0];
                    [enc setBuffer:out offset:0 atIndex:1];
                    [enc setBytes:&n length:sizeof(n) atIndex:2];
                    [enc dispatchThreads:MTLSizeMake(n,1,1) threadsPerThreadgroup:MTLSizeMake(128,1,1)];
                    [enc endEncoding];
                    [cb commit];
                    t2=Clock::now();
                    [cb waitUntilCompleted];
                    if(cb.status!=MTLCommandBufferStatusCompleted) return 6;
                    kernel=(cb.GPUEndTime-cb.GPUStartTime)*1.e6;
                }else{
                    dispatch_apply(4,DISPATCH_APPLY_AUTO,^(size_t j){ispc::shade(x,y,n,j*n/4,(j+1)*n/4);});
                }
                auto t3=Clock::now();
                for(int i=0;i<n;i++) for(int k=0;k<6;k++) dst[i][k]=y[k*n+i];
                auto t4=Clock::now();
                if(rep>=0) printf("%d %d %s %.2f %.2f %.2f %.2f %.2f %.2f\n",n,rep,metal?"Metal":"ISPC",
                    us(t0,t1),us(t1,t2),metal?us(t2,t3):0.,metal?kernel:us(t1,t3),us(t3,t4),us(t0,t4));
            }
            Output worst{};
            int bad=0;
            for(int i=0;i<n;i++) for(int k=0;k<6;k++){
                float d=fabsf(cpu[i][k]-gpu[i][k]);
                worst[k]=std::max(worst[k],d);
                bad+=!(d<=1.e-5f);
            }
            if(rep==4 || bad){
                fprintf(stderr,"%d %d",n,bad);
                for(float d:worst) fprintf(stderr," %.8g",d);
                fprintf(stderr,"\n");
            }
            if(bad) return 7;
        }
    }
}}
