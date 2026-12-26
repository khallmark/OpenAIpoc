#!/bin/bash
# Test #614 (daylight in outdoor 3D battles) in the "trial" checkout with the packs of the "play" checkout.
# Usage: daylight.sh OUT ALIEN_DONE_FILE BUILD_LOG_OF_ROUND
D=/home/user/workspace/repo/.amp/in/orb-backup; T=/home/user/workspace/trial; P=/home/user/workspace/play
until [ -f $2 ] && grep -q BUILD_OK $3; do sleep 5; done
cd $T; git fetch -q $P round17x && git checkout -q --detach FETCH_HEAD || exit 1
$D/build-lite.sh $T > $1-build.log 2>&1 || { echo BUILD_FAILED > $1-done; exit; }
rm -rf $T/build/mods/live3d/battle; ln -s $P/build/mods/live3d/battle $T/build/mods/live3d/battle
for w in 57UFO7 11PARK 28SLUMS 08PORT; do
  REPO=$T timeout 900 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/onemap.py live3d $1/map-$w $w > $1-map-$w.log 2>&1; echo "exit $?" >> $1-map-$w.log
done
echo DONE > $1-done
