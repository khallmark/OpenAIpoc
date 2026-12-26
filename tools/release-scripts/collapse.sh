#!/bin/bash
# Usage: collapse.sh OUT. City collapse in live 3D and Classic, on the city save that play.sh made in OUT.
D=/home/user/workspace/repo/.amp/in/orb-backup
for m in live3d classic; do
  # A fresh shader cache, so the first collapse is timed as a player first meets it.
  mkdir -p $1/shaders-$m; MESA_SHADER_CACHE_DIR=$1/shaders-$m xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/collapse.py $m $1/collapse-$m $1/$m/city.save > $1-collapse-$m.log 2>&1
  echo "exit $?" >> $1-collapse-$m.log
done
echo DONE > $1-collapse-done
