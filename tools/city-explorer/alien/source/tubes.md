# Walkway tubes: state of work

`tubes.py` builds all 11 tube models into `alien/models/tubes.glb`:

    blender -b --python-exit-code 1 -P alien/source/tubes.py

**Works:** an irregular net of pale lines covers dark green skin and runs on
across every joint. The skin lies 0.03 inside the old 16-sided tubes, with no
creases. In about 103,000 sampled points none lies outside the old skin. All 20
open ends have the same corners. The bake uses 1,057 paint rows, 128 more than
before the remodel. Of 58,614 flight legs round the tubes, none is newly blocked
and 131 newly pass. The largest gap to the old skin is 0.54, at the end of
`tube/52` that used to stand out 0.52 beyond its neighbor.

**Inferred, because no sprite shows it:**

- The far side and underside of every hoop. Each hoop carries on round the tube
  along the curve fitted to the side that shows.
- The net on the far side and underside, and its exact lines everywhere. The
  sprites are too coarse to trace, so the pattern is random at a similar size.
- The dark mouth on `tube/end`, which stands against an organism.

No ridges are modeled or painted. The slight swellings of tubes 50, 52, 53, 58
and 61 come from the old models, to keep the outline that craft fly around.

**Left:** nothing known. The native game was checked before the repaint only.
