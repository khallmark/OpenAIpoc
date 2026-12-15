# Mega-Primus 3D prototype

Use the browser to explore all five starting cities, from Novice to Superhuman.
Use **V** in OpenApoc to explore the current city's scenery with the native
renderer. Both read the player's game data. Neither changes the simulation.

## Build both views

Follow the [local build guide](../../docs/local-development.md) with the
original `cd.iso` at `data/cd.iso` or set `-DCD_PATH=/absolute/path/to/cd.iso`
when configuring CMake. Leave `BUILD_EXTRACTOR` on. The optional target also
needs [uv](https://docs.astral.sh/uv/) and Node.js 20 or later. The first run
of uv downloads NumPy and pycdlib.

```sh
cmake --build build --target city-prototype
```

This builds OpenApoc, runs the data extraction target and generates and checks
`build/city-explorer/index.html`. Open that file directly in a browser with
WebGL 2 and `DecompressionStream`. **Keep the generated file private.** It
embeds the map, sprites, masks and palettes. Normal game builds need neither
the page nor the web tools.

## Fly through the browser city

Select **Fly** or open `#fly` to ride the Hoverbike or Valkyrie. **Follow**
tracks the contact from the selected vehicle. Each craft keeps its own
preferred flight level and attack mode. The instrument panel shows the
actual level, which can differ while climbing, dodging or clearing a roof.
Changing either order returns control to the AI.

The browser runs a four-craft encounter at 144 simulation ticks per second.
Movement follows `FlyingVehicleMover` in `game/state/city/vehicle.cpp`;
`vehiclemission.cpp` supplies the altitude bias, engagement distances and
six-candidate sidestep. Aggressive closes in, Defensive keeps more distance,
and Evasive holds fire. All four types have positive aggressiveness, so all
can dodge. Levels 3, 6, 9 and 12 center at 40, 88, 136 and 184 viewer units.

This is an independent simulation, not a running OpenApoc battle. It uses
bounded routes and the rendered skyline instead of native voxel collision.
It treats the space beneath elevated tracks as blocked. Contact flashes and
incoming threats are illustrative. There is no damage or scripted victory.

Open **Hangar** to suspend the encounter and inspect the four craft. Drag
or use the arrow keys to rotate, scroll to zoom, or select **Underside** to
see the equipment. **Esc** returns to flight with the same pause state.
During flight the viewer adjusts resolution, lighting, view distance and
mesh detail to frame time. Pause for full detail.

The meshes follow the city sprites (`SAUCER.PCK` frames 7–12, 447, 503 and
559), equipment wireframes and Ufopaedia illustrations (`03UFO-F`, `12BIKE2`,
`22STARFR` and `17HAWK`). The loadouts use the default equipment from the
CD vehicle records, not a particular save. The equipment screen gives a
plan view. Mounting depth and hidden surfaces are estimates. The viewer
does not include the source illustrations.

Drag to steer or use **A/D** to turn, **W/S** to move, and **Q/E** to descend
or climb. On touch screens, hold **Go**, **Back**, **Up**, or **Down**. Climb
to cross a roof or a raised track: clearance uses the highest surface below
you. **P** pauses the other craft while you look around, **F** resumes AI
flight, and **Esc** returns to your previous camera and rendering mode.

## Compare a landmark

Choose **Jump to → Twin stacks**. Drag to pan, right-drag to orbit and tilt,
scroll to zoom, or double-click to focus. On touch screens select **Orbit**
to rotate with one finger and pinch to zoom. **R** restores the isometric
angle. **Home** fits the entire city.

- **Upscaled** and **Filled** use the same geometry. Press **F** to compare
  edge filtering with pixel sampling. **Lighting** affects projected surfaces
  and custom geometry together. **Dusk** changes the palette.
- **Mesh** isolates the reconstructed shapes. **Voxels** shows the source
  occupancy. **Projection** shows sprite paint on that occupancy, with gaps
  in grey. Projection is a diagnostic, not the original 2D renderer.

The offline browser builds `CITYMAP1` through `CITYMAP5` from the ISO, not from a save.
Select a difficulty or append `?map=1` through `?map=5` to the URL. It combines
exposed voxel faces with hand-authored shape rules for recurring structures,
using sprite pixels, rotated neighbours and symmetry for unseen sides. Those
sides are estimates. No finished city mesh is stored in the repository.

The [native controls](../../README_HOTKEYS.md#3d-city-explorer) operate on
a paused snapshot. Both renderers build detailed modules, filter the paint and
light the scene. With `ENABLE_TESTS=ON`, `city-prototype` also runs the
[native comparison](../../docs/solutions/2026-12-15-city-explorer-parity.md)
for all five starting layouts. The native landmark presets target Novice.

## Build a shareable viewer

The [standalone mirror](https://github.com/khallmark/xcomapoc-3d-map) builds
its Pages site from five precomputed scenes. To preview the same export locally
after assembling the private page, use a fresh site directory:

```sh
node tools/city-explorer/bake.mjs build/city-explorer/index.html build/scenes
node tools/city-explorer/pages.mjs build/scenes build/public-city
```

Serve only `build/public-city` over HTTP. The browser fetches one scene at a
time. Exterior geometry, placements and reduced day and dusk colors are public
and can be copied. The offline page, raw sprites, collision masks and building
records stay local. Projection and Voxels require those inputs and are omitted
from the public controls. Never upload the offline HTML or serve `build` itself.

## Iterate on the browser view

From the repository root, rebuild just the page and run its geometry, picking,
transit, vegetation and paint checks with:

```sh
uv run tools/city-explorer/assemble.py data/cd.iso
node tools/city-explorer/validate.mjs
```

Only validate locally built pages. The checker runs the page's model code in
Node, without WebGL. Check the shaders and controls in the browser separately.
