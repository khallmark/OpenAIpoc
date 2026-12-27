#!/bin/bash
# Build, unit tests, then the street views as f4-*.png. Ends WALLDONE.
cd /home/user/workspace/repo
until grep -q FASTDONE /tmp/f3old.log; do sleep 2; done
amp orb service stop oa-game
bash .amp/in/orb-backup/b.sh test_tile_renderer test_city_explorer; grep -E "exit|error:" /tmp/oa-build-b.log
ctest --test-dir .amp/in/orb-backup/build -R 'test_tile_renderer|test_city_explorer' | tail -5
python3 .amp/in/orb-backup/fastviews.py f4 new
echo WALLDONE
