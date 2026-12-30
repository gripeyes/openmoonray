#!/bin/bash
# pair.sh SAMPLES scene... : CPU vectorized against native Metal, one line each
cd $(dirname $0); N=$1; shift; export TMO=${TMO:-100}
for s in "$@"; do bash run.sh off:vectorized,off:scalar "-scene_var pixel_samples $N" $s | grep FAIL; [ -s $s-off-vectorized.exr ] && [ -s $s-off-scalar.exr ] && python3 /Applications/MoonRay/source/openmoonray-v2026.51.0/fork-notes/tools/native/noise.py $s-off-vectorized.exr $s-off-scalar.exr 2>&1 | tail -1; done
