#!/bin/bash
# One full round, once the round before has finished. Usage: next.sh BEFORE OUT REF
D=/home/user/workspace/repo/.amp/in/orb-backup
until [ -f $1-after-done ]; do sleep 5; done
$D/round-at.sh $2 $3; $D/collapse.sh $2; $D/after.sh $2
