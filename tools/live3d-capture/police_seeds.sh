#!/bin/bash
# Run the scratch police test over 40 seeds and tally flyers against the result.
cd ~/oa-develop; export D=$PWD/data/mods/base; export B=$1
run(){ out=$(SCRATCH_SEED=$1 $B --OpenApoc.NewFeature.RngSeed=$1 --Framework.Data=$PWD/data --Framework.CD=$HOME/private/ref/cd.iso $D/data/submods/org.openapoc.base/difficulty0 $D/base_gamestate 2>&1); r=$?
 echo "$(echo "$out" | grep -ao 'SCRATCH.*' | head -1) exit=$r $(echo "$out" | grep -a 'test_police_patrols()' | grep -ao 'opening.*\|expected.*\|lost.*\|hourly.*\|reserve.*' | head -1)"; }
export -f run; seq 1 ${2:-40} | xargs -P 8 -I{} bash -c 'run {}' | sort | uniq -c
