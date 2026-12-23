"""Narrow stone-topped park tables on wooden slabs. One has a grooved slab and a
second, shorter leg."""

from counter_parts import *

USES = ["counter_parts.py"]


def speckle(n, c, r):
    """Fine, faint flecks in the stone."""
    return n.mix(n.math("MULTIPLY", n.ramp(n.noise(5.0, 2), 0.55, 0.7), 0.25), c, rgb(0x8E8E86)), r, None


def table(name, grooved):
    look = Look(name)
    top = look("top.paint", 0xA6A69E, 0.6, custom=speckle)
    wood = look("slab.paint", 0xBA9669, 0.5, custom=upright(0x9C7748))
    m = Prop(name)
    m.block((-5, -9.5, 8.1), (5 if grooved else 3.5, 8.8, 9.2), top, bevel=0.25)
    if not grooved:
        m.block((-3.6, -8, 0), (2.6, 7.4, 8.2), wood, bevel=0.2)
    else:
        m.block((-4, -8, 0), (-0.6, 8, 8.2), wood, bevel=0.2)
        m.block((-0.7, -7.4, 0), (0.3, 7.4, 8.15), look("groove.dark", 0x453428, 0.8))
        m.block((0.2, -8, 0), (1.6, 8, 8.2), wood, bevel=0.2)
        m.block((1.5, 0, 0), (4.4, 4, 6), wood, bevel=0.2)
    m.finish()


def upright(dark):
    """Grain that stands up along a leg."""
    def make(n, c, r):
        h = n.noise(1.0, 3, n.scaled((1.1, 1.1, 0.06)), 0.6)
        return n.mix(n.math("MULTIPLY", n.ramp(h, 0.42, 0.66), 0.55), c, rgb(dark)), r, None
    return make


MODELS = {
    "park-table-plain": entry(lambda: table("park-table-plain", False), "11F39"),
    "park-table-grooved": entry(lambda: table("park-table-grooved", True), "11F42", "the short second leg, from an unclear part of the sprite"),
}
