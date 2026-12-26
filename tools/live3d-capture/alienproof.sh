cd /home/user/workspace/repo; B=.amp/in/orb-backup; S=~/private/runs/alien
bash $B/look87.sh $S/fly.save; for i in $(seq 40); do python3 tools/oa_harness.py "gs view3d" | grep -q active=1 && break; sleep 1; done
python3 -u $B/alienfly.py fly3d 82.5 72.5 10.5 25 1200
OA_MODS=base bash $B/look87.sh $S/fly.save; sleep 3; python3 -u $B/alienfly.py flycl 82.5 72.5 10.5 20 1200
python3 tools/oa_city_compare.py traces $S/flycl.trace $S/fly3d.trace; python3 tools/oa_city_compare.py saves $S/flycl.save $S/fly3d.save
for f in fly3d flycl; do echo $f; sed -n '1p;200p;400p;$p' $S/$f.trace | grep -oE 'VEHICLE_0=[^;]*'; done
echo FLYDONE; bash $B/aliengate.sh; echo ALLDONE
