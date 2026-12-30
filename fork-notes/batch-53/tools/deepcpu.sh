cd ~/coding/moonray-dev/batch-53/cmp
for s in deep-surface-control deep-surface-volume; do rm -f surface-volume-deep.exr; bash run.sh off:scalar "" $s; mv surface-volume-deep.exr $s-deep-scalar.exr; done
