#!/bin/bash
# check2.sh: the checks after the collapse fix and sceneTile, one game at a time.
cd /home/user/workspace/repo; A=.amp/in/orb-backup; N=$HOME/private/ref/data/mods-diag; export PATH="$HOME/.local/bin:$PATH"
[ -f /tmp/check2.done ] && sleep infinity
rm -f /tmp/c2-*
new(){ OA_MODS=$N python3 -u $A/$1.py "${@:3}" > /tmp/c2-$2.log 2>&1; }
$A/b.sh; $A/diag.sh > /tmp/c2-diag.log 2>&1
(cmake --build ~/oa-build --target test_tile_renderer test_city_explorer -j2; ctest --test-dir ~/oa-build -R "test_tile_renderer|test_city_explorer" --output-on-failure) > /tmp/c2-ctest.log 2>&1
python3 -u $A/fall3.py dense 45 15 6 790 478 > /tmp/c2-dense.log 2>&1; python3 -u $A/fall3.py side 0 15 6 101.5,88.5,2.2 > /tmp/c2-side.log 2>&1
python3 -u $A/collapse.py > /tmp/c2-collapse.log 2>&1
new agree corner corner.save 345 c2-corner near,low,behind
new agree ramp ramp-down.save 345 c2-ramp near,low
new agree under under.save 345 c2-under near,low
new orders orders corner.save 345
new simsame sim
echo done > /tmp/check2.done; sleep infinity
