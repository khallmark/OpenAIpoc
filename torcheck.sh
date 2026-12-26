#!/bin/bash
# torcheck.sh: export the ruins again in ~/wt3 and say whether the committed files come out the same.
cd ~/wt3; until grep -q "DATATEST DONE" /tmp/datatest.log; do sleep 3; done
rm -f tools/city-explorer/models/toronto/{map-?,shared}.glb
node --max-old-space-size=5500 tools/city-explorer/toronto-bake.mjs ~/private/tor/n tools/city-explorer/scenes/toronto.bin; echo "bake $?"
ls tools/city-explorer/models/toronto; git status --short tools/city-explorer; echo TORCHECK DONE
