# Tactical roster

Visit `characters/` in the [full browser build](../README.md), or follow **Open there** above an old character on the **Models** page. Compare the 52 appearances with the original sprites and illustrations. **Studio** focuses on a single character. Use the arrows to browse. Drag to orbit, scroll or pinch to zoom, and Shift-drag or use two fingers to pan. On narrow screens select **Compare** to show the reference.

## Ground adapter

`tools/bake_ground_armour.mjs` and `tools/check_ground_fx.mjs` import `createGroundCharacter` from `characters/ground.js`. It uses the local Three.js module and solid suit colours, with no renderer, network requests or private inputs. Create one rig per suit: `xcom2` (Megapol), `xcom3` (Marsec) or `xcom4` (Disruptor).

```js
const rig = createGroundCharacter("xcom3");
const triangles = [];
rig.update({ phase: Math.PI / 4, swing: 0.67 }, (a, b, c, rgb) => {
  triangles.push([a, b, c, rgb]);
});
rig.dispose();
```

Each point is `[x,y,z]` in 24 × 24 × 20 Ground units. Colour is packed `0xRRGGBB`. Cache the local triangles by suit, phase and swing, then rotate and translate them per instance. Points are shared within a pose and remain valid after subsequent updates. Alternatively, pass `x,y,z` (feet) and `yaw` (radians from +X toward +Y) to `update` for world coordinates. All fields default to zero. The right palm is at `[3.5,1.2,8.9]`; Ground supplies any held item.

Phase spans 0 to 2π per cycle. Use swing 0 for idle or `item.clip.swing` from the catalogue for walking. Advance `80 * Math.sin(swing) * (15 / 53) * Math.sqrt(8 / 3)` horizontal units per cycle to keep the planted foot stationary. One cycle covers 23.6432 units for Megapol, 22.9795 for Marsec and 24.7815 for Disruptor. A fixed tile per cycle causes sliding. Run `node ground.test.mjs` here to verify the adapter without assets.

## Rebuild the art privately

Reconstruction requires the original `cd.iso` plus `data/imagepacks` and `data/animationpacks` from an OpenApoc extraction. Keep the original files, working directory and raw `site/` private. The Pages builder selects only the runtime artwork and catalog.

From that working directory, with uv and Node 22.12+ (tested on Linux CPU):

```sh
src=/path/to/OpenApoc/tools/city-explorer/characters
uv venv --python 3.12
. .venv/bin/activate
uv pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cpu
uv pip install numpy scipy scikit-image pillow pycdlib spandrel==0.4.2 opencv-python-headless
base=https://github.com/xinntao/Real-ESRGAN/releases/download
curl -fLO "$base/v0.2.5.0/realesr-animevideov3.pth"
curl -fLO "$base/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth"
OPENBLAS_NUM_THREADS=1 python "$src/bake.py"
python "$src/motion.py"
npm install --prefix . three@0.170.0
cp node_modules/three/build/three.module.min.js "$src/index.html" "$src/style.css" "$src/viewer.js" "$src/rig.js" "$src/unpack.js" "$src/studies.js" "$src/aliens.js" site/
OPENBLAS_NUM_THREADS=1 python "$src/portraits.py"
# Supply the private painted sheets separately. They are not on the CD.
python "$src/turnaround.py" front.png rear.png suits.png creatures.png backs.png upper.png lower.png city.png
OPENBLAS_NUM_THREADS=1 python "$src/encyclopedia.py"
OPENBLAS_NUM_THREADS=1 python "$src/repaint.py" painted-{0..7}.png
python -m http.server --bind 127.0.0.1 --directory site 8147
```

## Painted roster

**Painted** covers the remaining 33 entries in tactical idle and available cycles. Neural and Scale2x return to the original sprite hulls. Clay and Wire inspect whichever geometry was selected. Separate stance frames still use sprite hulls. Run `repaint.py --guides` to regenerate the eight input grids from the neural sprite atlases. Paint each grid separately and supply the sheets in guide order. The rows are front, profile and rear. Missing directions repeat the first available drawing. The armour and alien sheets also used corresponding UFOpaedia crops as visual references.

For 34 humanoids, `repaint.py` fits rounded cross-sections to the front, reflected rear and profile outlines at the height of the original tactical mesh. For the other 15 entries it fits the paint to the original sprite outlines via optical flow and retains their tactical meshes. Each vertex stores four UV pairs and visibility weights computed in the neutral pose. The opposite profile mirrors the side view. Thin appendages, surfaces hidden in every view and the reverse of single-view units remain estimates. These reconstructions use the existing gait and lattice animations, not individual bone rigs.

## Alien illustration poses

Choose **Static plate** to compare the older illustration sculpts with the rigs. `encyclopedia.py` segments 12 PCX crops. Ten provide static poses for 12 entries. Egg and Chrysalis pairs share illustrations. Hand-placed volumes and local brightness relief estimate depth inside each silhouette. The viewer blends the 4× AnimeVideo restoration with inferred rear paint by surface normal. The fifth attachment uses a 5 × 2 grid of rear projections at 40 × 50 units per cell. Crops truncate some limbs. These static meshes use the illustration scale, not the map scale. Choose Idle to return to the rig.

## Articulated armour and alien studies

All 15 alien appearances and three suits (Megapol, Marsec and Disruptor) use rigs in Idle and Cycle. `aliens.js` adds four walkers, two segmented worms, Queenspawn tentacles, Micronoid lobes and paired egg and Chrysalis variants. The upper and lower sheets each give five creatures four views. Both variants of each pair share paint. The eggs have static source sprites, so their pulse is inferred. The gun stays static.

`createStudies(renderer, [key])` loads a subset. Call `models[key].update(phase, clip?.swing ?? 0.44, 0, false)` with phase in radians for motion, then `dispose()` on each model when finished. Omit the key list to load all 19.

## City scale and collision heights

Overspawn (`over`) uses `UFODATA/OVER-A` and `OVER-B`, the city palette and eight directional cycles from `OVER-.AD/UA/UF`. The legs stay fixed in this source sequence. The rig adds a procedural stride. `08VRSPWN.PCX` supplies the raised-claw pose. The eighth paintover fills in other angles. City and tactical sprites use different scales. The inspector frames each subject individually.

`collisionHeight` reads ISO `UFO2P.EXE` AgentTypeData at file 0x155574, stride 106, field +60 (0x156374 table in `UFO2P4.EXE`). Agent 0 is 32, Megaspawn 43 is 70. These are collision values, not anatomical measurements. Overspawn is vehicle index 0x21 (movement type 2), immediately after the named vehicles, at file 0x18ACCA or 0x18BACA in the 4 build. Its +6 dimensions are 1 × 1 × 3; +38 is 44 city units, or 2.75 vertical city tiles at 16 units per level. Do not compare 44 directly with 32.

**Articulated** opens the illustrated pose. Drag to orbit, choose Clay or Wire to see the shape without paint, and use Reset to return to the illustration. Select a facing or toggle the reference to switch to the tactical stance. Play cycle moves the same parts on a hierarchy of rigid bones. Neural and Scale2x switch back to the sprite-derived hull.

`portraits.py` reads the CD's `XCOM3/UFOPAEDI/ARMOUR1.PCX` through `ARMOUR3.PCX` and `12SKELTD.PCX`. `12AUTOPS.PCX` also informed the split legs. The actual artwork occupies only part of each 640 × 480 page. The right panel shows a native 329 × 417 crop.

After changing geometry or the portrait pose, **copy `studies.js` and rerun `portraits.py`**. Node projects the model's triangles in the illustration pose. Landmark pairs initialize a thin-plate spline, then 13 boundary-fitting passes adjust a 117 × 117 grid of XY displacements. The viewer applies this as a pose-specific corrective shape in each part's local space, preserving depth. It binds restored artwork to surfaces visible from the illustration camera, using the depth buffer to exclude hidden parts. Other surfaces use relief samples and inferred materials. A close match from this camera doesn't establish the original depth, back view or motion.

The first two paintovers cover Megapol and Skeletoid. The third combines four views per suit, Marsec above Disruptor. The fourth shows the Anthropod above the Brainsucker. They use neutral WebGL renders, tactical sprite strips and PCX crops as references. Repaint after changing the neutral rig. Use a 40 × 60 orthographic frame (60 × 60 for the fourth sheet) at 6° elevation, yaw 0°, 45°, 180° and 90° in atlas order. Brainsucker uses four legs and a phase-driven gait instead of the tactical deformation grid.

`turnaround.py` removes the studio backdrop. The shader mirrors the positive-X half in neutral coordinates, rejects hidden surfaces using four depth maps and blends by surface orientation. These coordinates stay fixed through the walk. The illustrated pose still gives the PCX priority wherever visible. Surfaces hidden from all cameras fall back to the material swatches.

## Tactical sprite reconstruction

`assemble.py` follows `framework/apocresources/pck.cpp` for RLE1 and BLK sprites and `tools/extractors/extract_agent_types.cpp` for body parts. The 108 `unitImagePackPaths` entries combine into 4 X-COM suits, 16 alien entries (including the gun pack), 24 civilians and 7 faction looks. The scientist covers three staff roles. Corporate and political roles reuse existing art. Shadows and held items are separate from the character packs.

`bake.py` samples idle and selected movement and stance frames. It projects each part's silhouette into a volume, balances inconsistent outlines, and extracts a triangle surface. The two Chrysalis variants and the Micronoid have one distinct view per pose, so their depth comes from distance to the outline. The Queenspawn's five drawings reuse a fixed body while the tentacles move. These and the small worms are the least constrained.

`restore.py` verifies the two Real-ESRGAN checkpoints and runs them offline. AnimeVideo v3 on black and white backgrounds estimates edge coverage. The original mask constrains it. Anime 6B contributes 56% of the color to retain fine lines. The bake adjusts vertices using the resulting contours and shallow relief, then saves 4× textures. Clear `restored/` after changing the networks or blending: the cache hashes only input pixels.

`motion.py` adds 49 cycles to the catalog (48 tactical plus Overspawn) and exports original frames for scrubbing. For sprite hulls, `rig.js` uses a stride-based gait for 40 entries and interpolates a fitted deformation grid for nine others. The viewer deforms the idle mesh with its paint attached. Motion, timing and depth are estimates. Both egg variants have an inferred articulated pulse and a static source sprite. The alien gun has no cycle.

Multiworm and Queenspawn have unequal directional sequences. Rebuild `catalog.json` and both `*-cycle.png` sheets together with `motion.py`. `clip.length` counts rows in the atlas and samples in the 3D grid. `clip.facingLengths` gives the original frame counts in `poses.Idle.ids` order. Sample each reference at the same fractional phase, ignoring padding. The browser marks shortened directions in the older v1 sheets as **Truncated**.

To check pose changes and cycle wrap, copy `roster.test.js` alongside the privately rebuilt viewer. In a fresh standalone tab, wait for the first character to load and run `await import('./roster.test.js')` in the browser console. The test selects Marsec, Multiworm and Queenspawn, checks camera retention and explicit reset, then scrubs all 13 alien directions through their final frame and back to the first. A mismatch between the catalogue dimensions and the loaded sheet stops playback with an error.

The binary for each pose stores `count` little-endian float32 XYZ triples followed by `triangles` little-endian uint32 index triples. As in `xcomapoc-3d-map/ground/renderer.js`, tiles are 24 × 24 × 20 with Z up. The lowest point is at zero. The viewer changes axes for Three.js, uses the ground camera's orthographic scales and light direction, and adds fill for inspection. It doesn't modify the ground renderer.

Each angle button snaps to the source pitch of 30°. The right panel shows the nearest original drawing. Neural and Scale2x (two successive 2× passes) project the adjacent facings onto the same mesh and blend between them. Painted shading remains in the texture, and details can double between angles. Clay and Wire show the underlying shape without the art.
