"""Vehicle equipment. Shapes follow the VEHEQUIP icons and the V plates.

The origin is the mount: the top of a weapon pod, or the axis of an engine.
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


def lancer():
    """V02: 1 x 4 cells. Barrel in a four-rod cage ahead of a silver pod."""
    p = "lancer-7000"
    paints(p)
    material(f"{p}.glow", 0x6FD0FF)
    PAINT[f"{p}.glow"]["glow"] = 3
    m = Mesh(p)
    c = (0, 0, -0.95)
    saddle(m, p, 0.6, -2.2)
    m.lathe([(2.85, 0.40), (2.75, 0.48), (2.45, 0.50), (2.43, 0.47), (2.36, 0.47), (2.34, 0.52), (1.3, 0.60), (0.1, 0.62), (-0.7, 0.55), (-1.1, 0.46), (-1.12, 0.40)], f"{p}.plate", at=c, sides=24)
    m.lathe([(-1.10, 0.34), (-1.5, 0.34), (-1.52, 0.24)], f"{p}.dark", at=c, sides=16)
    for i in range(4):
        a = TAU / 8 + i * TAU / 4
        m.lathe([(-1.1, 0.06), (-2.05, 0.06)], f"{p}.dark", at=(0.30 * cos(a), 0, c[2] + 0.30 * sin(a)), sides=6)
    m.lathe([(-1.98, 0.38), (-2.12, 0.38)], f"{p}.dark", at=c, sides=8)
    m.lathe([(-1.5, 0.09), (-2.75, 0.09)], f"{p}.plate", at=c, sides=10)
    m.lathe([(-2.70, 0.15), (-3.05, 0.15), (-3.05, 0.10), (-2.95, 0.09), (-2.95, 0)], f"{p}.dark", at=c, sides=12, caps=False)
    m.lathe([(-2.96, 0.085), (-2.98, 0.0)], f"{p}.glow", at=c, sides=10, caps=False, flow=-1)
    for s in (-1, 1):
        # Access panel and rivets on each flank.
        m.box((s * 0.60 - 0.04, 0.2, c[2] - 0.32), (s * 0.60 + 0.03, 1.5, c[2] - 0.10), f"{p}.dark", 0.02)
        for f in (0.2, 0.45, 0.7, 0.95, 1.2):
            m.box((s * 0.575 - 0.05, f, c[2] + 0.16), (s * 0.575 + 0.05, f + 0.09, c[2] + 0.34), f"{p}.dark", 0.015)
        for f in (-0.35, 1.75):
            m.lathe([(s * -0.05, 0.10), (0.0, 0.09), (0.0, 0.0)], f"{p}.plate", axis="x", at=(s * (0.61 if f < 0 else 0.60), f, c[2]), sides=10, caps=False, flow=s)
    finish(m, p, (0, -3.05, c[2]))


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


def turbine(p):
    """The core every large engine shares (VEHEQUIP icons 18 to 23, 31, 34).
    The forward half is hidden by the hull; the nozzle fills the tail duct."""
    m = Mesh("turbine")
    m.lathe([(-2.4, 0.55), (-2.35, 0.86), (-1.5, 0.88), (-1.45, 0.76), (-1.2, 0.76), (-1.15, 0.84), (-0.7, 0.84)], f"{p}.plate", sides=24)
    m.lathe([(-0.75, 0.62), (0.5, 0.62)], f"{p}.dark", sides=16)
    for i in range(8):
        a = i * TAU / 8
        m.tube([(0.70 * cos(a), f, 0.70 * sin(a)) for f in (-0.8, -0.2, 0.55)], 0.045, f"{p}.trim", sides=6)
    r = 0.86
    m.lathe([(0.45, r * 0.96), (0.55, r), (1.4, r), (2.3, r * 0.92), (2.75, r * 0.80), (2.78, r * 0.72), (2.5, r * 0.70), (1.7, r * 0.55), (1.7, 0.0)], f"{p}.plate", sides=24, caps=False)
    m.lathe([(1.75, r * 0.56), (1.72, 0.0)], f"{p}.glow", sides=20, caps=False, flow=1)
    for i in range(12):
        m.xf = Matrix.Rotation(i * TAU / 12, 4, "Y")
        m.box((-0.03, 2.1, r * 0.86), (0.03, 2.74, r * 0.93), f"{p}.dark", 0.01)
        m.xf = Matrix()
    return m.object()


def flame(p):
    """The short blue-white flame of the city sprites; its own node, so a
    viewer can hide or animate it."""
    m = Mesh("flame")
    m.lathe([(1.75, 0.34), (2.5, 0.38), (3.1, 0.24), (3.6, 0.0)], f"{p}.glow", sides=14, caps=False)
    return m.object()


def booster(p):
    """The slim engine strapped beside or between turbines (icons 22, 23, 30,
    32 and 33)."""
    m = Mesh("booster")
    m.lathe([(-1.05, 0.08), (-0.90, 0.09), (-0.88, 0.26), (-0.50, 0.28), (-0.48, 0.22), (-0.38, 0.22), (-0.36, 0.28), (-0.10, 0.28)], f"{p}.plate", sides=16)
    m.lathe([(-0.12, 0.22), (0.75, 0.22)], f"{p}.dark", sides=12)
    for i in range(6):
        a = i * TAU / 6
        m.tube([(0.24 * cos(a), f, 0.24 * sin(a)) for f in (-0.14, 0.3, 0.8)], 0.03, f"{p}.trim", sides=5)
    m.lathe([(0.70, 0.25), (0.74, 0.28), (1.35, 0.27), (2.1, 0.21), (2.12, 0.17), (1.6, 0.13), (1.6, 0.0)], f"{p}.plate", sides=16, caps=False)
    m.lathe([(1.64, 0.13), (1.62, 0.0)], f"{p}.glow", sides=12, caps=False, flow=1)
    # Struts to the turbine beside it.
    for f in (-0.3, 1.0):
        m.box((-0.62, f - 0.07, -0.06), (-0.2, f + 0.07, 0.06), f"{p}.dark", 0.02)
    return m.object()


def engine(p, boosters):
    def make():
        paints(p)
        material(f"{p}.trim", 0x8C6A3C, 0.4, 1.0, grime=(0x1C1510, 0.6), bevel=0.03)
        material(f"{p}.glow", 0x8FD8FF)
        PAINT[f"{p}.glow"]["glow"] = 4
        core = turbine(p)
        parts = [core, flame(p)]
        if boosters:
            side = booster(p)
            parts.append(side)
            side.matrix_world = Matrix.Translation((1.26, 0, 0))
            side.name = "booster_l"
            place(side, "booster_r", (-1.26, 0, 0), 180, "Y")
        bake(parts, 512, occlusion=0.8)
        socket("mount", (0, 0, 0), core, aim=(0, -1, 0))
        socket("exhaust", (0, 2.78, 0), core, aim=(0, 1, 0))
    return make


def finish(m, p, tip):
    ob = m.object()
    bake([ob], 512, occlusion=0.8)
    socket("mount", (0, 0, 0), ob, aim=(0, -1, 0))
    socket("muzzle", tip, ob, aim=(0, -1, 0))


pod = lambda cells, slot, item: {"kind": "pod", "space": "city", "status": "pilot", "cells": cells, "fits": slot, "covers": [f"VEQUIPMENTTYPE_{item}"]}
MODELS = {
    "lancer-7000": (lancer, pod([1, 4], "weapon", "LANCER_7000_LASER_GUN")),
    "janitor-missile-array": (janitor, pod([1, 3], "weapon", "JANITOR_MISSILE_ARRAY")),
    "justice-missile-launcher": (justice, pod([1, 3], "weapon", "JUSTICE_MISSILE_LAUNCHER")),
    "sd-turbo": (engine("sd-turbo", False), pod([2, 4], "engine", "SD_TURBO")),
    "sd-elite": (engine("sd-elite", True), pod([4, 4], "engine", "SD_ELITE")),
}
