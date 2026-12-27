#!/bin/bash
# heap_check.sh TAG BINARY SEEDS...: reload the mid-route save with buildings at shuffled
# addresses (0 is the plain allocator) and compare every run with the plain one.
cd /home/user/workspace/repo; T=$1; export OA_BIN=$2; shift 2; O=$HOME/private/runs; port=17340
for s in 0 $*; do
  n=$T-shuffle$s; [ $s = 0 ] && unset OA_PRELOAD || export OA_PRELOAD=$HOME/private/shuffle.so OA_SHUFFLE=$s
  python3 .amp/in/orb-backup/road.py $n --load $O/classic-a-6223218.save --no-order --until 6239400 --port $port > /tmp/$n.txt 2>&1 &
  port=$((port+1)); sleep 15
done
wait
for s in $*; do echo "plain | shuffle $s"; python3 tools/oa_city_compare.py traces $O/$T-shuffle0.trace $O/$T-shuffle$s.trace | cut -c1-500 | head -8; python3 tools/oa_city_compare.py saves $O/$T-shuffle0-6239400.save $O/$T-shuffle$s-6239400.save | cut -c1-300; done
echo DONE
