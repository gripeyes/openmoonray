#include "path.h"
#include <cstdio>
#include <cassert>
#include <algorithm>
int main() {
    using namespace transport;
    const V n=xyz(0,0,1);
    for (uint scene=0;scene<3;++scene) {
        float worst=0;
        int cases=0;
        for(float c : {0.f,1.f}) for (float r : {0.f,.35f,1.f})
        for(float a : {1e-4f,.01f,.5f,1.f}) for(float b : {1e-4f,.02f,.75f,1.f})
        for(float phi : {0.f,.25f,.499f}) {
            Material m={gray(c),r,std::max(.015f,r*r),scene};
            V wo=azimuth(root(1-a*a),a,0),wi=azimuth(root(1-b*b),b,phi);
            Bsdf f=evaluateBsdf(m,tangentFrame(n,wo),wo,wi);
            Bsdf g=evaluateBsdf(m,tangentFrame(n,wi),wi,wo);
            assert(std::isfinite(f.pdf) && f.pdf>=0);
            for (int k=0;k<3;++k) {
                assert(std::isfinite(f.f[k])&&f.f[k]>=0);
                if(!scene&&!c) assert(f.f[k]==0);
                worst=std::max(worst,std::abs(f.f[k]-g.f[k])/std::max(1.f,f.f[k]));
            }
            cases++;
        }
        printf("%u %d %.9g\n",scene,cases,worst);
    }
}
