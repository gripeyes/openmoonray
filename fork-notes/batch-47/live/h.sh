#!/bin/bash
# h.sh <direct|arras> <mode>
case $1 in direct) P=HdMoonrayRendererDebugPlugin;; *) P=HdMoonrayRendererPlugin;; esac
f=heavy-$1-$2.log; INST=${INST:-$HOME/coding/moonray-build/install} PLUG=$P BIN=./heavy LIM=${LIM:-58} bash runlive.sh $2 > $f 2>&1; echo "== $1 $2 rc $?"; grep -E '^ROW|NOT CONV|rror' $f | cut -c1-230
