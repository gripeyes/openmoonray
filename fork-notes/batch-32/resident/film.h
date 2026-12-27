#pragma once
#include "path.h"
struct Film {
    V sum, albedo, normal;
    float mean, m2;
    uint samples, stopped;
};
inline Film addSample(Film f, Path ray, uint adaptive) {
    f.sum += ray.radiance;
    f.albedo += ray.albedo;
    f.normal += ray.normal;
    float y = .2126f*ray.radiance.x+.7152f*ray.radiance.y+.0722f*ray.radiance.z;
    float d = y-f.mean;
    f.mean += d/float(++f.samples);
    f.m2 += d*(y-f.mean);
    if (adaptive && f.samples>=64 && !(f.samples%32) && f.mean>0.f) {
        float target=.005f+.015f*f.mean;
        f.stopped = 4.f*f.m2 <= target*target*float(f.samples)*float(f.samples-1);
    }
    return f;
}
struct Job { Params p; uint count, adaptive, depth; };
