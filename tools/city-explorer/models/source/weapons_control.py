"""Light, Medium and Heavy Weapons Control: one box used once, twice in line
or three times round a hub (plates V06, V07 and V08; VEHEQUIP icons 35-37).
Geometry only until the pilots' finish is approved."""

from kit import *


def box(p):
    """Silver shell wrapped over the front and top of a dark octagonal core."""
    m = Mesh("module")
    C = f"{p}.clay"
    # Side profile, (forward, up). The front face leans back.
    core = [(-0.62, 0.28), (-0.62, 1.0), (-0.36, 1.52), (0.42, 1.52), (0.72, 1.1), (0.80, 0.52), (0.50, 0.0), (-0.30, 0.0)]
    m.prism([(-f, z) for f, z in core], -0.56, 0.56, C, bevel=0.05)
    shell = [(-0.36, 1.50), (-0.36, 1.58), (0.45, 1.58), (0.78, 1.12), (0.87, 0.52), (0.80, 0.40), (0.76, 0.50), (0.69, 1.08), (0.41, 1.50)]
    m.prism([(-f, z) for f, z in shell], -0.64, 0.64, C, bevel=0.025)
    # Bowed grille with seven slots, and the name plate below it.
    lean = Matrix.Translation((0, -0.83, 0.82)) @ Matrix.Rotation(math.radians(-8), 4, "X")
    m.xf = lean
    m.box((-0.50, -0.05, -0.02), (0.50, 0.05, 0.07), C, 0.02)
    m.box((-0.50, -0.05, 0.50), (0.50, 0.05, 0.58), C, 0.02)
    for i in range(8):
        x = -0.46 + i * 0.92 / 7
        m.box((x - 0.035, -0.08, 0.03), (x + 0.035, 0.03, 0.53), C, 0.012)
    m.box((-0.33, -0.06, -0.30), (0.33, 0.04, -0.10), C, 0.015)
    m.xf = Matrix()
    # Round cable connector on each cheek.
    for s in (-1, 1):
        m.lathe([(s * 0.50, 0.17), (s * 0.62, 0.17), (s * 0.62, 0.12), (s * 0.58, 0.11), (s * 0.58, 0.0)], C, axis="x", at=(0, -0.10, 1.02), sides=14, caps=False, flow=s)
        for k in range(6):
            a = k * TAU / 6
            m.lathe([(s * 0.57, 0.022), (s * 0.60, 0.022), (s * 0.60, 0.0)], C, axis="x", at=(0, -0.10 + 0.07 * cos(a), 1.02 + 0.07 * sin(a)), sides=5, caps=False, flow=s)
    return m.object()


def strap(m, a, b, z, C):
    """Drilled plate bolted from one box to the next."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = b - a
    m.xf = Matrix.Translation(a) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
    n = d.length
    m.box((0, -0.24, z), (n, 0.24, z + 0.05), C, 0.015)
    for x in (0.10, 0.36, n - 0.36, n - 0.10):
        for y in (-0.16, 0.16):
            m.lathe([(z + 0.04, 0.05), (z + 0.15, 0.05)], C, axis="z", at=(x, y, 0), sides=6)
    m.xf = Matrix()


def control(p, count):
    def make():
        C = f"{p}.clay"
        material(C, 0x9A9A96, 0.6, 0.1)
        module = box(p)
        parts = [module]
        if count > 1:
            m = Mesh("bracket")
            if count == 2:
                strap(m, (-0.95, 0.0), (0.95, 0.0), 1.58, C)
                strap(m, (-0.95, 0.0), (0.95, 0.0), -0.05, C)
                m.lathe([(-0.75, 0.13), (-0.25, 0.13), (-0.25, 0.19), (0.25, 0.19), (0.25, 0.13), (0.75, 0.13)], C, axis="x", at=(0, -0.10, 1.02), sides=12)
            else:
                for k in range(3):
                    a = math.radians(120 * k - 90)
                    strap(m, (0, 0), (1.25 * cos(a), 1.25 * sin(a)), 1.58, C)
                m.lathe([(0.4, 0.22), (1.55, 0.22)], C, axis="z", sides=12)
            parts.append(m.object())
        # Place every copy first, so the baked shading sees its neighbours.
        if count == 2:
            module.matrix_world = Matrix.Translation((-1.28, 0, 0))
            place(module, "module_2", (1.28, 0, 0))
        elif count == 3:
            for k in range(3):
                a = math.radians(120 * k - 90)
                at, turn = (1.02 * cos(a), 1.02 * sin(a), 0), 120 * k
                if k == 0:
                    module.matrix_world = Matrix.Translation(at)
                else:
                    place(module, f"module_{k + 1}", at, turn)
        bake(parts, 512, occlusion=0.6)
        socket("mount", (0, 0, 0), None, aim=(0, -1, 0))
    return make


MODELS = {
    f"{n}-weapons-control": (control(f"{n}-weapons-control", k), {
        "kind": "pod", "space": "city", "status": "blockout", "fits": "general", "cells": cells,
        "covers": [f"VEQUIPMENTTYPE_{n.upper()}_WEAPONS_CONTROL"]})
    for n, k, cells in (("light", 1, [1, 1]), ("medium", 2, [2, 1]), ("heavy", 3, [2, 2]))
}
