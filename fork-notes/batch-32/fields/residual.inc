                if(!(ids||ud||bad||xf||dp||dt)) {
                    using V=scene_rdl2::math::Vec3f;
                    auto residual=[&](V p,float t){
                        if(top) p=transformPoint(l,p);
                        double sum=0;
                        float extent=0;
                        for(int k=0;k<3;k++){
                            double delta=double(p[k])-double(f[k])-double(t)*double(f[k+3]);
                            sum+=delta*delta;
                            extent=std::max({extent,fabsf(p[k]),fabsf(f[k]),fabsf(t*f[k+3])});
                        }
                        float ulp=std::nextafter(extent,INFINITY)-extent;
                        return std::sqrt(sum) <= 8.0*ulp;
                    };
                    if(auto mesh=dynamic_cast<const geom::internal::Mesh*>(user->mPrimitive); mesh && !dn && duv) {
                        geom::internal::Mesh::TessellatedMesh tess;
                        mesh->getTessellatedMesh(tess);
                        bool quad=tess.mIndexBufferType==geom::internal::MeshIndexType::QUAD;
                        auto idx=reinterpret_cast<const unsigned*>(tess.mIndexBufferDesc.mData)+(quad?4:3)*ray.primID;
                        auto vertex=[&](int k){
                            auto get=[&](int step){
                                auto& desc=tess.mVertexBufferDesc[step];
                                auto xyz=reinterpret_cast<const float*>(reinterpret_cast<const char*>(desc.mData)+
                                             desc.mOffset+desc.mStride*idx[k]);
                                return V(xyz[0],xyz[1],xyz[2]);
                            };
                            V p=get(0);
                            if(tess.mVertexBufferDesc.size()==2) p+=(get(1)-p)*f[8];
                            return p;
                        };
                        auto surface=[&](float u,float v){
                            if(quad && u+v>1.f) return vertex(2)+(1.f-u)*(vertex(3)-vertex(2))+(1.f-v)*(vertex(1)-vertex(2));
                            return vertex(0)+u*(vertex(1)-vertex(0))+v*(vertex(quad?3:2)-vertex(0));
                        };
                        precision=fabs(ray.u-h.mU)<=.001 && fabs(ray.v-h.mV)<=.001 &&
                            residual(surface(ray.u,ray.v),ray.tfar) && residual(surface(h.mU,h.mV),h.mTFar);
                    }
                    if(auto pts=dynamic_cast<const geom::internal::Points*>(user->mPrimitive); pts && dn && !duv){
                        const auto& buf=pts->getVertexBuffer();
                        V p=buf(ray.primID,0);
                        if(pts->getMotionSamplesCount()==2) p+=(buf(ray.primID,1)-p)*f[8];
                        float r=pts->getRadiusBuffer()[ray.primID];
                        V cpu(ray.Ng.x,ray.Ng.y,ray.Ng.z), metal(h.mNgX,h.mNgY,h.mNgZ);
                        precision=length(cpu-metal)<=.001f && residual(p+r*cpu,ray.tfar) && residual(p+r*metal,h.mTFar);
                    }
                }
