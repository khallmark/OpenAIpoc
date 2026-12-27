#!/bin/bash
# final.sh: the click runs for the report, one game at a time.
cd /home/user/workspace/repo; A=.amp/in/orb-backup; N=$HOME/private/ref/data/mods-diag; B=$HOME/private/base/mods-diag; V=near,left,right,behind,side,low,lowbehind,lowest
new(){ OA_MODS=$N python3 -u $A/$1.py "${@:3}" > /tmp/final-$2.log 2>&1; }
old(){ OA_WHICH=base OA_MODS=$B python3 -u $A/$1.py "${@:3}" > /tmp/final-$2.log 2>&1; }
rm -f /tmp/final*.log /tmp/final.done /tmp/clickclip.log; export PATH="$HOME/.local/bin:$PATH"
$A/b.sh; $A/diag.sh > /tmp/diag.log 2>&1
cmake --build ~/oa-build --target test_tile_renderer test_city_explorer -j2 > /tmp/tests-build.txt 2>&1; ctest --test-dir ~/oa-build -R "test_tile_renderer|test_city_explorer" --output-on-failure > /tmp/ctest.txt 2>&1
python3 -u $A/clickclip.py > /tmp/clickclip.log 2>&1
python3 -u $A/fall.py > /tmp/fall.log 2>&1
new agree new-fly launch-1.save 313 new-fly $V
new agree new-corner corner.save 345 new-corner
new agree new-under under.save 345 new-under $V
new agree new-ramp ramp-down.save 345 new-ramp
new orders orders-corner corner.save 345; new orders orders-ramp ramp-down.save 345
new simsame sim
python3 -u $A/collapse.py > /tmp/final-collapse.log 2>&1
V2="45,30,6 225,30,6 0,15,6 45,15,9"; C="225,30,6 45,15,6 225,15,6 135,30,6"; (python3 -u $A/see2.py launch-1.save a-fly 313 $V2; python3 -u $A/see2.py corner.save a-corner 345 $C; python3 -u $A/see2.py under.save a-under 345 45,30,6 0,30,6 45,15,6 225,15,6) > /tmp/final-pics.txt 2>&1; echo NEWDONE > /tmp/final.new
old agree old-under under.save 345 old-under $V; old agree old-ramp ramp-down.save 345 old-ramp $V
echo ALLDONE > /tmp/final.done; sleep infinity
