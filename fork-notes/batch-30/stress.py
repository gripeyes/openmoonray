from pathlib import Path
import os
r=Path(os.environ['B'])/'testsrc'
p=r/'GeometryManager.cc';s=p.read_text();i=s.index('    mOptions.stats.logString("GPU setup finished.')
s=s[:i]+'''    if (getenv("STRESS")) {
        for(int i=0;i<4;i++) {
            double t=CACurrentMediaTime();
            if(!mGPUAccelerator->refresh(allowUnsupportedFeatures,numCPUThreads,layer,geometrySets,&g2s,warningMsgs,&errorMsg) || !errorMsg.empty()) abort();
            fprintf(stderr, "UPDATE %d %.3f ms\\n", i,1000*(CACurrentMediaTime()-t));
        }
    }
'''+s[i:];s='#include <chrono>\n'+s.replace('CACurrentMediaTime()', 'std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count()');p.write_text(s)
p=r/'gpu/GPUAccelerator.cc';s=p.read_text().replace('if (!ok) abort(); const unsigned char* o =','''if (!ok) fprintf(stderr,"PENDING %u\\n",numRays); else fprintf(stderr,"SPLIT %u %u\\n",numRays,mImpl->cpuRayCount(queueIdx));
    unsigned char* o =''').replace('gCalls++; gN += numRays;', 'if(ok){gCalls++; gN += numRays;}').replace('if (h != bool(o[i]))','if(!ok) o[i]=h; else if (h != bool(o[i]))');p.write_text(s)
