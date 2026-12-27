"""Generate the Apple queue test in a supplied empty scratch directory."""
from pathlib import Path
import sys

out = Path(sys.argv[1])
src = Path("moonray/moonray/lib/rendering/pbr/core/XPUOcclusionRayQueue.h").read_text()
body = src[src.index("class XPUOcclusionRayQueue"):src.index("} // namespace pbr")]
(out / "body.h").write_text(body)
test = Path("fork-notes/batch-30/q.cc").read_text()
test = test.replace("namespace pbr {\n#include", """
namespace scene_rdl2 { namespace util {
template<class T> T* alignedMallocArray(unsigned n, int) { return new T[n]; }
template<class T> void alignedFree(T* ptr) { delete[] ptr; }
}}
namespace pbr {
#include""").replace("return in;", "return fail ? nullptr : in;").replace(
    "struct GPUAccelerator {", "struct GPUAccelerator {bool fail=false;")
test = test.replace('puts("98317', '''rt::acc.fail=true;
XPUOcclusionRayQueue host(1,32768,&rt::acc,fallback,dispatch,nullptr);
next=cpu=calls=0;
host.addEntries(&t,r.size(),r.data());
assert(host.flush(&t,&t.mArena)==13);
assert(next==98317 && cpu==98317 && calls==0 && t.mHandlerStackDepth==0);
puts("UMA allocation failure delivered 98317 CPU entries once");
puts("98317''')
(out / "queue.cc").write_text(test)
