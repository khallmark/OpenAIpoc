"""Vaulting box, parallel bars, rings and climbing ropes from the gyms."""

from arcade_gym_parts import *

USES = ["arcade_gym_parts.py"]


def vaulting_box():
    mat = surface("vaulting-box")
    wood = mat("tier", "paint", 0xA87E5C, 0.5, custom=grain(0x8C6242, (2.2, 0.2, 2.6)), bevel=0.12)
    deep = mat("batten", "paint", 0x986C4A, 0.52, custom=grain(0x7C5436, (2.6, 2.6, 0.2)), bevel=0.1)
    seam = mat("seam", "dark", 0x4A3022, 0.7, bevel=0)
    pad = mat("pad", "suit", 0x8A9AA2, 0.62, vary=(0x96A6AE, 0.35, 0.5), bevel=0.35)
    m = Mesh("vaulting-box")
    tier, rings, kinds = 2.02 * H, [], []
    for i in range(5):
        a, b, z = 6.75 - 0.13 * i, 11.6 - 0.13 * i, tier * i
        # Each tier ends in a dark groove under the next one.
        rings += [rect(a, b, z), rect(a - 0.1, b - 0.1, z + tier - 0.4), rect(a - 0.42, b - 0.42, z + tier - 0.4)]
        kinds += [wood, seam, seam]
    loft(m, rings, lambda b: kinds[b], caps=(True, False))
    # Battens at the ends hold the tiers together.
    for s in (-1, 1):
        for t in (-1, 1):
            y0, y1 = sorted((t * 10.9, t * 11.72))
            slab(m, (s * 4.9 - 0.45, y0, 0.2), (s * 4.9 + 0.45, y1, 16.3), deep)
    # A dark ledge closes the gap between the top tier and the pad.
    slab(m, (-5.9, -10.75, 15.8), (5.9, 10.75, 16.9), seam)
    m.box((-6.6, -11.5, 16.4), (6.6, 11.5, 19.6), pad, 0.85)
    finish(m)


def parallel_bars():
    mat = surface("parallel-bars")
    blue = mat("mat", "suit", 0x2A78EE, 0.6, vary=(0x3C8AF6, 0.3, 0.5), bevel=0.3)
    post = mat("post", "trim", 0xB4C0C2, 0.28, 0.75, bevel=0.06)
    rail = mat("rail", "paint", 0x9E6E4A, 0.42, custom=grain(0x7E5232, (2.6, 0.14, 2.6)))
    m = Mesh("parallel-bars")
    m.box((-5.7, -11.7, 0), (5.7, 11.7, 1.8), blue, 0.55)
    for x in (-3.8, 3.8):
        for y in (-9.2, 9.2):
            m.lathe([(1.7, 1.15), (2.3, 0.58), (18.3, 0.58)], post, axis="z", at=(x, y, 0), sides=6, caps=False)
            slab(m, (x - 0.72, y - 0.95, 17.7), (x + 0.72, y + 0.95, 19.0), post)
        m.lathe([(-11.7, 0.7), (-11.45, 0.92), (11.45, 0.92), (11.7, 0.7)], rail, axis="y", at=(x, 0, 19.45), sides=8)
    finish(m)


def rope_pair(m, rope, lo, hi):
    for y in (-4.2, 4.2):
        m.lathe([(lo, 0.36), (hi, 0.36)], rope, axis="z", at=(0, y, 0), sides=6, caps=False)


def gym_rings():
    mat = surface("gym-rings")
    rope = mat("rope", "suit", 0xE4DEB0, 0.8, custom=twist(0xA89C72))
    strap = mat("strap", "suit", 0xBEBA9A, 0.7, bevel=0.08)
    ring = mat("ring", "trim", 0xC7CBC7, 0.25, 0.6)
    m = Mesh("gym-rings")
    # Hung in the middle of the ceiling, under the 18 steps that a floor leaves free.
    rope_pair(m, rope, 23.8, 29.35)
    for y in (-4.2, 4.2):
        n = 16
        m.tube([(0, y + 3.5 * sin(i * TAU / n), 18.6 + 4.3 * cos(i * TAU / n)) for i in range(n + 1)], 0.58, ring, sides=6, caps=False)
        m.lathe([(21.9, 0.5), (22.1, 0.85), (23.6, 0.85), (24.2, 0.45)], strap, axis="z", at=(0, y, 0), sides=6)
    finish(m)


def gym_ropes():
    rope = surface("gym-ropes")("rope", "suit", 0xE4DEB0, 0.8, custom=twist(0xA89C72))
    m = Mesh("gym-ropes")
    # Lengths stack from storey to storey, so each one fills its tile.
    rope_pair(m, rope, 0, 32.65)
    finish(m)


MODELS = {
    "vaulting-box": entry(vaulting_box, ["02F68", "02F69", "04F40", "04F41"], "underside", "far side and end"),
    "parallel-bars": entry(parallel_bars, ["03F180", "05F91", "04F51"], "underside"),
    "gym-rings": entry(gym_rings, ["02F71", "04F46", "10F167", "15F76"], "straps"),
    "gym-ropes": entry(gym_ropes, ["02F72", "04F47", "10F168"], "strands"),
}
