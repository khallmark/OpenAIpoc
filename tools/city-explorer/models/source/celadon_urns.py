"""The grey-green glazed urn of the Police Station and the School.

02F17 is the full size and 04F30 the same pot at 0.72, which the map sets. The
sprites show a plain glaze with one soft highlight: a narrow foot, an egg of a
body, a short neck and a rolled lip that stays inside the widest part. The mouth is
glazed like the outside."""

from statue_parts import *

# [radius, map height] up the outside, then down the inside.
OUTSIDE = [(3.55, 0), (3.95, 0.12), (4.05, 0.45), (3.9, 0.7), (4.5, 1.25), (5.5, 2.1), (6.35, 3.1), (6.95, 4.2), (7.3, 5.4), (7.3, 6.5), (7.0, 7.7), (6.45, 8.7),
           (5.8, 9.6), (5.3, 10.35), (5.0, 11.0), (4.98, 11.6), (5.3, 12.3), (5.8, 12.9), (6.15, 13.3), (6.27, 13.6), (6.1, 13.85), (5.75, 13.9)]
INSIDE = [(5.35, 13.6), (4.65, 12.2), (4.35, 11.2), (4.5, 10.0), (4.4, 8.6), (2.6, 7.6), (0, 7.2)]


def glaze(R):
    def pooled(n, c, r):
        """Celadon runs thin and pale on the edges and pools darker in the hollows."""
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        cloud = n.noise(0.55, 3, None, 0.5)
        c = n.mix(n.math("MULTIPLY", n.ramp(cloud, 0.42, 0.7), 0.22), c, rgb(0x8C9C8E))
        for at in (10.35 * T, 11.2 * T):
            near = n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", z, at)), 0.0, 0.22))
            c = n.mix(n.math("MULTIPLY", near, 0.5), c, rgb(0x4E6156))
        return c, r, None
    return coat(f"{R}.glaze.paint", 0x6C8070, 0.14, grime=(0x3E5044, 0.5), bevel=0.1, custom=pooled, grime_size=1.4)


def urn():
    m = Prop()
    m.turned([(r, z * T) for r, z in (*OUTSIDE, *INSIDE)], glaze("celadon-urn"), 24)
    finish(m, angle=70)


USES = ["statue_parts.py"]
MODELS = {
    "celadon-urn": prop(urn, ["02F17", "04F30"], ["back", "inside"]),
}
