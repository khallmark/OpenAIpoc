#!/bin/bash
# Build the game and the 3D module; the module is installed beside the private data.
cd /home/user/workspace/repo
cmake --build .amp/in/orb-backup/build --target OpenApoc_Live3d OpenApoc "$@" -j8 > /tmp/oa-build-b.log 2>&1; echo "build exit $?" >> /tmp/oa-build-b.log
cmake --build ~/oa-build-o2 --target OpenApoc_Live3d -j8 >> /tmp/oa-build-b.log 2>&1; echo "module exit $?" >> /tmp/oa-build-b.log
cp ~/oa-build-o2/mods/live3d/{tiles.so,modinfo.xml,city-alien.bin} ~/private/ref/data/mods/live3d/
