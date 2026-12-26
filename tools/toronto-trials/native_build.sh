#!/bin/bash
# Compile native_view.cpp with the flags and libraries of test_tile_renderer.
cd /home/user/build
c=$(ninja -t commands test_tile_renderer | grep -E -- '-c .*test_tile_renderer.cpp' | sed 's/^ccache //; s# -MD.*##; s# -include [^ ]*##; s# -Winvalid-pch##')
l=$(ninja -t commands test_tile_renderer | grep -E -- '-o bin/test_tile_renderer' | sed 's/.*-o bin\/test_tile_renderer *//; s/ && :.*//')
$c -o /tmp/native_view.o -c /home/user/workspace/repo/.amp/in/orb-backup/native_view.cpp && /usr/bin/c++ /tmp/native_view.o -o /tmp/native_view $l
