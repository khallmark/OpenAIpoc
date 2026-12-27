#!/bin/bash
# fastall.sh: picture comparison of old and new build, then drive and reload clip against Classic.
cd /home/user/workspace/repo; B=.amp/in/orb-backup; R=~/private/runs
$B/cmpfast.sh
rm -f $R/demo-*.trace
python3 $B/demo.py drive; python3 $B/demo.py clip
python3 tools/oa_city_compare.py traces $R/classic-a.trace $R/demo-drive.trace
python3 tools/oa_city_compare.py traces $R/classic-reload.trace $R/demo-clip.trace
python3 tools/oa_city_compare.py saves $R/classic-a-6223218.save $R/demo-6223218.save
echo ALLDONE
