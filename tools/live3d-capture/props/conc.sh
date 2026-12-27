#!/bin/bash
# conc.sh BINARY [OFFSET]: two overlapping runs of test_tile_renderer on CI's Mesa, beside folders that belong to someone else.
B=~/oa-build; export EGL_PLATFORM=surfaceless LD_LIBRARY_PATH=~/noble/root/usr/lib/x86_64-linux-gnu __EGL_VENDOR_LIBRARY_FILENAMES=$HOME/noble/mesa.json
export TMPDIR=$(mktemp -d /tmp/conc.XXXX)
for k in scene battle; do mkdir -p $TMPDIR/openapoc-$k-fixture; echo mine > $TMPDIR/openapoc-$k-fixture/keep; done
run() { local a=$(date +%s.%N); $B/bin/$1 $B/mods/voxel/tiles.so $B/tests/tile-fixture $B/mods/live3d/tiles.so --Framework.Data=$HOME/private/ref/data --Framework.CD=$HOME/private/ref/cd.iso > $TMPDIR/$2.log 2>&1; echo "$1 run $2: exit $? from ${a:6:7} to $(date +%s.%N | cut -c7-13)"; }
run $1 A & sleep ${2:-0}; run $1 B & 
(while :; do ls $TMPDIR | rg '^openapoc-tile-renderer-' >> $TMPDIR.seen; sleep .1; done) &
W=$!; wait %1 %2; kill $W 2>/dev/null; sleep .3
echo "own folders seen: $(sort -u $TMPDIR.seen | wc -l)"; echo "someone else's files kept: $(ls $TMPDIR/openapoc-*-fixture/keep 2>/dev/null | wc -l) of 2; own folders left behind: $(ls -d $TMPDIR/openapoc-tile-renderer-* 2>/dev/null | wc -l)"
rg -I "^E " $TMPDIR/A.log $TMPDIR/B.log | cut -c1-170 | sort | uniq -c
