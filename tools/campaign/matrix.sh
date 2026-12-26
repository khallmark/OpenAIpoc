#!/bin/bash
R=$(cd "$(dirname "$0")/../.." && pwd)
# matrix.sh <tag> : the same skirmishes, three at a time
T=$1; B=$R/tools/campaign; O=~/runs/mx-$T; rm -rf $O; mkdir -p $O
P=17910
for row in 0 5 12 20 30 45; do for f in "anthropod=10 spitter=4 brainsucker=4" "skeletoid=8 popper=4 megaspawn=1"; do
 a=""; for x in $f; do a="$a --alien $x"; done
 n=r$row-${f%%=*}; P=$((P+1))
 echo "$O/$n $P $row --seed 7 --budget 400 $a"
done; done | xargs -P3 -L1 bash -c 'timeout 600 '$B'/skirm.sh $0 "$@" > $0.log 2>&1' 
