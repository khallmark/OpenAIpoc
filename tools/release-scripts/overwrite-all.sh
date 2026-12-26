#!/bin/bash
cd /home/user/workspace/repo
for m in inplace:17611 rename:17612; do xvfb-run -a -s '-screen 0 1280x960x24' .amp/in/orb-backup/overwrite.sh ${m%%:*} ${m##*:} > /tmp/ovw-${m%%:*}.log 2>&1; done
touch /tmp/ovw-alldone; sleep infinity
