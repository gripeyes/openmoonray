# all.sh <build> <tag> [scenes]: ray checks
K=$(cd "$(dirname "$0")"; pwd); cd ${KIT_WORK:?}; b=$1;t=$2;shift 2
for k in ${@:-small mesh prims inst nest minst link linkrecv motion}; do bash $K/run.sh $b run/$k.rdla run/${k}_$t xpu 2>&1 | grep -v ' 0$'; echo "$k: $(grep -h 'CHECK \|No Attr\|Error (' run/${k}_$t.log)"; done
