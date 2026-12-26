#!/bin/bash
# Game, 3D module and city packs only, no tests or battle packs. Usage: build-lite.sh CHECKOUT (data/ already extracted)
set -ex; cd $1; export CCACHE_BASEDIR=$HOME CCACHE_NOHASHDIR=1 PATH=$HOME/.local/bin:$PATH
cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=RelWithDebInfo -DENABLE_TESTS=OFF -DUSE_PCH=OFF -DCITY_RENDERER_JS="$PWD/tools/city-explorer/renderer.js"
nice cmake --build build -j3 --target OpenApoc OpenApoc_Live3d
uv run tools/bake_live3d.py build/mods/live3d/models.dat
find build/mods/live3d -maxdepth 1 -type f | xargs ls -l; sha256sum build/mods/live3d/city-alien.bin tools/city-explorer/scenes/city-alien.bin; echo BUILD_OK
