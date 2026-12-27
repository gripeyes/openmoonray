#include <moonray/rendering/shading/ispc/bssrdf/VolumeSubsurface.isph>
export void checkVolume(uniform float a, uniform float d, varying VolumeSubsurface * uniform v)
{
    varying Vec3f n=Vec3f_ctor(0.f,0.f,1.f);
    varying Color c=Color_ctor(a),r=Color_ctor(d);
    VolumeSubsurface_init(v,n,c,r,0.f,true,(const uniform Material * uniform)NULL,(uniform intptr_t)0);
    if (programIndex != 0) {
        v->mWalkMode = programIndex == 1 ? 1 : 2;
        v->mAnisotropy = .1f*programIndex;
        v->mScatteringColor = Color_ctor(a);
        v->mScatteringRadius = Color_ctor(d);
        v->mExitIor = 1.5f;
        v->mExitRoughness = .4f;
    }
}
