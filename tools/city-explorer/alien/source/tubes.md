# Walkway tubes: state of work

`tubes.py` builds all 11 tube models into `alien/models/tubes.glb`:

    blender -b --python-exit-code 1 -P alien/source/tubes.py

**Works:** the skin lies on the old 16-sided tubes, with creases 0.4 deep. In
287,000 sampled points none lies outside the old skin. All 20 open ends have the
same corners. The bake uses 1,073 paint rows, 144 more than before the remodel.
With a slightly tighter fit, 127 of 46,195 flight legs with a hull of radius 5
newly passed and none was newly blocked.

**Left:** the same flight check on this exact version, for hulls of radius 5 and
12, then new pictures.

**Next step:** finish that check, look at the pictures and hand over to the lead.
