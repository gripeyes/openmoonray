import os,shutil,pathlib
b=pathlib.Path(os.environ['B']);dst=b/'probe-src'
shutil.copytree(os.environ['RT'],dst,dirs_exist_ok=True)
def replace(p,a,c):
 p=dst/p;s=p.read_text();assert a in s,a;p.write_text(s.replace(a,c,1 if p.name=="EmbreeAccelerator.cc" else -1))
replace('EmbreeAccelerator.cc','    MNRY_ASSERT(isValidRay(ray));','''    MNRY_ASSERT(isValidRay(ray));
    static const bool capture = getenv("CAPTURE") != nullptr; if (capture) {
        static std::atomic<int> fills[2]{};
        int d = ray.ext.depth!=0;
        if(fills[d].fetch_add(1)<16384){
            static FILE* out=fopen(getenv("CAPTURE"),"wb");
            const float row[]={ray.org.x,ray.org.y,ray.org.z,ray.dir.x,ray.dir.y,ray.dir.z,ray.tnear,ray.tfar,ray.time,float(d),float(ray.mask)};
            fwrite(row,sizeof(row),1,out);
        }
    }''')
replace('gpu/metal/MetalGPUPrograms.metal','result.continue_search = false;', 'result.continue_search = true;')
replace('gpu/metal/MetalGPUPrograms.metal','params.mIsOccludedBuf[idx] = intersection.type != intersection_type::none;', '((device float*)params.mIsOccludedBuf)[idx] = intersection.type != intersection_type::none ? intersection.distance : -1.f;')
replace('gpu/metal/MetalGPUAccelerator.mm','mIsOccludedBuf[i].alloc(mRaysBufSize)', 'mIsOccludedBuf[i].alloc(4*mRaysBufSize)')
replace('GeometryManager.cc','#include <scene_rdl2/render/util/GetEnv.h>', '#include <thread>\n#include <chrono>\n#include <scene_rdl2/render/util/GetEnv.h>')
replace('GeometryManager.cc','    mOptions.stats.logString("GPU setup finished.', '''    if(getenv("REPLAY")){
        using namespace std::chrono;
        struct Row { float v[11]; };
        const int cap=32768;
        auto& gpu=*mGPUAccelerator;
        auto* rows=(Row*)gpu.getBundledOcclRaysBufUMA(0,cap,sizeof(Row));
        auto* ids=gpu.getGPURaysBufUMA(0);
        FILE* file=fopen(getenv("REPLAY"),"rb");int n=fread(rows,sizeof(Row),cap,file);fclose(file);
        if(n<1000)abort();
        std::vector<float> hits(n);
        int primary=0;
        for(int i=0;i<n;++i){ids[i]={};ids[i].mShadowReceiverId=-1;primary+=rows[i].v[9]==0;}
        auto cpu=[&](int k){
            for(int i=n*k/4;i<n*(k+1)/4;++i){
                auto* f=rows[i].v;
                mcrt_common::Ray ray({f[0],f[1],f[2]},{f[3],f[4],f[5]},f[6],f[7],f[8],int(f[9]),int(f[10]));
                mEmbreeAccelerator->intersect(ray);
                hits[i]=ray.geomID==-1?-1.f:ray.tfar;
            }
        };
        auto start=steady_clock::now();
        auto elapsed=[&](){auto t=steady_clock::now();auto v=duration<double,std::micro>(t-start).count();start=t;return v;};
        for(int k=0;k<6;k++){
            elapsed();std::thread t1(cpu,1),t2(cpu,2),t3(cpu,3);cpu(0);t1.join();t2.join();t3.join();
            double us=elapsed();
            if(!gpu.occluded(0,n,ids,rows,sizeof(Row)))abort();
            double gs=elapsed();
            const auto* out=(const float*)gpu.getOutputOcclusionBuf(0);int bad[2]={},diff=0;
            for(int i=0;i<n;++i){bad[int(rows[i].v[9])]+=(out[i]<0)!=(hits[i]<0);diff+=fabs(out[i]-hits[i])>1.e-4f*std::max(1.f,hits[i]);}
            fprintf(stderr,"PROBE %d primary %d total %d cpu_us %.1f gpu_us %.1f disagreement %d %d distance %d\\n",k,primary,n,us,gs,bad[0],bad[1],diff);
        }
        // Never feed the probe's distance output into production occlusion.
        mGPUAccelerator.reset();
        return;
    }
    mOptions.stats.logString("GPU setup finished.''')
