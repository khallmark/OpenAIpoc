# 3D city explorer: CITYMAP1 baseline

**V** in Mega-Primus opens a paused scenery snapshot. The C++17 explorer rasterizes
exposed voxel rectangles into an RGB image on the CPU. The current 2D renderer
presents that image, so the classic view needs no depth buffer or shader changes.
The first measurements used Linux GLES_3_0 (Mesa llvmpipe) and JS v7 (SwiftShader).

## Compare the same camera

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
at (2612, 460, 42), yaw 45°, pitch 30°, scale 4√2, 1536 × 1280. The native
base mesh still projects the stacks onto the voxel hull.

## Check the reconstruction separately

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
