# Walkway tubes: state of work

`tubes.py` builds all 11 tube models into `alien/models/tubes.glb`:

    blender -b --python-exit-code 1 -P alien/source/tubes.py

**Works:** the skin lies on the old 16-sided tubes, with creases 0.4 deep. In
about 277,000 sampled points none lies outside the old skin. All 20 open ends
have the same corners. The bake uses 1,073 paint rows, 144 more than before the
remodel. Of 58,614 flight legs round the tubes, none is newly blocked and 213
newly pass. The largest gap to the old skin is 0.61, at the end of `tube/52`
that used to stand out 0.52 beyond its neighbor.

**Left:** nothing in the models. Nobody has looked at them in the native game.

**Next step:** an independent check, then the merge.
