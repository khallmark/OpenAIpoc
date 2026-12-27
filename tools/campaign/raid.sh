#!/bin/bash
# raid.sh <row> <port> <seconds> <log> [alien=n ...]: rehearse one skirmish map row beside others, then fight it.
# KIT="NUM_HUMANS=10 LAUNCHERS=5 PLAYER_TECH=8 ARMOR=5" sets the squad: skirmish sliders, and how many carry a Heavy Launcher; CHARGES=4 gives everyone else four Marsec charges.
R=$(cd "$(dirname "$0")/../.." && pwd); cd $R; N=raid$2; ROW=$1 PORT=$2 S=$3 LOG=$4; shift 4
amp orb service stop $N >/dev/null 2>&1
amp orb service start $N --cwd $R --command "env HOLD=1 SEED=${SEED:-5} $KIT $R/tools/campaign/reh.sh $PORT $ROW $HOME/runs/raid-$ROW-${SEED:-5} 400 $*" >/dev/null
for i in $(seq 90); do sleep 1; python3 tools/oa_harness.py --port $PORT status 2>/dev/null | grep -q "stage=Battle" && break; done
sleep 3
timeout $S python3 -u tools/campaign/drive.py $PORT $S > $LOG 2>&1
amp orb service stop $N >/dev/null 2>&1
