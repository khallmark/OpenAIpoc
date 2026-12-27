#!/bin/bash
R=$(cd "$(dirname "$0")/../.." && pwd)
# mon.sh <run> <port> [lines]
H="timeout 10 python3 $R/tools/oa_harness.py --port $2 gs"
for q in time funds agents research infiltrated vehicles; do $H $q | sed 's/detail=.*//;s/labs_detail=.*//' | cut -c1-420; done
grep -v "loadout\|command\]\|crew\]\|checkpoint\|\[event\]\|\[vequip" ~/runs/$1/victory.log | cut -c1-190 | tail -${3:-25}
echo; grep -c "debriefing" ~/runs/$1/victory.log; grep "debriefing" ~/runs/$1/victory.log | tail -12 | cut -c1-120
