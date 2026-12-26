#!/bin/bash
# Compare two order runs. bcmp.sh tb|rt A B
cd ~/private/runs; T=~/workspace/repo/tools/oa_city_compare.py
for k in 1 2; do echo -n "$1 trace $k: "; python3 $T traces $1-$2-$k.trace $1-$3-$k.trace | head -c 900; done
for k in before mid end; do echo -n "$1 save $k: "; python3 $T saves $1-$2-$k.save $1-$3-$k.save | head -c 400; done
