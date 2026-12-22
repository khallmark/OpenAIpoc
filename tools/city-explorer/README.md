# Mega-Primus in 3D

[Explore the city](https://khallmark.github.io/OpenApoc/) in a browser with WebGL 2 and `DecompressionStream`. Pick Novice, Easy, Medium, Hard or Superhuman. Each map shows a different starting layout, not a saved game. Only the selected city downloads.

Drag to pan, right-drag to orbit, scroll to zoom and double-click to focus. On a touchscreen use **Orbit** and pinch to zoom. **Home** fits the city, **R** resets the angle and **F** compares upscaling with point sampling. Try **Jump to → Senate** or **Transfer tower**, then switch to **Mesh** to see the underlying shapes. A link like `?map=4#transfer` opens a landmark directly.

Choose [Sprites](https://khallmark.github.io/OpenApoc/?mode=sprites) for the original city artwork, or [Compare](https://khallmark.github.io/OpenApoc/?mode=compare#9) to slide between sprites on the left and upscaled 3D on the right. Drag the divider or focus it and press the arrow keys. Both views use the classic angle and share pan, zoom and dusk. Choose **Upscaled** to orbit again.

Choose [Twin stacks](https://khallmark.github.io/OpenApoc/#57) to see the reconstructed roof. The red and steel panels use the building's sprite colors. Where the stacks hide the roof, the opposite wing or a matching patch fills in the surface.

Select [Fly](https://khallmark.github.io/OpenApoc/#fly) to ride a Hoverbike or Valkyrie. Drag to steer, use W/S to move, A/D to turn and Q/E to change altitude. **F** toggles Follow, **P** pauses the encounter and **Esc** returns to the city. **Hangar** lets you rotate and inspect all four craft.

Choose **Jump to → Senate**, then **Ground** to explore a Senate mission. Ground uses the nearest mapped landmark within three city tiles and defaults to Police Station elsewhere. These are representative Skirmish layouts, not exact interiors fitted to the city footprint. Click **Mega-Primus** or press **Esc** to return to your city camera.

Browse [48 ground tilesets](ground/README.md), including [Robot Factory](https://khallmark.github.io/OpenApoc/ground/#23/01/3), [Procreation Park](https://khallmark.github.io/OpenApoc/ground/#11/11/3) and [X-COM Base](https://khallmark.github.io/OpenApoc/ground/#37/plan0/4). Drag to rotate, Shift-drag to pan and use the floor buttons to cut away roofs. **Mesh** shows the models without their paint. **Compare** lets you slide between the original sprites and the 3D reconstruction. The URL tracks the tileset, layout and floor.

Select **Characters** on either map to inspect 52 appearances without losing your camera or floor. Press Esc or select the map name to return. Reopen the roster to resume where you left off. The ↗ link opens the selected character in a new tab for sharing. Try [Anthropod in Studio](https://khallmark.github.io/OpenApoc/characters/?view=studio#antrp) to orbit, zoom in and play a walk cycle. See [the roster guide](characters/README.md) for controls and reconstruction details.

## Lighting and replays

Choose **Weapons** on either map to stage one shot. Pick a shooter and weapon, then use **Place** and **Aim** on the map or enter coordinates. **Frame** centers the shot. Use **Muzzle**, **Impact** or the time slider to inspect the light on nearby surfaces. **Reset** restores the scene. Press **Esc** to close the playground.

Open [Battle](https://khallmark.github.io/OpenApoc/?map=1&battle=1&t=14&cam=close) to pause the city replay at 14 seconds. Select **Before** to compare the same frame without damage. **Dynamic** shows time and weather controls. **Current** returns to fixed lighting. In [Ground](https://khallmark.github.io/OpenApoc/ground/#02/plan0/2), select **Fire** to start a repeatable scene. This browser demo uses the mesh-order-independent replay timeline. Use the original preview build and matching render packs to reproduce older recordings.

## Vehicles

Select [Vehicles](https://khallmark.github.io/OpenApoc/#vehicles) to inspect the four flight models and return directly to the city. The full 33-vehicle loadout viewer uses a private catalog. To add it to the hangar, first build the public version below, then run these commands from `tools/city-explorer` with your own CD. Serve only on loopback and never upload `build/private`.

```sh
cp -R _site build/private
mkdir build/private/vehicles
cp vehicles/*.js vehicles/index.html vehicles/style.css build/private/vehicles/
uv run vehicles/assemble.py /path/to/cd.iso --output build/private/vehicles/data
node vehicles/bodies.js > build/bodies.json
uv run vehicles/carve.py build/private/vehicles/data --bodies build/bodies.json
sed 's|<div id="fittings">|&<a class="bar" style="color:#ffce87" href="vehicles/">All 33 vehicles</a>|' _site/index.html > build/private/index.html
python3 -m http.server --directory build/private --bind 127.0.0.1 8000
```

## Run the public version locally

With Node.js 24 and Python 3, run these commands from `tools/city-explorer`. Use a new output directory on each build.

```sh
FULL_VIEWER=1 node pages.mjs scenes _site
python3 -m http.server --directory _site --bind 127.0.0.1 8000
```

The first build downloads [city and character artwork](https://github.com/khallmark/OpenApoc/releases/tag/viewer-assets-v1) and [Ground renders](https://github.com/khallmark/OpenApoc/releases/tag/viewer-ground-v4). It verifies each archive's SHA-256 before extraction. To reuse the extracted files, run `node pages.mjs scenes build/site build/viewer-ground-v4-ground-full build/viewer-assets-v1-city-sprites build/viewer-assets-v1-characters` and serve `build/site`. For an offline preview without sprite comparisons or characters, omit `FULL_VIEWER=1` and use the reduced scenes in Git.

In **Settings → Pages**, select **GitHub Actions** as the source. **Publish OpenApoc viewers** builds viewer pull requests, then deploys only `_site` when viewer changes land on `develop` or you run the workflow manually on `develop`. If a download fails or its checksum changes, the build stops and the previous deployment stays online. Removing a release does not unpublish the site.

## What's public

The WebGL viewer comes from [OpenApoc](https://github.com/khallmark/OpenApoc). The city scenes contain exterior shapes, placements, reduced day and dusk colors sampled per face, a minimap boundary and camera presets. Ground scenes contain triangles, draw batches and placements. Git stores half-resolution RGB555 materials. The separate full release includes full-resolution RGBA textures with the original sprite artwork and drawing order. Anything rendered by a browser can be copied. Neither build includes the CD image, original map files, collision tables, executables or building records. Some hidden faces are inferred from symmetry. The flight demo runs independently of OpenApoc and uses the skyline for clearance.

## Rebuild geometry privately

Viewer and shader changes need only the public build above. To change reconstruction rules, use your own game CD image, [uv](https://docs.astral.sh/uv/) and Node locally. Only run the validator and baker on a page you built yourself: they execute the model code in it.

```sh
uv run assemble.py /path/to/cd.iso
node validate.mjs
node bake.mjs build/city-explorer/index.html build/review
cp scenes/ground-*.bin build/review/
node pages.mjs build/review build/preview '' build/review
```

Never serve or upload `build/city-explorer/index.html`. It contains original data for the offline projection and voxel diagnostics. Serve only `build/preview` to review the new scenes. After review, replace only the five `scenes/city-*.bin` files. GitHub Actions never needs access to the source material.

The code is licensed under GPL-3.0 (see LICENSE). This is an unofficial fan project. Original game art and trademarks belong to their respective owners.
