#!/bin/bash
# runbt.sh local|ci [module]: run test_tile_renderer on this orb's Mesa or on CI's.
B=~/oa-build; M=${2:-$B/mods/live3d/tiles.so}; export EGL_PLATFORM=surfaceless
[ "$1" = ci ] && export LD_LIBRARY_PATH=~/noble/root/usr/lib/x86_64-linux-gnu __EGL_VENDOR_LIBRARY_FILENAMES=$HOME/noble/mesa.json
$(find $B -name test_tile_renderer -type f -perm -1 | head -1) $B/mods/voxel/tiles.so $B/tests/tile-fixture $M --Framework.Data=$HOME/private/ref/data --Framework.CD=$HOME/private/ref/cd.iso 2>&1 | grep -v '^$' | head -${LINES_MAX:-14}; echo "$1 exit ${PIPESTATUS[0]}"
