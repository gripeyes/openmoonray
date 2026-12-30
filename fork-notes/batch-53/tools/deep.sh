cd ~/coding/moonray-dev/batch-53/cmp
for s in deep-surface-control deep-surface-volume; do for v in off:vectorized on:metal; do rm -f surface-volume-deep.exr; bash run.sh $v "" $s; mv surface-volume-deep.exr $s-deep-${v##*:}.exr; done; done
