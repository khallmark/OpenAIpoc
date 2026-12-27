#!/bin/bash
# Clicks against the picture for the current checkout. Ends AGREEDONE.
A=/home/user/workspace/repo/.amp/in/orb-backup/street-kit; export OA_MODS=$HOME/private/ref/data/mods-diag
echo module kept
V=near,left,behind,low,lowbehind,lowest
uv run -q --with pillow python -u $A/orders.py corner.save 345; uv run -q --with pillow python -u $A/orders.py ramp-down.save 345
uv run -q --with pillow python -u $A/agree.py corner.save 345 now-corner $V; uv run -q --with pillow python -u $A/agree.py ramp-down.save 345 now-ramp $V
echo AGREEDONE
