// Definite check for analytic volume bounds: the same answer after the stack was filled with junk.
#include <moonray/rendering/geom/prim/Box.h>
#include <moonray/rendering/geom/prim/Sphere.h>
#include <cstdio>
#include <cstring>
using namespace moonray; using namespace moonray::geom; using namespace moonray::geom::internal;
__attribute__((noinline)) void junk(int v) { volatile char a[4096]; memset((void*)a, v, sizeof a); }
template<class P> int check(const char* n, const P& p) {
    int bad = 0;
    for (int v : {0x00, 0x7f, 0x4b}) { junk(v); const Primitive& q = p; auto b = q.computeAABBAtTimeStep(0); auto e = p.computeAABB();
        const bool ok = b.lower == e.lower && b.upper == e.upper; bad += !ok;
        printf("%s %02x: %g %g %g .. %g %g %g %s\n", n, v, b.lower.x, b.lower.y, b.lower.z, b.upper.x, b.upper.y, b.upper.z, ok ? "ok" : "WRONG"); }
    return bad;
}
int main() {
    Box box(1.3f, 1.3f, 1.2f, LayerAssignmentId(0), shading::PrimitiveAttributeTable());
    Sphere sphere(0.7f, LayerAssignmentId(0), shading::PrimitiveAttributeTable());
    return check("box", box) + check("sphere", sphere);
}
