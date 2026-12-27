# run.sh <rt build dir> <scene> <out> <mode>
I=/Applications/MoonRay/installs/openmoonray; export RDL2_DSO_PATH=$I/rdl2dso MOONRAY_CLASS_PATH=$I/shader_json REZ_MOONRAY_ROOT=$1/root
export DYLD_LIBRARY_PATH=$1${PBR:+:$PBR} DYLD_INSERT_LIBRARIES=$1/librendering_rt.dylib${PBR:+:$PBR/librendering_pbr.dylib}
$I/bin/moonray -info -threads ${TH:-8} -exec_mode $4 -in $2 -out $3.exr > $3.log 2>&1; echo "$3 $?" $(grep -i 'fall' $3.log | head -1)
