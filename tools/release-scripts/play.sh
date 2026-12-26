#!/bin/bash
# Usage: play.sh OUTDIR. Plays 3D, then Classic.
D=/home/user/workspace/repo/.amp/in/orb-backup
for m in live3d classic; do
  xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/play.py $m $1/$m > $1-$m.log 2>&1
  echo "$m exit $?" >> $1-$m.log
done
echo DONE > $1-done
