#!/bin/bash
# livesetup.sh : fetch the disc, build the live game + live3d module from /tmp/fx/live. Never touches the repository.
cd ~/private/sources && git lfs install --local >/dev/null && git lfs pull --include='originals/depot_7661.zip'; echo "lfs $?"
mkdir -p ~/private/ref && [ -f ~/private/ref/cd.iso ] || unzip -qoj originals/depot_7661.zip depot_7661/cd.iso -d ~/private/ref; ls -la ~/private/ref
cd /tmp/fx/live; ln -sfn ~/private/ref/cd.iso data/cd.iso
cmake -S . -B /tmp/fx/livebuild -GNinja -DCMAKE_BUILD_TYPE=RelWithDebInfo -DENABLE_TESTS=OFF -DCITY_RENDERER_JS=/tmp/fx/live/tools/city-explorer/renderer.js > /tmp/live-conf.log 2>&1; echo "configure $?"
ninja -C /tmp/fx/livebuild -j4 OpenApoc OpenApoc_Live3d > /tmp/live-build.log 2>&1; echo "build $?"
ninja -C /tmp/fx/livebuild extract-data > /tmp/live-extract.log 2>&1; echo "extract $?"
M=/tmp/fx/livebuild/mods/live3d
uv run tools/bake_live3d.py $M/models.dat > /tmp/live-bake.log 2>&1; echo "bake craft $?"
uv run tools/bake_battle3d.py ~/private/ref/cd.iso $M/battle >> /tmp/live-bake.log 2>&1; echo "bake maps $?"
uv run tools/bake_battle_models.py $M/battle/models.dat >> /tmp/live-bake.log 2>&1; echo "bake people $?"
echo ALLDONE; sleep infinity
