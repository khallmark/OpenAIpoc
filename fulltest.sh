#!/bin/bash
# Build everything at the repo directory's commit and run the full test suite. Log: /tmp/full.log
cd /home/user/workspace/repo
{ date -u; git log --oneline -1; bash .amp/in/orb-backup/native.sh && [ -e data/cd.iso ] || ln -s ~/private/ref/cd.iso data/cd.iso
cmake --build ~/oa-build -j4 -- -k 0; echo "BUILD EXIT $?"; cd ~/oa-build && ctest --output-on-failure -j2; echo "CTEST EXIT $?"; date -u; } > /tmp/full.log 2>&1
exec sleep infinity
