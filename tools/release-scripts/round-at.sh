#!/bin/bash
# Like round.sh for one commit, keeping local edits in the play worktree. Usage: round-at.sh OUT REF
D=/home/user/workspace/repo/.amp/in/orb-backup
$D/build.sh $2 > $1-build.log 2>&1 || { echo BUILD_FAILED > $1-done; exit; }
xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/oldsaves.py $1/old $D/saves/*/*.save > $1-old.log 2>&1
$D/play.sh $1
