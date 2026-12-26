#!/bin/bash
# bake_web.sh TORONTO_BIN BLOCK_DIR WEB_BAKE_DIR: native blocks, then the GLBs into WEB_BAKE_DIR/models/toronto
set -e
R=/home/user/workspace/repo B=$R/.amp/in/orb-backup
[ -f /tmp/open.bin ] || node $B/open_maps.mjs /tmp/open.bin
g++ -O2 -std=c++17 -DFMT_HEADER_ONLY -I$R -I$R/dependencies/fmt/include -I$R/dependencies/glm -I$R/dependencies/magic_enum/include -I/home/user/build \
  $B/dump_blocks.cpp $R/game/ui/tileview/live3d/toronto.cpp /home/user/build/dependencies/libOpenApoc_Miniz.a -lpthread -o /tmp/dump_blocks
mkdir -p $2 $3; /tmp/dump_blocks $1 /tmp/open.bin $2 $4
if [ ! -d $3/node_modules ]; then (cd $3 && npm init -y >/dev/null && npm i --no-save meshoptimizer@1.3.0 sharp | tail -1); fi
cp $R/tools/city-explorer/toronto-bake.mjs $3/
cd $3 && node --max-old-space-size=5000 toronto-bake.mjs $2 $1
