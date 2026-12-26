#!/bin/bash
# [SRC=checkout to bake from, default ~/ground] variant.sh NAME GROUP.glb [as FILE.glb]: bake NAME = the checkout with this group in place. Result: /tmp/v/NAME/{city-alien.bin,ce/}
set -e
SRC=${SRC:-$HOME/ground}; cd $SRC; B=/home/user/workspace/repo/tools/city-explorer/alien/check; V=/tmp/v/$1; rm -rf $V; mkdir -p $V/ce
cp -r tools/city-explorer/{alien,models,scene.mjs} $V/ce/
F=${3:-$(basename $2)}; cp $2 $V/ce/alien/models/$F
node $B/strip.mjs $V/ce/alien/models/$F $V/ce/alien/models
node $V/ce/alien/bake.mjs tools/city-explorer/build/alien/map.bin $V
