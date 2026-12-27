#include <moonray/rendering/shading/ispc/bsdf/BsdfOrenNayar.isph>
#include <moonray/rendering/shading/ispc/bsdf/npr/BsdfFlatDiffuse.isph>
#include <moonray/rendering/shading/ispc/bsdf/fabric/BsdfFabricVelvet.isph>
export void checkLanes(uniform int model, uniform float r, uniform float mu,
                       uniform float a, uniform float input[], uniform float output[], uniform int count) {
    Vec3f n=Vec3f_ctor(0.f,0.f,1.f);
    BsdfSlice s;
    Vec3f wo=Vec3f_ctor(sqrt(1.f-mu*mu),0.f,mu); Color al=Color_ctor(a); BsdfSlice_init(&s,n,wo,(varying BsdfLobeType)0,true,true,SHADOW_TERMINATOR_FIX_OFF);
    FlatDiffuseBsdfLobe d;
    FabricVelvetBsdfLobe v;
    FlatDiffuseBsdfLobe_init(&d,n,al,r,0.f,0.f,0.f,true);
    FabricVelvetBsdfLobe_init(&v,n,r,al);
#ifdef NEW_MODELS
    d.mUseEon = model==1;
    v.mUseLtc = model==3;
    if (model==3) v.mRoughness=r;
#endif
    foreach(i=0 ... count) {
        Vec3f wi=Vec3f_ctor(input[5*i],input[5*i+1],input[5*i+2]);
        float u=input[5*i+3],t=input[5*i+4],p,q;
        Color x,y;
        if(model<2) {
            x=FlatDiffuseBsdfLobe_eval((varying BsdfLobe * uniform)&d,s,wi,&p);
            y=FlatDiffuseBsdfLobe_sample((varying BsdfLobe * uniform)&d,s,u,t,wi,q);
        } else {
            x=FabricVelvetBsdfLobe_eval((varying BsdfLobe * uniform)&v,s,wi,&p);
            y=FabricVelvetBsdfLobe_sample((varying BsdfLobe * uniform)&v,s,u,t,wi,q);
        }
        output[i*7]=x.r; output[i*7+1]=p; output[i*7+2]=y.r; output[i*7+3]=q;
        output[i*7+4]=wi.x;output[i*7+5]=wi.y;output[i*7+6]=wi.z;
    }
}
#ifdef NEW_MODELS
#include <moonray/rendering/shading/bsdf/GgxLayer.h>
export void checkEnergy(uniform float x[], uniform float y[], uniform int count) {
    foreach (i=0 ... count) {
        y[i]=ggxLayerTransmission(x[i*3],x[i*3+1],x[i*3+2],.4f,x[i*3]);
    }
}
#endif
#ifdef NEW_MODELS
export void checkPaint(uniform float input[], uniform float output[], uniform int count) {
    foreach(i=0 ... count) {
        float a=input[10*i], mu=input[10*i+1], z=input[10*i+2], eta=input[10*i+3];
        Vec3f n=Vec3f_ctor(0.f,0.f,1.f), wo=Vec3f_ctor(sqrt(1-mu*mu),0.f,mu);
        BsdfSlice s;
        BsdfSlice_init(&s,n,wo,(varying BsdfLobeType)0,true,true,SHADOW_TERMINATOR_FIX_OFF);
        FlatDiffuseBsdfLobe d;
        FlatDiffuseBsdfLobe_init(&d,n,Color_ctor(a),0.f,0.f,0.f,0.f,true);
        d.mCoat.eta=eta; d.mCoat.coverage=input[10*i+4];
        d.mCoat.red=pigmentBand(eta,a,input[10*i+5],input[10*i+6]);
        d.mCoat.green=d.mCoat.blue=d.mCoat.red;
        Vec3f wi=Vec3f_ctor(sqrt(1-z*z),0.f,z);
        varying BsdfLobe * uniform l=(varying BsdfLobe * uniform)&d;
        float p,q;
        { Color value=FlatDiffuseBsdfLobe_eval(l,s,wi,&p); output[5*i]=value.r; }
        { Color value=FlatDiffuseBsdfLobe_sample(l,s,input[10*i+7],input[10*i+8],wi,q); output[5*i+1]=value.r; }
        { Color value=FlatDiffuseBsdfLobe_albedo(l,s); output[5*i+2]=value.r; }
        output[5*i+3]=p;output[5*i+4]=q;
    }
}
#endif
#ifdef NEW_MODELS
export void mixedPaint(uniform float output[]) {
    foreach(i=0 ... 32) {
        float z=(i+.5f)/32.f;
        Vec3f n=Vec3f_ctor(0.f,0.f,1.f), wo=Vec3f_ctor(sqrt(1-z*z),0.f,z);
        BsdfSlice s;
        BsdfSlice_init(&s,n,wo,(varying BsdfLobeType)0,true,true,SHADOW_TERMINATOR_FIX_OFF);
        FlatDiffuseBsdfLobe d;
        Color paint=Color_ctor(.7f);FlatDiffuseBsdfLobe_init(&d,n,paint,0.f,0.f,0.f,0.f,true);
        d.mUseEon = i%4==1;
        if(i%4>=2) {
            d.mCoat.eta=1.5f; d.mCoat.coverage=z;
            d.mCoat.red=pigmentBand(1.5f,.7f,0.f,.3f);
            d.mCoat.green=pigmentBand(1.5f,.7f,.4f,.3f);
            d.mCoat.blue=pigmentBand(1.5f,.7f,1.f,.3f);
        }
        Vec3f wi;
        float p;
        Color x=FlatDiffuseBsdfLobe_sample((varying BsdfLobe * uniform)&d,s,.39f,.21f,wi,p);
        output[4*i]=x.r;output[4*i+1]=x.g;output[4*i+2]=x.b;output[4*i+3]=p;
    }
}
#endif
