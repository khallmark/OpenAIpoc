"""The black polish of the abstract sculptures."""

from statue_parts import *


def black_polish(name):
    """Near black with hard white lights. One dark metal cannot give both, since a
    metal darkens its own reflections. So the crown of a limb, which mirrors the
    lamps, is a clear steel, and what looks down is black from every side."""
    def paint(n, c, r):
        up = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[2]
        return n.mix(n.ramp(up, -0.4, 0.8), rgb(0x101010), c), r, None
    return coat(name, 0x505050, 0.13, 1.0, bevel=0, custom=paint)
