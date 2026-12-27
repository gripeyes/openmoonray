set -eu
export TMPDIR="$PWD"
xcrun metal -std=metal3.1 -fno-fast-math resident.metal -o resident.metallib >shader.log 2>&1 || { head -30 shader.log; exit 1; }
clang++ -O3 -mcpu=native -ffp-contract=off -std=c++17 -fobjc-arc -framework Metal -framework Foundation host.mm -o host >host.log 2>&1 || { head -25 host.log; exit 1; }
