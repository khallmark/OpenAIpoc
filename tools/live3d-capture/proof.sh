cd /home/user/workspace/repo; R=~/private/runs; C="python3 tools/oa_city_compare.py"
mkdir -p $R/old && mv $R/demo-drive.trace $R/demo-reload.trace $R/old/ 2>/dev/null
echo "== drive"; OA_FPS=20 python3 .amp/in/orb-backup/demo.py drive
$C traces $R/classic-a.trace $R/demo-drive.trace; $C saves $R/classic-a-6223218.save $R/demo-6223218.save
echo "== reload"; OA_FPS=20 python3 .amp/in/orb-backup/demo.py reload
$C traces $R/classic-reload.trace $R/demo-reload.trace; $C saves $R/classic-reload-6238800.save $R/demo-6238800.save
echo "== collapse"; bash .amp/in/orb-backup/fallpair.sh
echo PROOFDONE
