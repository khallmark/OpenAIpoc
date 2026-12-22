"""Vehicle equipment. Shapes follow the VEHEQUIP icons and the V plates.

The origin is the mount, on top of the launcher.
One equipment cell is 1.46 city units, the pitch of the Valkyrie's screen."""

from kit import *

CELL = 1.46


def paints(p):
    def brushed(n, c, r):
        s = n.noise(1.0, 4, n.scaled((9, 0.7, 9)), 0.7)
        return n.mix(n.ramp(s, 0.3, 0.75), c, rgb(0x9A9DA3)), n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.25)), (s, 0.003)

    material(f"{p}.plate", 0xC4C6CA, 0.33, 0.95, custom=brushed, grime=(0x26272B, 0.7), wear=(0xF0F1F4, 0.6), bevel=0.035, grime_size=0.6)
    material(f"{p}.dark", 0x1D1F24, 0.45, 0.7, vary=(0x31343A, 3, 0.8), wear=(0x80858D, 0.6), bevel=0.03)


def saddle(m, p, front, back, z=0.0):
    m.box((-0.16, -front, z - 0.42), (0.16, -back, z), f"{p}.dark", 0.05)


def janitor():
    """V-plate missile array: 1 x 3 cells. Fluted drum of many small tubes."""
    p = "janitor-missile-array"
    paints(p)
    material(f"{p}.claw", 0xC98A24, 0.45, 0.3)
    m = Mesh(p)
    c = (0, 0, -1.10)
    saddle(m, p, 1.2, -1.6)
    n = 30
    rows = []
    for h, r, flute in [(2.05, 0.60, 0), (2.0, 0.68, 0), (1.8, 0.70, 1), (0.05, 0.70, 1), (-0.05, 0.70, 0), (-0.18, 0.62, 0)]:
        rows.append([m.v(((r - 0.13 * flute * (i % 3 == 0)) * cos(i * TAU / n), h, c[2] + (r - 0.13 * flute * (i % 3 == 0)) * sin(i * TAU / n))) for i in range(n)])
    m.grid(rows, f"{p}.plate", wrap=True, flip=False)
    m.lathe([(2.05, 0.60), (2.12, 0.52), (2.12, 0.30), (1.95, 0.26), (1.95, 0.0)], f"{p}.plate", at=c, sides=24, caps=False, flow=1)
    m.lathe([(-0.18, 0.60), (-2.02, 0.60), (-2.10, 0.56), (-2.10, 0.50), (-2.02, 0.48), (-2.02, 0.0)], f"{p}.plate", at=c, sides=24, caps=False)
    m.lathe([(-0.25, 0.63), (-0.35, 0.63)], f"{p}.dark", at=c, sides=24)
    spots = [(0, 0)] + [(0.18, k * TAU / 6) for k in range(6)] + [(0.36, k * TAU / 12) for k in range(12)]
    for r, a in spots:
        at = (r * cos(a), 0, c[2] + r * sin(a))
        m.lathe([(-2.02, 0.085), (-2.10, 0.08), (-2.10, 0.06), (-1.98, 0.055)], f"{p}.dark", at=at, sides=8, caps=False)
        m.lathe([(-2.0, 0.055), (-2.10, 0.03), (-2.14, 0.0)], f"{p}.claw", at=at, sides=6, caps=False)
    finish(m, p, (0, -2.14, c[2]))


def justice():
    """V05: 1 x 3 cells. One finned missile on an open launch rail."""
    p = "justice-missile-launcher"
    paints(p)
    material(f"{p}.paint", 0x33491F, 0.5, 0.2, vary=(0x263716, 2, 0.8), wear=(0x8C937F, 0.4), bevel=0.03)
    material(f"{p}.claw", 0xC01A14, 0.38, 0.1, bevel=0)
    m = Mesh(p)
    c = (0, 0, -0.98)
    saddle(m, p, 1.4, -1.9, 0.0)
    for s in (-1, 1):
        m.box((s * 0.24 - 0.05, -1.7, -0.62), (s * 0.24 + 0.05, 2.0, -0.36), f"{p}.plate", 0.03)
    for f in (-1.4, -0.4, 0.6, 1.6):
        m.box((-0.28, f - 0.09, -0.72), (0.28, f + 0.09, -0.52), f"{p}.plate", 0.03)
    m.lathe([(2.35, 0.24), (2.35, 0.33), (2.0, 0.26), (1.75, 0.24)], f"{p}.dark", at=c, sides=18, caps=False)
    m.lathe([(2.35, 0.26), (2.0, 0.14), (2.0, 0.0)], f"{p}.dark", at=c, sides=14, caps=False, flow=1)
    m.lathe([(1.76, 0.25), (1.7, 0.34), (-0.4, 0.34), (-0.42, 0.31), (-0.5, 0.31)], f"{p}.plate", at=c, sides=20)
    m.lathe([(-0.45, 0.33), (-1.35, 0.33)], f"{p}.paint", at=c, sides=20)
    m.lathe([(-1.35, 0.33), (-1.7, 0.27), (-1.98, 0.13), (-2.08, 0.0)], f"{p}.claw", at=c, sides=20, caps=False)
    for i in range(4):
        m.xf = Matrix.Translation(c) @ Matrix.Rotation(TAU / 8 + i * TAU / 4, 4, "Y")
        m.prism([(-0.55, 0.30), (0.25, 0.30), (0.25, 0.62), (-0.1, 0.62)], -0.025, 0.025, f"{p}.paint", bevel=0.01)
        m.prism([(1.2, 0.30), (2.2, 0.28), (2.35, 0.66), (1.75, 0.66)], -0.025, 0.025, f"{p}.plate", bevel=0.01)
        m.xf = Matrix()
    finish(m, p, (0, -2.08, c[2]))


def finish(m, p, tip):
    ob = m.object()
    bake([ob], 512, occlusion=0.8)
    socket("mount", (0, 0, 0), ob, aim=(0, -1, 0))
    socket("muzzle", tip, ob, aim=(0, -1, 0))


pod = lambda cells, slot, item: {"kind": "pod", "space": "city", "status": "pilot", "cells": cells, "fits": slot, "covers": [f"VEQUIPMENTTYPE_{item}"]}
MODELS = {
    "janitor-missile-array": (janitor, pod([1, 3], "weapon", "JANITOR_MISSILE_ARRAY")),
    "justice-missile-launcher": (justice, pod([1, 3], "weapon", "JUSTICE_MISSILE_LAUNCHER")),
}
