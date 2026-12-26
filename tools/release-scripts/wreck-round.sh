#!/bin/bash
# Blow up furniture on battle maps in the "trial" checkout, with the packs that a round baked in "play".
# Usage: wreck-round.sh OUT BUILD_LOG_OF_ROUND WORD...   ("trial" must hold the same commit plus add-blast.py)
D=/home/user/workspace/repo/.amp/in/orb-backup; T=/home/user/workspace/trial; P=/home/user/workspace/play; O=$1; L=$2; shift 2
cd $T; export CCACHE_BASEDIR=$HOME CCACHE_NOHASHDIR=1
cmake -S . -B build -GNinja > $O-build.log 2>&1; nice cmake --build build -j2 --target OpenApoc OpenApoc_Live3d >> $O-build.log 2>&1 || { echo BUILD_FAILED > $O-done; exit; }
until grep -q BUILD_OK $L; do grep -q FAILED $L.done 2>/dev/null && exit; sleep 5; done
rm -rf $T/build/mods/live3d/battle; ln -s $P/build/mods/live3d/battle $T/build/mods/live3d/battle; cp $P/build/mods/live3d/{models.dat,city-alien.bin,toronto.bin} $T/build/mods/live3d/
for w in "$@"; do REPO=$T timeout 1500 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/wreck.py live3d $O/$w $w > $O-$w.log 2>&1; echo "exit $?" >> $O-$w.log; done
echo DONE > $O-done
