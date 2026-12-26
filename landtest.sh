#!/bin/bash
# landtest.sh: web checks, build, all native tests and game/web comparison for each commit of `land`, newest first.
R=/home/user/workspace/repo; W=$HOME/wt3; cd $W
for c in $(git rev-list ${LAND_RANGE:-land~3..land}); do
 s=${c:0:9}; echo "== $s $(git log -1 --format=%s $c)"
 cd $W; git checkout -q --detach $c || exit 1
 p=$HOME/private/web/$s; mkdir -p $p
 uv run -q tools/city-explorer/assemble.py $HOME/private/ref/cd.iso --output $p.html >/dev/null; echo "assemble $?"
 node tools/city-explorer/validate.mjs $p.html >/dev/null 2>/tmp/$s-v.log; echo "validate $?"
 node tools/city-explorer/bake.mjs $p.html $p >/dev/null 2>&1; echo "bake $?"
 for f in $p/{city,materials}-?.bin; do cmp -s $f tools/city-explorer/scenes/$(basename $f) || echo "STALE $(basename $f)"; done
 python3 tools/check_model_sources.py $c~1 $c; echo "recipe $?"
 (cd tools && python3 -m unittest -q test_check_model_sources 2>&1 | tail -1)
 cd $R; git checkout -q --detach $c || exit 1
 cmake --build ~/oa-build -j3 >/tmp/$s-b.log 2>&1; echo "build $?"
 (cd ~/oa-build && ctest -j2 --output-on-failure >/tmp/$s-t.log 2>&1; echo "ctest $?"; tail -12 /tmp/$s-t.log)
 cd $W; node tools/check_city_explorer.mjs $p.html ~/oa-build/bin/test_city_explorer >/tmp/$s-c.log 2>&1; echo "compare $?"
done; echo LANDTEST DONE
