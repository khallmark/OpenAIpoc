"""An upright open pipe that stacks from floor to floor in the Launch Facility."""

from vat_parts import *

USES = ["vat_parts.py"]


def brushed(n, c, r):
    s = n.noise(1.0, 3, n.scaled((0.5, 0.5, 0.01)))
    return n.mix(n.ramp(s, 0.35, 0.7), c, rgb(0xB0B8B8)), r, None


def pipe():
    p = "steel-stack-pipe"
    m = Plan("pipe", (1, 1))
    steel = coat(f"{p}.plate", 0xBAC2C2, 0.3, 0.55, bevel=0, pattern=brushed)
    dark = coat(f"{p}.inside.dark", 0x4C5254, 0.5, 0.6, bevel=0)
    ring = lambda r, z: [(12 + r * cos(i * TAU / 16), 12 + r * sin(i * TAU / 16), z) for i in range(16)]
    # From the bottom of its floor slab to the next one, so pipes meet.
    low, top = 0.0, 19.99
    m.sheet([ring(7, low), ring(7, top)], (12, 12, 10), steel, wrap=True)
    m.sheet([ring(7, top), ring(6, top)], (12, 12, 0), steel, wrap=True, smooth=False)
    m.sheet([ring(6, top), ring(6, low)], (40, 12, 10), dark, wrap=True)
    bake([m.object()], 512, occlusion=4, margin=16)


MODELS = {"steel-stack-pipe": (pipe, prop(["26F118"]))}
