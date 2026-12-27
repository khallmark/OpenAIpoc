#!/bin/bash
# lights.sh: the six-model view by day and night with the full light and with the cheap light for faded models.
export PATH="$HOME/.local/bin:$PATH"; cd /home/user/workspace/repo; export LIT=1 OA_EXE=$HOME/private/fadehook/OpenApoc
for m in fadefull fade; do for s in w-34 n-34; do OA_MODS=$HOME/private/ref/data/mods-$m python3 -u .amp/in/orb-backup/face.py $m-$s $s.save ${V:-103:13:6}; done; done
