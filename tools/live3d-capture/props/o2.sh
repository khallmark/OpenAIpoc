#!/bin/bash
# Optimised game and module, for battles too slow at -O0.
cd /home/user/workspace/repo
cmake --build ~/oa-build-o2 --target OpenApoc OpenApoc_Live3d -j7 > /tmp/oa-build-o2.log 2>&1; echo "o2 exit $?" >> /tmp/oa-build-o2.log
