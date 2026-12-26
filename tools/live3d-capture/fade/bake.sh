#!/bin/bash
# bake.sh: the model pack for this checkout, then the "before" captures.
cd /home/user/workspace/repo; export PATH="$HOME/.local/bin:$PATH"; [ -f /tmp/before.done ] && sleep infinity
(uv run tools/bake_live3d.py /tmp/models.dat || python3 tools/bake_live3d.py /tmp/models.dat) > /tmp/bake.log 2>&1; echo "bake exit $?" >> /tmp/bake.log
grep -q "bake exit 0" /tmp/bake.log && for d in mods mods-diag; do cp /tmp/models.dat ~/private/ref/data/$d/live3d/models.dat; done && rm /tmp/models.dat
exec .amp/in/orb-backup/before.sh
