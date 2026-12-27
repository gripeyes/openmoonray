# tim.py <src> <dst>: scratch copy that times each GPU batch: thread waiting time, GPU busy time (union), queueing
import sys,shutil
s,d=sys.argv[1:];shutil.rmtree(d,ignore_errors=True);shutil.copytree(s,d)
p=d+'/gpu/metal/MetalGPUAccelerator.mm';t=open(p).read()
t=t.replace('MetalGPUAccelerator::~MetalGPUAccelerator()\n{','''#include <mutex>
static std::mutex gM; static std::vector<std::array<double,4>> gT; static double gWait=0;
MetalGPUAccelerator::~MetalGPUAccelerator()
{
    { std::vector<std::pair<double,double>> v; double sum=0,q=0,n=0; for (auto& a:gT){v.push_back({a[1],a[2]});sum+=a[2]-a[1];q+=a[1]-a[0];n+=a[3];} std::sort(v.begin(),v.end()); double busy=0,e=0; for(auto& x:v){double b=std::max(x.first,e);if(x.second>b){busy+=x.second-b;e=x.second;}}
      printf("TIME batches %zu rays %.0f  gpu busy %.3fs  sum of batch gpu time %.3fs  thread wait %.3fs  mean queueing %.2fms  span %.3fs  Mrays/s busy %.1f\\n", v.size(), n, busy, sum, gWait, v.empty()?0:1e3*q/v.size(), v.empty()?0:e-v[0].first, n/busy/1e6); }''',1)
t=t.replace('    // Now block until the GPU is done\n    [commandBuffer waitUntilCompleted];','    double w0=CACurrentMediaTime();\n    [commandBuffer waitUntilCompleted];\n    { double w1=CACurrentMediaTime(); std::lock_guard<std::mutex> l(gM); gWait+=w1-w0; gT.push_back({w0,commandBuffer.GPUStartTime,commandBuffer.GPUEndTime,double(numRays)}); }',1)
t='#include <QuartzCore/QuartzCore.h>\n#include <array>\n'+t;assert t.count('gT.push_back')==1
open(p,'w').write(t)
