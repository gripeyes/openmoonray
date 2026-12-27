#include <metal_stdlib>
using namespace metal;
kernel void shade(device const float* x [[buffer(0)]],device float* y [[buffer(1)]],
                  constant int& n [[buffer(2)]],uint i [[thread_position_in_grid]]) {
#include "lobe.h"
}
