#!/bin/bash
# Rebuild everything private on a fresh orb. Log: /tmp/restore.log
cd /home/user/workspace/repo; exec > /tmp/restore.log 2>&1; set -x
sudo -n env DEBIAN_FRONTEND=noninteractive apt-get update -qq
sudo -n env DEBIAN_FRONTEND=noninteractive apt-get -y --no-install-recommends install cmake ninja-build libsdl2-dev libunwind-dev libboost-locale-dev libboost-filesystem-dev libboost-program-options-dev libvorbis-dev libegl-dev libgles-dev librsvg2-dev xvfb xdotool xauth libgl1-mesa-dri git-lfs | tail -3
git submodule update --init --recursive -q
C="-G Ninja -DUSE_PCH=ON -DBUILD_LAUNCHER=OFF -DEXTRACT_DATA=OFF -DBUILD_IMAGEDUMP=OFF -DBUILD_SERIALIZATIONTOOL=OFF -DCITY_RENDERER_JS=$PWD/tools/city-explorer/renderer.js -DCMAKE_BUILD_TYPE=Release"
cmake -S . -B ~/oa-build $C -DCMAKE_CXX_FLAGS_RELEASE='-O0 -DNDEBUG' -DENABLE_TESTS=ON | tail -3
cmake -S . -B ~/oa-build-o2 $C -DCMAKE_CXX_FLAGS_RELEASE='-O2 -DNDEBUG' -DENABLE_TESTS=OFF | tail -3
rm -f .amp/in/orb-backup/build; ln -s ~/oa-build .amp/in/orb-backup/build
cmake --build ~/oa-build --target OpenApoc OpenApoc_DataExtractor OpenApoc_Live3d -j8 | tail -15; echo "built $?"
R=~/private/ref; while [ ! -s $R/cd.iso ]; do sleep 2; done
[ -d $R/data ] || cp -a data $R/data
~/oa-build/bin/OpenApoc_DataExtractor --Framework.CD=$R/cd.iso --Framework.Data=$R/data --Extractor.output=$R/data --Extractor.extract=all --Config.Save=0 --Logger.dialogLevel=0 | tail -3; echo "extracted"
mkdir -p $R/data/mods/live3d ~/private/runs; cp .amp/in/orb-backup/saves/*.save $R/
uv run tools/bake_live3d.py $R/data/mods/live3d/models.dat | tail -2
.amp/in/orb-backup/b.sh; tail -4 /tmp/oa-build-b.log
echo RESTORED
