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
        auto start=std::chrono::steady_clock::now();
        for (int i=0; i<n; ++i) {
            auto* f=rows[i].v;
            rays[i]={f[0],f[1],f[2],f[3],f[4],f[5],f[6],f[7],f[8],int(f[10])};
        }
        fprintf(stderr,"GATHER %.3f us\n",std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count());
        if (!gpu.intersect(0,n,rays)) abort();
        const auto* out=gpu.getOutputIsectBuf(0);
        FILE* normals=getenv("NORMALS") ? fopen(getenv("NORMALS"),"wb") : nullptr;
        for(int d=0; d<2; ++d) {
            int tested=0,hits=0,miss=0,dist=0,geom=0,prim=0,data=0,uv=0,ng=0,inst=0,ties=0;
            for(int i=0; i<n; ++i) {
                auto* f=rows[i].v;
                if(int(f[9])!=d) continue;
                tested++;
                mcrt_common::Ray ray({f[0],f[1],f[2]},{f[3],f[4],f[5]},f[6],f[7],f[8],d,int(f[10]));
                mEmbreeAccelerator->intersect(ray);
                const auto& h=out[i];
                auto diff=[](float a,float b){return !(fabs(a-b)<=1.e-4f*std::max(1.f,fabsf(b)));};
                if ((ray.geomID==-1)!=(h.mEmbreeGeomID==~0u)) {++miss; continue;}
                dist+=diff(h.mTFar,ray.tfar);
                if(ray.geomID==-1) continue;
                ++hits;
                const bool edge=std::min({ray.u,ray.v,1-ray.u,1-ray.v})<1.e-5f;
                if(edge && ray.primID!=h.mPrimID && ray.geomID==h.mEmbreeGeomID && !diff(h.mTFar,ray.tfar)) {
                    ties++;
                    continue;
                }
                geom+=ray.geomID!=h.mEmbreeGeomID;
                prim+=ray.primID!=h.mPrimID;
                data+=reinterpret_cast<intptr_t>(ray.ext.userData)!=h.mEmbreeUserData;
                if(diff(ray.u,h.mU)||diff(ray.v,h.mV)) {
                    ++uv;
                    if(uv<5) fprintf(stderr,"UV %d du %.8g dv %.8g cosine %.8g\n",i,
                        h.mU-ray.u,h.mV-ray.v, fabs(dot(ray.Ng,ray.dir))/length(ray.Ng));
                }
                ng+=diff(ray.Ng.x,h.mNgX)||diff(ray.Ng.y,h.mNgY)||diff(ray.Ng.z,h.mNgZ);
                bool bad=h.mInstance0IdOrLight||h.mInstance1Id||h.mInstance2Id||h.mInstance3Id;
                for(int r=0;r<4;++r) for(int c=0;c<3;++c) bad|=h.mL2R[r][c]!=float(r==c);
                inst+=bad;
                if(normals) fwrite(&h.mNgX,sizeof(float),3,normals);
            }
            fprintf(stderr,"FIELD depth %d tested %d bothHit %d miss %d distance %d geom %d prim %d data %d uv %d ng %d instance %d edgeCandidates %d\n",
                    d,tested,hits,miss,dist,geom,prim,data,uv,ng,inst,ties);
        }
        if(normals) fclose(normals);
        mGPUAccelerator.reset();
        return;
    }
