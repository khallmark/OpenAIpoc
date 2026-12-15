# Mega-Primus 3D prototype

Use the browser to inspect the detailed reconstruction of the starting city.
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

The browser builds `CITYMAP1` from the ISO, not from a save. It combines
exposed voxel faces with hand-authored shape rules for recurring structures,
using sprite pixels, rotated neighbours and symmetry for unseen sides. Those
sides are estimates. No finished city mesh is stored in the repository.

The [native controls](../../README_HOTKEYS.md#3d-city-explorer) operate on
a paused snapshot. The C++ renderer currently draws the voxel surface and
filled projections. The detailed modules, filtering and lighting are ahead in
the browser. See the [baseline comparison](../../docs/solutions/2026-12-15-city-explorer-parity.md)
for the camera and measurement method.

## Iterate on the browser view

From the repository root, rebuild just the page and run its geometry, picking,
transit, vegetation and paint checks with:

```sh
uv run tools/city-explorer/assemble.py data/cd.iso
node tools/city-explorer/validate.mjs
```

Only validate locally built pages. The checker runs the page's model code in
Node, without WebGL. Check the shaders and controls in the browser separately.
