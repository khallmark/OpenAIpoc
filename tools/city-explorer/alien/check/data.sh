#!/bin/bash
# data.sh: private game data and the 3D vehicle pack. Log: /tmp/logs/data.log
cd /home/user/workspace/repo; mkdir -p /tmp/logs; exec > /tmp/logs/data.log 2>&1; set -x
G=~/private/game; mkdir -p $G ~/private/runs; [ -d $G/data ] || cp -a data $G/data
~/oa-build/bin/OpenApoc_DataExtractor --Framework.CD=$HOME/private/ref/cd.iso --Framework.Data=$G/data --Extractor.output=$G/data --Extractor.extract=all --Config.Save=0 --Logger.dialogLevel=0 | tail -5; echo "extract exit ${PIPESTATUS[0]}"
mkdir -p $G/data/mods/live3d
uv run tools/bake_live3d.py $G/data/mods/live3d/models.dat | tail -3; echo "models exit ${PIPESTATUS[0]}"
cp ~/oa-build-o2/mods/live3d/{tiles.so,modinfo.xml,toronto.bin} $G/data/mods/live3d/
ls -la $G/data/mods/live3d; echo DATADONE
