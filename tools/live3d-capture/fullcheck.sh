#!/bin/bash
# The whole check of the current checkout. Logs: /tmp/full.log (steps), /tmp/ct.log, /tmp/proof.log, /tmp/pick2.log. Ends FULLDONE.
cd /home/user/workspace/repo; B=.amp/in/orb-backup; exec > /tmp/full.log 2>&1
echo "HEAD $(git rev-parse HEAD)"
rm -f /tmp/ct.log /tmp/proof.log /tmp/pick2.log
bash $B/b.sh all; grep -E "exit|error:" /tmp/oa-build-b.log
uv run tools/bake_live3d.py ~/private/ref/data/mods/live3d/models.dat | tail -2
sed 's#/home/user/workspace/repo/data#/home/user/oa-develop/data#g' ~/oa-build/tests/CTestTestfile.cmake > /tmp/ct/CTestTestfile.cmake
ctest --test-dir /tmp/ct --output-on-failure > /tmp/ct.log 2>&1; tail -8 /tmp/ct.log; echo TESTSDONE
bash $B/proof.sh > /tmp/proof.log 2>&1; grep -E "==|MATCH|differ|DONE" /tmp/proof.log
bash $B/picks.sh; cat /tmp/pick2.log
python3 $B/fastviews.py f5 new | tail -1
echo FULLDONE
