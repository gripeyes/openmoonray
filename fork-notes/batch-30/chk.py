# chk.py <rt src> <dst>: scratch copy that checks every GPU occlusion answer against Embree and prints totals
import sys,shutil,os
s,d=sys.argv[1:];shutil.rmtree(d,ignore_errors=True);shutil.copytree(s,d)
p=d+'/gpu/GPUAccelerator.cc';t=open(p).read()
t=t.replace('namespace moonray {\nnamespace rt {\n','#include <moonray/rendering/rt/EmbreeAccelerator.h>\n#include <scene_rdl2/scene/rdl2/VisibilityFlags.h>\n#include <atomic>\nnamespace moonray {\nnamespace rt {\nconst EmbreeAccelerator* gCheck=nullptr; static std::atomic<long> gN(0),gFalseHit(0),gMiss(0),gCalls(0),gShown(0);\n',1)
a='    const bool ok = mImpl->occluded(queueIdx, numRays, rays, bundledOcclRaysUMA, bundledOcclRayStride);\n';t=t.replace('    return mImpl->occluded(', '    const bool ok = mImpl->occluded(');assert a in t
t=t.replace(a,a+'''    if (!ok) abort(); const unsigned char* o = mImpl->getOutputOcclusionBuf(queueIdx); gCalls++; gN += numRays;
    for (uint32_t i = 0; i < numRays; ++i) {
        const char* c = (const char*)bundledOcclRaysUMA + i * bundledOcclRayStride; const float* f = (const float*)c;
        mcrt_common::Ray r; r.org = scene_rdl2::math::Vec3f(f[0],f[1],f[2]); r.dir = scene_rdl2::math::Vec3f(f[3],f[4],f[5]); r.tnear = f[6]; r.tfar = f[7]; r.time = f[8];
        r.mask = scene_rdl2::rdl2::SHADOW; r.geomID = -1; r.ext.instance0OrLight = (void*)rays[i].mLightId; r.ext.volumeInstanceState = 0; r.ext.shadowReceiverId = rays[i].mShadowReceiverId;
        bool h = gCheck->occluded(r); if (h != bool(o[i])) { if (o[i]) gFalseHit++; else gMiss++; if (gShown++ < 6) printf("CHECKRAY gpu %d o %g %g %g d %g %g %g t %g %g time %g rcv %d\\n", o[i], f[0],f[1],f[2],f[3],f[4],f[5],f[6],f[7],f[8], rays[i].mShadowReceiverId); }
    }
    return ok;
''')
t=t.replace('GPUAccelerator::~GPUAccelerator()\n{\n','GPUAccelerator::~GPUAccelerator()\n{\n    printf("CHECK rays %ld calls %ld  gpu hit/cpu free %ld  gpu free/cpu hit %ld\\n", gN.load(), gCalls.load(), gFalseHit.load(), gMiss.load());\n',1)
open(p,'w').write(t)
p=d+'/GeometryManager.cc';t=open(p).read()
t=t.replace('void GeometryManager::updateGPUAccelerator(','extern const EmbreeAccelerator* gCheck;\nvoid GeometryManager::updateGPUAccelerator(',1).replace('    mGPUAccelerator.reset();\n\n    scene_rdl2::rdl2::SceneContext::GeometrySetVector','    mGPUAccelerator.reset(); gCheck = getEmbreeAccelerator();\n\n    scene_rdl2::rdl2::SceneContext::GeometrySetVector',1);t=t.replace('    bool reused = false;', '    gCheck = getEmbreeAccelerator(); bool reused = false;')
open(p,'w').write(t)
