#!/bin/bash
# After proof.sh: clicks, then every test rebuilt from the current checkout. Ends FINALDONE.
cd /home/user/workspace/repo; B=.amp/in/orb-backup
until grep -q PROOFDONE /tmp/proof.log; do sleep 2; done
bash $B/picks.sh
amp orb service stop oa-game
cmake --build ~/oa-build -j8 > /tmp/ct-build.log 2>&1; echo "all build exit $?" > /tmp/ct.log
ctest --test-dir /tmp/ct --output-on-failure >> /tmp/ct.log 2>&1
echo FINALDONE >> /tmp/ct.log
