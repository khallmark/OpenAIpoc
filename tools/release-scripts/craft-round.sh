#!/bin/bash
# After wreck-round.sh: build branch REF of "play" in "trial" with the craft command, and picture damaged craft.
# Usage: craft-round.sh OUT WAIT_FOR_FILE REF CITY_SAVE
D=/home/user/workspace/repo/.amp/in/orb-backup; T=/home/user/workspace/trial; P=/home/user/workspace/play
until [ -f $2 ]; do sleep 5; done
cd $T; export CCACHE_BASEDIR=$HOME CCACHE_NOHASHDIR=1; git checkout -q -- . ; git fetch -q $P $3 && git checkout -q --detach FETCH_HEAD || exit 1
python3 $D/add-break.py .; python3 $D/add-blast.py .; python3 $D/add-craft.py .
nice cmake --build build -j3 --target OpenApoc OpenApoc_Live3d > $1-build.log 2>&1 || { echo BUILD_FAILED > $1-done; exit; }
for m in live3d classic; do REPO=$T timeout 900 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/craft.py $m $1/$m $4 > $1-$m.log 2>&1; echo "exit $?" >> $1-$m.log; done
echo DONE > $1-done
