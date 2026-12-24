cd /home/user/workspace/repo; A=~/private/runs/audit
cmake --build ~/oa-build --target test_city_explorer -j8 > /tmp/shape-build.log 2>&1; echo build $?
node tools/check_city_explorer.mjs $A/port.html ~/oa-build/bin/test_city_explorer; echo compare $?
~/oa-build/bin/test_city_explorer; echo unit $?
bash .amp/in/orb-backup/b.sh; grep exit /tmp/oa-build-b.log; echo PORTDONE
