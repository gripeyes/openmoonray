#!/bin/bash
# cycle.sh "sources": rebuild, relink and refresh both test copies
xcrun metal -std=metal3.1 -ffast-math together/lib/rendering/rt/gpu/metal/MetalGPUPrograms.metal -o together-objects/default.metallib > metal.log 2>&1 & M=$!
python3 rebuild.py $1 > rb.log 2>&1 || { grep -a error: rb.log | head; exit 1; }
wait $M || { grep -m5 error: metal.log; exit 1; }
python3 together-link-all.py | grep LINK | grep -v ' 0$'; python3 trial-build.py > trial-build.log 2>&1 || { grep -a error trial-build.log | head; exit 1; }
python3 make-run.py run-off 2>/dev/null | grep -v " ok$"; python3 make-run.py run-on links-trial 2>/dev/null | grep -v " ok$"; echo rebuilt
