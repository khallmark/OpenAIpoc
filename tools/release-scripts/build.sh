#!/bin/bash
# Build game, module and all three 3D packs from one revision. Usage: build.sh [ref]
set -ex
R=/home/user/workspace/repo; W=/home/user/workspace/play
cd $R; git fetch -q origin develop; REV=$(git rev-parse ${1:-origin/develop})
[ -d $W ] || git worktree add --detach $W $REV
cd $W; git checkout -q --detach $REV
git submodule update --init --recursive --reference $R
[ -f data/cd.iso ] || cp --reflink=auto $R/data/cd.iso data/cd.iso
export PATH=$HOME/.local/bin:$PATH
export CCACHE_BASEDIR=$HOME CCACHE_NOHASHDIR=1
cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=RelWithDebInfo -DENABLE_TESTS=ON -DUSE_PCH=OFF -DCITY_RENDERER_JS="$PWD/tools/city-explorer/renderer.js"
cmake --build build -j4
cmake --build build -j4 --target extract-data
cmake --build build -j4 --target OpenApoc OpenApoc_Live3d
M=build/mods/live3d; mkdir -p $M/battle
uv run tools/bake_live3d.py $M/models.dat
uv run tools/bake_battle_models.py $M/battle/models.dat
uv run tools/bake_battle3d.py data/cd.iso $M/battle
p=$(grep -ac "^port " $M/models.dat || true); if grep -q "port " tools/bake_live3d.py; then [ "$p" -ge 30 ] || { echo "OLD CRAFT PACK: $p ports"; exit 1; }; fi; echo "craft pack ports: $p"; sha256sum $M/models.dat $M/battle/models.dat
echo $REV > build/REVISION
ls -la $M $M/battle | head -60
echo BUILD_OK $REV
