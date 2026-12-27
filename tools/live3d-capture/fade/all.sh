#!/bin/bash
# all.sh: rebuild game, module and test module, then the two tests.
cd /home/user/workspace/repo; export PATH="$HOME/.local/bin:$PATH"; rm -f /tmp/all.done /tmp/oa-build-b.log
.amp/in/orb-backup/b.sh; .amp/in/orb-backup/diag.sh > /tmp/diag.log 2>&1
cmake --build ~/oa-build --target test_tile_renderer test_city_explorer -j2 > /tmp/tests-build.log 2>&1; echo "tests build $?"
ctest --test-dir ~/oa-build -R 'test_tile_renderer|test_city_explorer' --output-on-failure
echo DONE > /tmp/all.done; sleep infinity
