#!/bin/bash
# verify-fade.sh: clicks, orders, Classic comparison, collapse and pause for the commit in the checkout. Build first, then run games.
export PATH="$HOME/.local/bin:$PATH"; cd /home/user/workspace/repo; B=.amp/in/orb-backup; R=$HOME/private/ref/data
echo "## diag"; bash $B/diag.sh
for s in w-34 f-gate f-hall f-tower f-walk t-0 t-1 t-2 t-3 t-4 t-5 t-6 t-7 t-8 t-9; do echo "## clicks $s"; FOLLOW=1 OA_MODS=$R/mods-diag timeout 1500 python3 -u $B/agree.py $s.save 345 fade-$s near,low,right,lowest; done
echo "## orders"; timeout 2400 python3 -u $B/orders.py corner.save 345
echo "## simfollow"; timeout 1500 python3 -u $B/simfollow.py
echo "## simsame"; timeout 1500 python3 -u $B/simsame.py
echo "## fall"; timeout 900 python3 -u $B/fall3.py fade-new 0 15 6 103,89.5,2.3
echo "## pause"; timeout 900 python3 -u $B/pause.py fade-new 45 15 6 790 478
