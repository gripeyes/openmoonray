    if (const char* path = getenv("REPLAY")) {
        struct Row { float v[11]; };
        const int cap = 32768;
        auto& gpu = *mGPUAccelerator;
        auto* rows = static_cast<Row*>(gpu.getBundledOcclRaysBufUMA(0, cap, sizeof(Row)));
        FILE* file = fopen(path, "rb");
        if (!file || !rows) abort();
        const int n = fread(rows, sizeof(Row), cap, file);
        fclose(file);
        auto* rays = gpu.regularRayBuffer(0, n);
        if (!rays) {
            fprintf(stderr, "FIELD CPU fallback\n");
            mGPUAccelerator.reset();
            return;
        }
        for (int i=0; i<n; ++i) {
            auto* f=rows[i].v;
            rays[i]={f[0],f[1],f[2],f[3],f[4],f[5],f[6],f[7],f[8],int(f[10])};
        }
        if (!gpu.intersect(0,n,rays)) {
            fprintf(stderr, "FIELD dispatch fallback\n");
            mGPUAccelerator.reset();
            return;
        }
        const auto* out=gpu.getOutputIsectBuf(0);
        for(int d=0; d<2; ++d) {
            int retry=0,tested=0,hits=0,miss=0,dist=0,geom=0,prim=0,data=0,uv=0,ng=0,inst=0,ties=0;
            int xform=0,geometric=0,problems=0,instanced=0,nested=0,invalid=0;
            for(int i=0; i<n; ++i) {
                auto* f=rows[i].v;
                if(int(f[9])!=d) continue;
                tested++;
                mcrt_common::Ray ray({f[0],f[1],f[2]},{f[3],f[4],f[5]},f[6],f[7],f[8],d,int(f[10]));
                mEmbreeAccelerator->intersect(ray);
                const auto& h=out[i];
                if (h.mEmbreeGeomID!=~0u && h.mPrimID==~0u) {
                    ++retry;
                    continue; // already traced the original ray with Embree above
                }
                auto diff=[](float a,float b){return !(fabs(a-b)<=1.e-4f*std::max(1.f,fabsf(b)));};
                if ((ray.geomID==-1)!=(h.mEmbreeGeomID==~0u)) {
                    ++miss;
                    if(miss<4) fprintf(stderr,"MISS %d %d %u %u %g %g\n",i,ray.geomID,ray.primID,h.mPrimID,h.mTFar,ray.tfar);
                    continue;
                }
                const bool dt=diff(h.mTFar,ray.tfar);
                dist+=dt;
                if(ray.geomID==-1) {
                    invalid+=h.mEmbreeUserData||h.mInstance0IdOrLight||h.mInstance1Id||h.mInstance2Id||h.mInstance3Id;
                    continue;
                }
                ++hits;
                const auto* user=static_cast<const geom::internal::BVHUserData*>(ray.ext.userData);
                auto* top=static_cast<const geom::internal::Instance*>(gpu.instanceIdToInstancePtr(h.mInstance0IdOrLight));
                const bool ids=ray.geomID!=(top ? top->getGeomID() : h.mEmbreeGeomID) ||
                    ray.instID!=(top ? top->getGeomID() : ~0u) || user->mPrimitive->mEmbreeGeomID!=h.mEmbreeGeomID;
                const bool ud=reinterpret_cast<intptr_t>(user)!=h.mEmbreeUserData;
                const bool bad=ray.ext.instance0OrLight!=top || ray.ext.instance1!=gpu.instanceIdToInstancePtr(h.mInstance1Id) ||
                    ray.ext.instance2!=gpu.instanceIdToInstancePtr(h.mInstance2Id) || ray.ext.instance3!=gpu.instanceIdToInstancePtr(h.mInstance3Id);
                instanced+=ray.ext.instance0OrLight!=nullptr;
                nested+=ray.ext.instance1!=nullptr;
                bool xf=false;
                const auto& l=ray.ext.l2r;
                for(int r=0;r<4;++r) for(int c=0;c<3;++c) {
                    float v=ray.ext.instance0OrLight ? (r==3 ? l.p[c] : l.l[r][c]) : float(r==c);
                    xf|=diff(h.mL2R[r][c],v);
                }
                geom+=ids; data+=ud; inst+=bad; xform+=xf;
                const bool edge=std::min({ray.u,ray.v,1-ray.u,1-ray.v})<1.e-5f;
                if(edge && ray.primID!=h.mPrimID && !ids && !ud && !dt) { ties++; continue; }
                const bool duv=diff(ray.u,h.mU)||diff(ray.v,h.mV);
                const bool dn=diff(ray.Ng.x,h.mNgX)||diff(ray.Ng.y,h.mNgY)||diff(ray.Ng.z,h.mNgZ);
                const bool dp=ray.primID!=h.mPrimID;
                uv+=duv; ng+=dn; prim+=dp;
                if(!(duv||dn||ids||ud||bad||xf||dp||dt)) continue;
                bool precision=false;
#include "residual.inc"
                if(precision) {++geometric;continue;}
                if(++problems<6) fprintf(stderr,"BAD %d geo %d:%u prim %d:%u uv %g %g vs %g %g ng %g %g %g vs %g %g %g time %g dist %g xf %d ptr %d\n",
                    i,ray.geomID,h.mEmbreeGeomID,ray.primID,h.mPrimID,ray.u,ray.v,h.mU,h.mV,
                    ray.Ng.x,ray.Ng.y,ray.Ng.z,h.mNgX,h.mNgY,h.mNgZ,f[8],h.mTFar-ray.tfar,xf,bad);
            }
            fprintf(stderr,"FIELD depth %d tested %d bothHit %d miss %d distance %d geom %d prim %d data %d uv %d ng %d instance %d matrix %d edgeCandidates %d geometric %d unresolved %d instanced %d nested %d stale %d retry %d\n",
                    d,tested,hits,miss,dist,geom,prim,data,uv,ng,inst,xform,ties,geometric,problems,instanced,nested,invalid,retry);
        }
        mGPUAccelerator.reset();
        return;
    }
