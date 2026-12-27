#!/bin/bash
# Install the 3D module without touching the file a running game has mapped.
D=~/private/ref/data/mods/live3d
for f in tiles.so modinfo.xml; do cmp -s ~/oa-build-o2/mods/live3d/$f $D/$f || { cp ~/oa-build-o2/mods/live3d/$f $D/$f.new && mv $D/$f.new $D/$f; }; done
