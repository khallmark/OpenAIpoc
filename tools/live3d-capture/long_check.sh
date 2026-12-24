#!/bin/bash
# long_check.sh TAG BINARY UNTIL SEEDS...: like heap_check.sh, over a longer stretch.
cd /home/user/workspace/repo; T=$1; export OA_BIN=$2; U=$3; shift 3; O=$HOME/private/runs; port=${PORT:-17360}
for s in 0 $*; do
  n=$T-long$s; [ $s = 0 ] && unset OA_PRELOAD || export OA_PRELOAD=$HOME/private/shuffle.so OA_SHUFFLE=$s
  python3 .amp/in/orb-backup/road.py $n --load $O/classic-a-6223218.save --no-order --until $U --port $port > /tmp/$n.txt 2>&1 &
  port=$((port+1)); sleep 12
done
wait
for s in $*; do echo "plain | shuffle $s"; python3 tools/oa_city_compare.py traces $O/$T-long0.trace $O/$T-long$s.trace | cut -c1-500 | head -8; done
echo DONE
