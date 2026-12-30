// Build with C++17 and moonray/moonray/lib/rendering on the include path.
#include "shading/bsdf/PrincipalCurvature.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <random>

int main()
{
    using moonray::shading::principalCurvature;
    auto flat = principalCurvature(1,1,1,0,0,0);
    if (flat.first != 0 || flat.second != 0 || flat.x != 1) return 1;
    auto sphere = principalCurvature(4,2,5,8,4,10);
    if (sphere.first != 2 || sphere.second != 2 || sphere.x != 1 || sphere.y != 0) return 1;
    std::mt19937 gen(51);
    std::uniform_real_distribution<float> random(-1,1);
    float worst = 0;
    for (int i = 0; i < 100000; ++i) {
        const float u = 1.f + .75f * random(gen), v = 1.f + .75f * random(gen), skew = random(gen);
        const float a = random(gen), b = random(gen), c = random(gen);
        // dPds=(u,0), dPdt=(skew,v), symmetric curvature tensor [[a,b],[b,c]].
        const auto k = principalCurvature(u*u,u*skew,skew*skew+v*v,
            u*u*a,u*(skew*a+v*b),skew*skew*a+2*skew*v*b+v*v*c);
        const float delta = std::hypot(a-c,2*b);
        const float error = std::max({std::abs(k.first-.5f*(a+c+delta)), std::abs(k.second-.5f*(a+c-delta)),
            std::abs(k.x*k.x+k.y*k.y-1), std::abs((a-k.first)*k.x+b*k.y),std::abs(b*k.x+(c-k.first)*k.y)});
        if (!(error < 2.e-5f)) return 1;
        worst = std::max(error,worst);
    }
    std::printf("Maximum absolute residual %.8g\n",worst);
}
