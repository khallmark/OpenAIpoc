#!/bin/bash
# reh1.sh <row> <seconds> [aliens]: fresh held game on port 17840 then fight it, log in /tmp/drive.log
R=$(cd "$(dirname "$0")/../.." && pwd); cd $R
amp orb service stop reh >/dev/null 2>&1
amp orb service start reh --cwd $R --command "env HOLD=1 SEED=${SEED:-5} $R/tools/campaign/reh.sh 17840 $1 $HOME/runs/reh$1 400 ${*:3}" >/dev/null
for i in $(seq 60); do sleep 1; python3 tools/oa_harness.py --port 17840 status 2>/dev/null | grep -q "stage=Battle" && break; done
sleep 3
exec timeout $2 python3 -u tools/campaign/drive.py 17840 $2 > /tmp/drive.log 2>&1
