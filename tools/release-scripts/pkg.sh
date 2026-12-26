#!/bin/bash
# Usage: pkg.sh PACKAGE OUT. Prepares 3D battles and plays an unpacked Linux download.
D=/home/user/workspace/repo/.amp/in/orb-backup
cp /home/user/workspace/play/data/cd.iso $1/data/cd.iso
export HOME=$2-home; unset XDG_DATA_HOME; mkdir -p $HOME
(cd / && time $1/prepare-3d-battles.sh $1/data/cd.iso) > $2-prepare.log 2>&1
for m in live3d classic; do
  PKG=$1 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/play.py $m $2/$m > $2-$m.log 2>&1
  echo "$m exit $?" >> $2-$m.log
done
echo DONE > $2-done
