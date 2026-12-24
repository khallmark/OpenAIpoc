#!/bin/bash
# Build and also install the alien scene beside the module.
/home/user/workspace/repo/.amp/in/orb-backup/b.sh
cp ~/oa-build-o2/mods/live3d/city-alien.bin ~/private/ref/data/mods/live3d/
grep -n "error\|exit" /tmp/oa-build-b.log | head -${1:-30}
