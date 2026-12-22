"""Skins shared by the alien bombs and devices: plates in a net of raised
veins. Everything else comes from equipment_parts.py."""

from equipment_parts import *


def netted(vein, size, width=0.10, depth=0.04, dark=0x0B0A05):
    """Many-sided plates between thin, bright veins."""
    def paint(n, c, r):
        shift = n.new("VectorMath", {0: n.new("TexNoise", {"Vector": n.pos, "Scale": size * 0.8, "Detail": 2}).outputs[1], 1: (0.45 / size,) * 3}, operation="MULTIPLY").outputs[0]
        v = n.new("VectorMath", {0: n.pos, 1: shift}, operation="ADD").outputs[0]
        d = n.cells(size, "DISTANCE_TO_EDGE", v)
        k = n.math("SUBTRACT", 1.0, n.ramp(d, width * 0.45, width))
        rim = n.math("SUBTRACT", 1.0, n.ramp(d, width, width * 2.2))
        tone = n.mix(n.math("MULTIPLY", n.ramp(n.noise(size * 0.7, 4), 0.3, 0.7), 0.4), c, rgb(dark))
        tone = n.mix(n.math("MULTIPLY", rim, 0.7), tone, rgb(dark))
        lit = n.mix(n.ramp(n.noise(size * 1.5, 3), 0.35, 0.7), rgb(vein), n.mix(0.45, rgb(vein), rgb(dark)))
        return n.mix(k, tone, lit), n.math("SUBTRACT", r, n.math("MULTIPLY", k, 0.10)), (k, depth)
    return paint


GRIT = dict(grime=(0x0A0804, 0.55), grime_size=0.5, bevel=0.02)
COATS.update({
    "green_hide": ("green.hide", 0x34501A, 0.42, 0.15, dict(custom=netted(0xC07A22, 3.8), **GRIT)),
    "red_hide": ("red.hide", 0x5E1512, 0.40, 0.15, dict(custom=netted(0xC26C20, 3.8), **GRIT)),
    "grey_hide": ("grey.hide", 0x76787C, 0.40, 0.3, dict(custom=netted(0x4E4B14, 5.0, 0.13, -0.05), **GRIT)),
    "web_hide": ("web.hide", 0x4E3C12, 0.45, 0.2, dict(custom=netted(0xB9731F, 5.0, 0.07, 0.02), **GRIT)),
})
