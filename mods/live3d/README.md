# Live 3D

Draws the City in 3D from any angle. It is a separate library: the game knows only the
[map renderer interface](../../examples/maprenderer/README.md), and without this module it
draws the Classic map as before. Battlescape and any city this module does not know stay
Classic.

```sh
cmake -S mods/live3d -B build-live3d -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build-live3d
OpenApoc --Game.MapRenderer=$PWD/build-live3d/live3d/maprenderer.so
```

The path must be absolute. The build needs Node, uv, SDL2, Boost, EGL and GLES3. On macOS,
point `-DANGLE_DIR` at a folder with ANGLE's `include` and `lib`.

The models and shaders stay in `tools/city-explorer` on `develop`. The build takes them from
the commit in `LIVE3D_LIBRARY_REVISION` and bakes them into the build folder, so this folder
holds no copy.

| Key | Action |
| --- | --- |
| Q, E | turn |
| R, F | tilt |
| wheel | zoom |
| T | Classic angle and size |
| G | Classic map and back |
| L | light by the clock, or Classic colors |
| K | clear, rain, storm |

Not here yet: Battlescape, perspective and first person, fading what hides a followed craft,
gates that react to a crossing, muzzle flashes that follow the aim, and damage to the ruins
outside the wall.
