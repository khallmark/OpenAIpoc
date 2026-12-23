# Native renderer review

This directory belongs only to the fork review. The game build ignores it. The preceding commits contain the proposed host hooks, tests and setup instructions. Classic works without either example.

## Try perspective without Live3D

On Linux with Cairo development headers installed, run from the root of the hooks checkout:

```sh
mkdir -p data/mods/probe
cp review/native-renderer/modinfo.xml data/mods/probe/
c++ -std=c++17 -shared -fPIC -I. review/native-renderer/perspective.cpp \
  $(pkg-config --cflags --libs cairo) -o data/mods/probe/tiles.so
./build/bin/OpenApoc --Game.Mods=base:probe --Game.TileRenderer=probe
```

Enter a battle. The [diagnostic](hooks-probe.mp4) uses a pinhole camera, draws discovered map parts as a grid and marks visible units in orange. Move the pointer over the grid and scroll with the arrows. OpenApoc draws the selection brackets using the module's projection. The diagnostic has no City entry and does not implement a playable first-person mode.

## Try the fork renderer

Use a separate checkout of [the tested fork revision](https://github.com/khallmark/OpenApoc/tree/134aef170d3cfac22ae924dc116560c449b7669b) with the native Live3D build dependencies and generated packs. Copy `hooks.cpp` and `hooks.h` from this directory into its `game/ui/tileview/live3d/`. Add `tileview/live3d/hooks.cpp` beside `tileview/live3d/plugin.cpp` in the `OpenApoc_Live3d` target in `game/ui/CMakeLists.txt`. Build that target in the fork. The adapter translates these new hooks to the fork renderer's existing internal API.

Install the resulting `mods/live3d` folder, including `tiles.so`, `modinfo.xml`, `models.dat` and the battle pack, under the host's `data/mods/`. Run the host with `--Game.Mods=base:live3d --Game.TileRenderer=live3d`. Check `log.txt` for an accepted frame in each view. No game data, saves or compiled libraries are included here.

## Compare the same saves

Classic is on the left. Live3D is on the right. The recordings switch views, rotate, zoom, pitch, reset and scroll.

[City recording](hooks-city.mp4)

![City](hooks-city.png)

[Battlescape recording](hooks-battle.mp4)

![Battlescape](hooks-battle.png)
