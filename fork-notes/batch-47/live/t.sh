#!/bin/bash
# t.sh <direct|arras> <mode> <tests>
case $1 in direct) P=HdMoonrayRendererDebugPlugin;; *) P=HdMoonrayRendererPlugin;; esac
f=log-$1-$2-$3.txt; INST=${INST:-$HOME/coding/moonray-build/install} PLUG=$P T=$3 BIN=./stress LIM=${LIM:-55} bash runlive.sh $2 > $f 2>&1; r=$?
echo "== $1 $2 $3 rc $r"; grep -E '^(PASS|FAIL|grain|ALL|SOME|drag|first pic|second|first|light|back|closed|cycle|NO REND)|NOT CONV|rror|ssert' $f | cut -c1-210 | head -24
