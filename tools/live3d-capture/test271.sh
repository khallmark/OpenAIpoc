#!/bin/bash
# test271.sh: build the merged checkout ~/oa-271 (game -O0, module -O2). Log /tmp/oa-271.log
S=~/oa-271; exec > /tmp/oa-271.log 2>&1
cd $S && git -c submodule.alternateLocation=superproject submodule update --init --recursive -q
C="-G Ninja -DUSE_PCH=ON -DBUILD_LAUNCHER=OFF -DEXTRACT_DATA=OFF -DBUILD_IMAGEDUMP=OFF -DBUILD_SERIALIZATIONTOOL=OFF -DCITY_RENDERER_JS=$S/tools/city-explorer/renderer.js -DCMAKE_BUILD_TYPE=Release"
cmake -S $S -B ~/oa-271-build $C -DCMAKE_CXX_FLAGS_RELEASE='-O0 -DNDEBUG' -DENABLE_TESTS=ON | tail -3
cmake -S $S -B ~/oa-271-o2 $C -DCMAKE_CXX_FLAGS_RELEASE='-O2 -DNDEBUG' -DENABLE_TESTS=OFF | tail -3
cmake --build ~/oa-271-build --target OpenApoc test_tile_renderer test_city_explorer -j6 | tail -4; echo "build ${PIPESTATUS[0]}"
cmake --build ~/oa-271-o2 --target OpenApoc_Live3d -j6 | tail -2; echo "module ${PIPESTATUS[0]}"
echo BUILT
