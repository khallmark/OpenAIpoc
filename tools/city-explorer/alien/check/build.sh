#!/bin/bash
# [SRC=checkout, default ~/ground] build.sh: configure and build the game (-O0) and the live3d module (-O2). Log: /tmp/logs/build.log
cd ${SRC:-$HOME/ground}; mkdir -p /tmp/logs; exec > /tmp/logs/build.log 2>&1; set -x
C="-G Ninja -DUSE_PCH=ON -DBUILD_LAUNCHER=OFF -DEXTRACT_DATA=OFF -DBUILD_IMAGEDUMP=OFF -DBUILD_SERIALIZATIONTOOL=OFF -DENABLE_TESTS=OFF -DCITY_RENDERER_JS=$PWD/tools/city-explorer/renderer.js -DCMAKE_BUILD_TYPE=Release"
cmake -S . -B ~/g-build $C -DCMAKE_CXX_FLAGS_RELEASE='-O0 -DNDEBUG' || exit 1
cmake -S . -B ~/g-build-o2 $C -DCMAKE_CXX_FLAGS_RELEASE='-O2 -DNDEBUG' || exit 1
cmake --build ~/g-build --target OpenApoc OpenApoc_DataExtractor -j4; echo "game exit $?"
cmake --build ~/g-build-o2 --target OpenApoc_Live3d -j4; echo "module exit $?"
echo BUILDDONE
