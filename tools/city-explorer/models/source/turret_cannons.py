"""Turret cannons for the Griffon: one cradle, three guns (plates 23TANK2 to
23TANK4; VEHEQUIP icons 27 to 29). Geometry only until the pilots' finish is
approved.

A turret stands on its mount. The origin is the middle of the cradle's foot,
on the deck, and the gun is its own node with its origin on the trunnion, so a
viewer can raise it. Lengths are read off the side blueprint, whose scale comes
from the gun and cradle in the Griffon's city sprites."""

from kit import *

U = 0.0163  # city units per blueprint pixel, on a plate enlarged four times
AXIS = Vector((0, -75 * U, 180 * U))  # trunnion, seen from the mount


def cradle(p, hub):
    """Two slanted cheeks on a flared foot. hub(m, side) adds the trunnion cap."""
    m = Mesh("cradle")
    C = f"{p}.clay"
    m.xf = Matrix.Translation(AXIS)
    at = lambda f, z: (-f * U, z * U)
    for s in (-1, 1):
        lo, hi = sorted((s * 98 * U, s * 140 * U))
        m.prism([at(155, 107), at(-5, 107), at(-270, -124), at(87, -124)], lo, hi, C, bevel=0.05)
        m.lathe([(s * 60 * U, 42 * U), (s * 105 * U, 42 * U)], C, axis="x", sides=16)
        hub(m, s)
    # Foot: a low pyramid over the turret ring, and the block between the cheeks.
    rows = [[m.v((x * w * U, -f * U, z * U)) for x, f in ((-1, a), (1, a), (1, b), (-1, b))] for w, a, b, z in ((150, 92, -275, -122), (190, 155, -305, -168), (190, 155, -305, -180))]
    m.grid(rows, C, wrap=True, smooth=False, flip=True)
    m.cap(rows[0], C, flip=False)
    m.cap(rows[-1], C, flip=True)
    m.box((-102 * U, -45 * U, -126 * U), (102 * U, 225 * U, -92 * U), C, 0.05)
    return m.object()


def gear(p):
    """The Rumble Cannon's toothed collar round a plain shaft end."""
    def hub(m, s):
        C = f"{p}.clay"
        m.lathe([(s * 136 * U, 62 * U), (s * 160 * U, 62 * U)], C, axis="x", sides=24)
        for i in range(12):
            m.xf = Matrix.Translation(AXIS) @ Matrix.Rotation(i * TAU / 12, 4, "X")
            lo, hi = sorted((s * 136 * U, s * 158 * U))
            m.box((lo, -11 * U, 54 * U), (hi, 11 * U, 74 * U), C, 0.03)
        m.xf = Matrix.Translation(AXIS)
        m.lathe([(s * 156 * U, 48 * U), (s * 167 * U, 48 * U), (s * 170 * U, 44 * U)], C, axis="x", sides=24)
    return hub


def rumble_gun(p):
    """Bronze octagonal housing, a black stepped barrel and, above the muzzle,
    a spike and a red lamp on a bent pipe."""
    m = Mesh("gun")
    C = f"{p}.clay"
    # Housing: flat top, chamfers and a V belly. The front face leans forward.
    ring = [(38, 82), (82, 40), (82, -34), (36, -80), (-36, -80), (-82, -34), (-82, 40), (-38, 82)]
    rows = []
    for f, lean, k in ((-105, 0, 0.90), (-92, 0, 1), (32, 0, 1), (32, 0, 0.965), (246, 0.18, 0.965), (256, 0.18, 0.88)):
        rows.append([m.v((x * k * U, -(f + lean * z) * U, z * k * U)) for x, z in ring])
    m.grid(rows, C, wrap=True, smooth=False, flip=True)
    m.cap(rows[0], C, flip=False)
    m.cap(rows[-1], C, flip=True)
    # Breech block behind the trunnion.
    m.box((-52 * U, 95 * U, -56 * U), (52 * U, 205 * U, 60 * U), C, 0.12)
    # Collar and three barrel steps, with grooves between them, then an open bore.
    m.lathe([(-f * U, r * U) for f, r in (
        (235, 62), (262, 74), (300, 74), (306, 60), (338, 59), (340, 54), (346, 54), (348, 58), (366, 57), (368, 52), (374, 52),
        (376, 56), (430, 53), (486, 47), (489, 41), (516, 39), (521, 36), (521, 20), (516, 18), (450, 18), (450, 0))], C, sides=24, caps=False)
    m.lathe([(-f * U, r * U) for f, r in ((436, 9), (446, 13), (520, 13), (625, 0))], C, at=(0, 0, 32 * U), sides=12, caps=False)
    m.tube([(0, -f * U, z * U) for f, z in ((425, 44), (437, 54), (452, 61), (470, 63), (520, 63))], 4 * U, C, sides=8)
    m.lathe([(-f * U, r * U) for f, r in ((508, 0), (510, 7), (524, 10), (560, 10), (574, 6), (597, 5), (597, 0))], C, at=(0, 0, 62 * U), sides=12, caps=False)
    return m.object()


def turret(p, hub, gun, muzzle):
    def make():
        material(f"{p}.clay", 0x9A9A96, 0.6, 0.1)
        base, barrel = cradle(p, hub(p)), gun(p)
        barrel.matrix_world = Matrix.Translation(AXIS)
        bake([base, barrel], 512, occlusion=1.0)
        socket("mount", (0, 0, 0), None, aim=(0, -1, 0))
        socket("muzzle", (0, -muzzle * U, 0), None, aim=(0, -1, 0)).parent = barrel
    return make


MODELS = {
    "rumble-cannon": (turret("rumble-cannon", gear, rumble_gun, 521), {
        "kind": "pod", "space": "city", "status": "blockout", "fits": "weapon", "cells": [4, 4],
        "covers": ["VEQUIPMENTTYPE_RUMBLE_CANNON"],
        "inferred": ["breech", "rear and foot of the cradle, known from line drawings only"]}),
}
