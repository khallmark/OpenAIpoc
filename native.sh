#!/bin/bash
# Build the game, its data and the live 3D module once. Rerun to update.
set -eo pipefail
cd /home/user/workspace/repo; R=~/private/ref
command -v cmake >/dev/null && command -v ninja >/dev/null || { sudo -n env DEBIAN_FRONTEND=noninteractive apt-get update -qq
sudo -n env DEBIAN_FRONTEND=noninteractive apt-get -y -qq --no-install-recommends install cmake ninja-build libsdl2-dev libunwind-dev libboost-locale-dev libboost-filesystem-dev libboost-program-options-dev libvorbis-dev libegl-dev libgles-dev librsvg2-dev xvfb xdotool xauth libgl1-mesa-dri clang-format-18 >/dev/null; }
cp -an data/. $R/data/ || true
git submodule update --init --recursive -q
C="-G Ninja -DUSE_PCH=ON -DBUILD_LAUNCHER=OFF -DEXTRACT_DATA=OFF -DBUILD_IMAGEDUMP=OFF -DBUILD_SERIALIZATIONTOOL=OFF -DCITY_RENDERER_JS=$PWD/tools/city-explorer/renderer.js -DCMAKE_BUILD_TYPE=Release"
cmake -S . -B ~/oa-build $C -DCMAKE_CXX_FLAGS_RELEASE='-O1 -DNDEBUG' -DENABLE_TESTS=ON
cmake --build ~/oa-build --target OpenApoc OpenApoc_DataExtractor OpenApoc_Live3d test_city_explorer test_tile_renderer -j4
if [ ! -e $R/.extracted ]; then ~/oa-build/bin/OpenApoc_DataExtractor --Framework.CD=$R/cd.iso --Framework.Data=$R/data --Extractor.output=$R/data --Extractor.extract=all --Config.Save=0 --Logger.dialogLevel=0; touch $R/.extracted; fi
mkdir -p $R/data/mods/live3d
[ -e $R/data/mods/live3d/models.dat ] || uv run tools/bake_live3d.py $R/data/mods/live3d/models.dat
cp ~/oa-build/mods/live3d/{tiles.so,modinfo.xml,city-alien.bin} $R/data/mods/live3d/
echo NATIVE READY
