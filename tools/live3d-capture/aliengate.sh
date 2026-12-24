cd /home/user/workspace/repo; B=.amp/in/orb-backup
bash $B/look87.sh ~/private/runs/alien/near.save
for i in $(seq 40); do python3 tools/oa_harness.py "gs view3d" | grep -q active=1 && break; sleep 1; done
python3 -u $B/gatecross.py 310 alien-gate 92.5 45.5 9.5 3 130 45 30 1.4
python3 tools/oa_harness.py "gs interceptors" | cut -c1-260; python3 tools/oa_harness.py "gs time"; echo GATEDONE
