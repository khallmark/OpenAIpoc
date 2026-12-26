#!/bin/bash
# Repeat the collapse step on PR #592 with round 9's packs and city saves. Waits for round 9.
D=/home/user/workspace/repo/.amp/in/orb-backup; W=/home/user/workspace/play; O=/tmp/fix592
until grep -qs '^exit' /tmp/play9-spawn.log; do sleep 5; done
export PATH=$HOME/.local/bin:$PATH CCACHE_BASEDIR=$HOME CCACHE_NOHASHDIR=1
{ cd $W && git checkout -q --detach ${1:-a742af17aaa31a42d71395eb190339884309cbcd} && git log -1 --format=%H && cmake --build build -j4 --target OpenApoc OpenApoc_Live3d; } > $O-build.log 2>&1 || { echo BUILD_FAILED > $O-done; exit; }
mkdir -p $O/live3d $O/classic; cp /tmp/play9/live3d/city.save $O/live3d/; cp /tmp/play9/classic/city.save $O/classic/
$D/collapse.sh $O; echo DONE > $O-done
