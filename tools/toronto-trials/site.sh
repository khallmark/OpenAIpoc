#!/bin/bash
# site.sh TORONTO_BIN: bake the GLBs from it and put them and the paint into /home/user/site-after
set -e
R=/home/user/workspace/repo
[ "$1" = paint ] || $R/.amp/in/orb-backup/bake_web.sh $1 /tmp/blocks1 /home/user/webbake with-block
[ -d /home/user/site-after ] || cp -r /home/user/site-before /home/user/site-after
[ "$1" = paint ] || cp /home/user/webbake/models/toronto/*.glb /home/user/site-after/models/toronto/
cp $R/tools/city-explorer/wasteland.js /home/user/site-after/wasteland.js
