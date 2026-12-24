#!/bin/bash
# lift.sh: measure the car's click area on the ramp with the lifts now in tileview.cpp, old binary first.
export PATH="$HOME/.local/bin:$PATH" OA_MODS=$HOME/private/ref/data/mods-diag; cd /home/user/workspace/repo; V="90,9,6 45,15,6 45,30,6 225,15,6"
[ -n "$1" ] && { python3 -u .amp/in/orb-backup/body.py ramp-down.save 345 $V > /tmp/lift-old.log 2>&1; }
cmake --build ~/oa-build --target OpenApoc -j3 > /tmp/lift-build.log 2>&1; tail -1 /tmp/lift-build.log
python3 -u .amp/in/orb-backup/body.py ramp-down.save 345 $V > /tmp/lift-new.log 2>&1; echo DONE; sleep infinity
