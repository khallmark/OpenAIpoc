#!/bin/bash
# Bake the battle packs of the "trial" checkout, then open one map there in 3D. Usage: battlemap-old.sh OUT WORD
D=/home/user/workspace/repo/.amp/in/orb-backup; cd /home/user/workspace/trial; export PATH=$HOME/.local/bin:$PATH; M=build/mods/live3d; mkdir -p $M/battle
[ -f $M/battle/58ufo8.bin ] || { nice uv run tools/bake_battle_models.py $M/battle/models.dat && nice uv run tools/bake_battle3d.py data/cd.iso $M/battle; } || exit 1
REPO=$PWD timeout 900 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/onemap.py live3d $1 $2; echo "exit $?"
