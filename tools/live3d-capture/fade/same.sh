#!/bin/bash
# same.sh: old fade (3974a4f03) and new fade in plain light, the same views; then diffbox.
export PATH="$HOME/.local/bin:$PATH"; cd /home/user/workspace/repo; unset LIT
M=$HOME/private/ref/data; V=${V:-103:13:6,45:20:3,225:12:4}
for s in ${@:-w-34 f-gate f-hall f-tower f-walk t-1 t-3 t-5 t-7 t-9}; do
 [ -f ~/private/runs/face-so-$s/225-12-4.png ] || OA_EXE=$HOME/private/hook/OpenApoc OA_MODS=$M/mods-timing timeout 400 python3 -u .amp/in/orb-backup/face.py so-$s $s.save $V
 OA_EXE=$HOME/private/fadehook/OpenApoc OA_MODS=$M/mods-fade timeout 400 python3 -u .amp/in/orb-backup/face.py sn-$s $s.save $V
 echo "== $s"; python3 .amp/in/orb-backup/diffbox.py ~/private/runs/face-so-$s ~/private/runs/face-sn-$s
done
