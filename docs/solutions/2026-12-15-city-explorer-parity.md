# 3D city explorer: comparing the native and browser models

**V** in Mega-Primus opens a paused scenery snapshot. The C++17 explorer draws
voxel rectangles and custom meshes in a separate GLES3 context with the WebGL
shaders, or on the CPU when GLES3 is unavailable. The classic renderer presents
the resulting image. **Esc** returns to the classic city.

## Compare all five starting layouts

With `ENABLE_TESTS=ON` and the original CD available, run
`cmake --build build --target city-prototype`. The browser validator checks the
landmarks and geometry. `tools/check_city_explorer.mjs` then pipes each private
fixture to `test_city_explorer --compare-js`. The five comparisons matched on
rectangle records, triangle attributes, paint indices, height fields, shadow
ceilings and 1,280 sampled pick rays in the street update. Follow the
[pixel comparison guide](city-pixel-parity.md) to also check the rendered frames
on every prototype build. The public viewer separately quantizes surface colors.

## Check the twin-stack plant from above

Select **Twin stacks** on Novice, then orbit above the pipe. The four stepped
corners mirror each other across the pipe and the midpoint between the stacks.
The three visible fin caps keep their sprite outlines and cyan shading. The
hidden cap borrows the exposed one. Switch to **Mesh** to check that the
central link, fin caps and wing roofs share one height.

The roof uses the original red and steel pixels in projection order. Where a
stack obscures the roof, the opposite wing supplies the missing paint. If both
are hidden, the renderer repeats an intact patch of the same material. The
browser validator checks two exposed patches against CITY 672 before filtering.

`plantFinJoints` probes both sides of each joint, the pipe crown and both rims
without game data. With the CD, `comparePlant` also compares the entrance,
window, fins and two insets against the original sprite at the classic angle.
Those five masks check the visible outlines. Symmetry supplies the hidden faces.

The reverse view can reveal paint from adjacent sprite columns on the fins.
At 1280 × 720, center (2630, 478, 60), yaw 226.8°, pitch 28.98° and scale
720/226 × 1.45², `comparePlant` checks 100 rows of upscaled paint against the
solid outline, including one column outside each edge. The original sprite
hides this side, so this check measures coverage rather than color accuracy.

## Historical CITYMAP1 baseline

The first measurements used Linux GLES_3_0 (Mesa llvmpipe) and JS v7 (SwiftShader),
before the native port of custom geometry, filtering and lighting.

### Compare the same camera

Use an undamaged CITYMAP1 and a 1280 × 720 game viewport. Capture the initial
day view and then press **P** for raw projection. Wait for the full-resolution
redraw after each input (at least 150 ms). In JS, hide the controls, use a
640 × 360 viewport at device scale 2 and capture the matching two modes. Check
the backing buffers: both should target voxel (1920, 1824, 54) at yaw 33°,
pitch 31° and scale 720/620. Use lossless PNGs and skip the UI rows.

From the repository root, with the four local captures in the current directory:

```sh
PYTHONPATH=tools python3 - <<'PY'
from oa_renderer_parity import load_png

def scene(path):
    w, h, rgb = load_png(path)
    assert (w, h) == (1280, 720)
    return rgb[25 * w * 3 : -35 * w * 3]

for mode in ('projection', 'day'):
    a, b = scene(mode + '.png'), scene('js-' + mode + '.png')
    exact = sum(a[i:i+3] == b[i:i+3] for i in range(0, len(a), 3))
    error = sum(abs(x-y) for x, y in zip(a, b))
    print(mode, f'{exact * 3 / len(a):.3%} exact, mean channel error {error / len(a):.3f}/255')
PY
```

| Mode | Exact RGB pixels | Mean absolute channel error (0–255) |
| --- | ---: | ---: |
| Raw projection | 96.309% | 1.108 |
| Filled day | 6.000% | 25.584 |

Raw projection is the better check for camera and sprite alignment. The filled
view also measures differences in filtering, light, rear faces and JS detail
meshes. For the twin-stack plant, compare the original sprites, native and JS
at (2612, 460, 42), yaw 45°, pitch 30°, scale 4√2, 1536 × 1280. The original
native base mesh projected the stacks onto the voxel hull.

### Check the reconstruction separately

Run `ctest --test-dir build -R '^test_city_explorer$' --output-on-failure`
for synthetic camera, occlusion, paint and depth checks without private fixtures.
For the full comparison, give `CityMesh::build()` and JS the same private map,
voxel masks, sprite indices with overlays, building flags and day palette.

- Compare sorted `(x,y,z,tile,direction,plane,u,v,width,height)` tuples. For
  v7 packed records, skip `z >= 32` (extra detail), use `z % 16` to strip the
  replacement flag, and unpack the low 3, 5 and 6 bits of `q`, `uv` and `wh`
  as direction, u and width. All 175,016 base rectangles matched.
- Compare the 65 × 49 interiors of the 80 × 64 atlas cells, offset (8, 8),
  with RGB from the filled paint and alpha from original coverage. All 876
  used tile regions matched byte for byte. Independently decoding CITY and
  CITYOVR found all 1,124,013 opaque texels intact and 1,666,047 gaps filled.

Keep the map, sprite data, JS bundles and captures out of Git. Update the
reference version and camera alongside future measurements.
