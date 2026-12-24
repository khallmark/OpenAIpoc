#!/bin/bash
# reload_check.sh TAG BINARY: play past the first Megapol pick, straight and from the mid-route save.
# Two starts at once crashed while reading options, so stagger them.
cd /home/user/workspace/repo; export OA_BIN=$2; O=$HOME/private/runs
P="python3 .amp/in/orb-backup/road.py"
[ "$3" = straight-only ] || { $P $1-reload --load $O/classic-a-6223218.save --no-order --until 6242000 --port 17332 > /tmp/$1-reload.txt 2>&1 & sleep 25; }
$P $1-straight --fence 6223218 --until 6242000 --port 17331 > /tmp/$1-straight.txt 2>&1 &
while pgrep -f "road.py $1-" >/dev/null; do sleep 1; done; cat /tmp/$1-reload.txt /tmp/$1-straight.txt
# The straight run also covers the updates before the save.
python3 - $O/$1 <<'PY'
import sys
b=sys.argv[1]; r=open(b+'-reload.trace').read().splitlines(); s=open(b+'-straight.trace').read().splitlines()
t=r[0].split()[0]; i=next(k for k,l in enumerate(s) if l.split()[0]==t)
open(b+'-tail.trace','w').write('\n'.join(s[i:])+'\n'); print('compare from',t)
PY
python3 tools/oa_city_compare.py traces $O/$1-tail.trace $O/$1-reload.trace; echo "traces exit $?"
python3 tools/oa_city_compare.py saves $O/$1-straight-6242000.save $O/$1-reload-6242000.save; echo "saves exit $?"
echo DONE
