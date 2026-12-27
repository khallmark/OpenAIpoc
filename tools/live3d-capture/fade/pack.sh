#!/bin/bash
# pack.sh: rebake the models, share them with the test module, then rebuild that module.
cd /home/user/workspace/repo; export PATH="$HOME/.local/bin:$PATH"; rm -f /tmp/pack.done
uv run tools/bake_live3d.py ~/private/ref/data/mods/live3d/models.dat; echo "pack exit $?"
cp ~/private/ref/data/mods/live3d/{models.dat,modinfo.xml} ~/private/ref/data/mods-diag/live3d/
.amp/in/orb-backup/diag.sh; echo "diag exit $?"
cmake --build ~/oa-build --target test_tile_renderer test_city_explorer -j2 2>&1 | tail -2
ctest --test-dir ~/oa-build -R 'test_tile_renderer|test_city_explorer' --output-on-failure
echo DONE > /tmp/pack.done; sleep 5
