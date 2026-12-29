# Which models change shape as the camera pulls back?

The gym rings changed the most in this sample of 112 models. Viewed from the
side, the two loops become angular and their straps get thinner. Check the
small pair before judging the enlargement: on the Blazer Turbo Bike, for
example, a 13% difference amounts to just three pixels.

![The six largest relative changes, at display size and enlarged four times](zoom-out.png)

The [sample](zoom-out.csv) records the worst direction for each model on
`80348ffe2` using Chrome 159 with SwiftShader. Eight models exceeded 10% in
at least one direction. The median across all 896 views was 1.62%. This is a
review queue, not a pass threshold. The sample covers craft, equipment, aliens
and scenery with multiple detail levels. It does not measure colour, animation,
in-scene visibility or fidelity to the original sprites.

## Repeat the comparison

From the repository root, with Node 22.12+, Python with Pillow and Chrome
installed, run the following. Set `CHROME` to the browser executable if needed.

```sh
python3 tools/city-explorer/models/zoom_audit.py build/zoom-audit \
  $(tail -n +2 docs/glb-audit/zoom-out.csv | cut -d, -f1)
```

The output directory contains a ranked CSV for all directions and pairs such
as `gym-rings-90-before.png` and `gym-rings-90-after.png`. Use a fresh directory
for each revision. Rendering can vary by browser and GPU.

The audit holds the camera fixed at 22° elevation and turns it in 45° steps.
It renders the last two detail levels at the same scale, using the viewer's
[zoom-out limit](../../tools/city-explorer/models/tiers.js) divided by the
coarsest level's error. Animated characters use the first idle frame.

Each pixel contributes its opacity, from 0 to 1. `lost` sums decreases and
`added` sums increases, so a displaced edge counts even if the total area
stays constant. `difference_pct` is their sum divided by the previous level's
coverage, expressed as a percentage. The calculation uses unrounded values.
