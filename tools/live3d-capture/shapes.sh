#!/bin/bash
# Compare the game's City shapes (C++) with the web's (JS), all five maps. Original data stays in ~/private.
cd /home/user/workspace/repo; A=~/private/runs/audit; mkdir -p $A
uv run tools/city-explorer/assemble.py ~/private/ref/cd.iso --output $A/now.html
mkdir -p $A/old; git archive cff61245e tools/city-explorer tools/check_city_explorer.mjs | tar x -C $A/old
uv run $A/old/tools/city-explorer/assemble.py ~/private/ref/cd.iso --output $A/old.html
cmake --build ~/oa-build --target test_city_explorer -j8 > /tmp/shape-build.log 2>&1; echo build $?
for v in old now; do echo "== $v"; node tools/check_city_explorer.mjs $A/$v.html ~/oa-build/bin/test_city_explorer; done
echo SHAPESDONE
