static MetalGPUPrimitiveGroup* replayGroup;
void dumpSurface(int index,const GPURayIsect& h,const mcrt_common::Ray& ref,const float* f)
{
    fprintf(stderr,"SURFACE %d %u %u",index,h.mEmbreeGeomID,h.mPrimID);
    for(int k=0;k<6;k++) fprintf(stderr," %.9g",f[k]);
    fprintf(stderr," %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g",
            ref.tfar,ref.u,ref.v,ref.Ng.x,ref.Ng.y,ref.Ng.z,h.mTFar,h.mU,h.mV,h.mNgX,h.mNgY,h.mNgZ);
    for(auto* mesh:replayGroup->mTriMeshes) if(mesh->mUserData==h.mEmbreeUserData){
        int tri=mesh->mQuad ? 2*h.mPrimID+int(h.mU+h.mV>1) : h.mPrimID;
        fprintf(stderr," %s",mesh->mQuad && (tri&1) ? "second":"first");
        for(int k=0;k<3;++k){
            const auto v=mesh->mVertices.cpu_ptr()[mesh->mIndices.cpu_ptr()[3*tri+k]];
            fprintf(stderr," %.9g %.9g %.9g",v.x,v.y,v.z);
        }
    }
    for(auto* p:replayGroup->mCustomPrimitives) if(p->mUserData==h.mEmbreeUserData){
        auto v=dynamic_cast<MetalGPUPoints*>(p)->mPoints.cpu_ptr()[h.mPrimID];
        fprintf(stderr," sphere %.9g %.9g %.9g %.9g",v.x,v.y,v.z,v.w);
    }
    fprintf(stderr,"\n");
}
