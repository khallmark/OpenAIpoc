# Map renderers

An optional native library can draw the City or Battlescape map in place of the
Classic tiles. The game still draws markers, forms and the cursor over it, and still
decides what every click does. The [floor plan example](plan.c) draws a skewed grid
with a color for each kind of tile and a dot for each vehicle, unit, item and effect.

```sh
cmake --build build --target OpenApoc plan
./build/bin/OpenApoc --Game.MapRenderer="$PWD/build/plan.so" --Config.Save=false
```

Use the absolute path of `plan.dylib` on macOS or `plan.dll` on Windows. Keypad plus
and minus zoom. Keypad `*` switches between the plan and Classic.

**Only load code you trust.** The library runs with the game's own permissions. No
save or data mod loads it. Without the option the game loads nothing.

## Write a map renderer

Export `openapoc_map_renderer_v1` from [mapframe_api.h](../../game/ui/tileview/mapframe_api.h),
the only header you need. It returns a table of callbacks. Each open map view gets its
own instance, and all calls come from the rendering thread.

The camera is yours. The game asks `project`, `ray` and `scroll` about the image on
screen, so keep the camera of that image until the next `render`. Input that arrives in
between must not change their answers. A frame may ask for a `shot`, such as a stop on a
tour. Show it with a camera of your own making and return to the player's when it ends.

Each frame carries the scene: tiles with their pictures and solid shapes, vehicles,
units, items, shots and hazards. The game leaves out undiscovered tiles, unseen enemies
and the equipment of other owners' vehicles. Build meshes when `partsRevision` changes
instead of on every frame. Everything in the frame is borrowed until `render` returns.

`render` may return `OA_MAP_PREPARING` or `OA_MAP_UNSUPPORTED` to leave a frame to
Classic. `OA_MAP_FAILED`, a wrong size or a stale frame ID ends the module's use for
that view, and the game logs the reason.
