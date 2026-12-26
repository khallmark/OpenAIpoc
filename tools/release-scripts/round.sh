#!/bin/bash
# Build develop, play it, and load the saves of earlier rounds in it. Usage: round.sh OUT
D=/home/user/workspace/repo/.amp/in/orb-backup
$D/build.sh > $1-build.log 2>&1 || { echo BUILD_FAILED > $1-done; exit; }
xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/oldsaves.py $1/old $D/saves/*/*.save > $1-old.log 2>&1
$D/play.sh $1
$D/collapse.sh $1
