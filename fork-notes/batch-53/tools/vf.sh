D=$HOME/coding/moonray-dev/batch-53; T=/Applications/MoonRay/source/openmoonray-v2026.51.0/fork-notes/tools/native; cd $D/cmp
for r in old:1 off:1 old:2 off:2; do b=${r%%:*}; case $b in old) I=$HOME/coding/moonray-build/install;; off) I=$D/run-off;; esac
 ( export INST=$I; source $T/env.sh; use_moonray $I; python3 $T/provenance.py run --timeout 150 vf-$b-${r##*:} $HOME/coding/moonray-dev/batch-47/prof/veiled.rdlb metal $I/bin/moonray -scene_var sampling_mode 0 -scene_var pixel_samples 8 > vf-$b-${r##*:}.out 2>&1; echo "$r exit $?"; tail -1 vf-$b-${r##*:}.out | cut -c1-200 ); done
