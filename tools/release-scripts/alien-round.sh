#!/bin/bash
# Build the "trial" checkout (it holds the test-only break command), then break alien buildings. Usage: alien-round.sh OUT
D=/home/user/workspace/repo/.amp/in/orb-backup; T=/home/user/workspace/trial
$D/build-lite.sh $T > $1-alien-build.log 2>&1 || { echo BUILD_FAILED > $1-alien-done; exit; }
REPO=$T timeout 3000 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/alien.py live3d $1 $D/aliencrash/x/fly.save > $1-alien.log 2>&1; echo "exit $?" >> $1-alien.log; echo DONE > $1-alien-done
