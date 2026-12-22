"""Alien disruptor beams: one tube used two, two and four times (plates V29 to
V31; VEHEQUIP icons 5 to 7). Geometry only until the pilots' finish is approved.

The tubes hang below the mount like every air weapon. Stations are read off the
side view on plate V29; the icon sets the length, thickness and spacing."""

from kit import *

R = 0.0039  # city units per plate pixel across the tube
A = 2.95 / 1265  # and along it: 2 cells hold the whole tube
DROP = -0.70
GAP = 0.55  # half the distance between two tubes


def holes(rows, across, first, pitch, skip=0):
    """Rows of round holes for the sleeve and the muzzle brake: dark, sunken
    dots in the baked maps, because cut holes would break the budget. Every
    skip-th row round the tube is left plain, where the rods run."""
    def paint(n, c, r):
        x = n.new("SeparateXYZ", {0: n.pos})
        turn = n.math("ARCTAN2", n.math("SUBTRACT", x.outputs[0], GAP), n.math("SUBTRACT", x.outputs[2], DROP))
        u = n.math("MULTIPLY", n.math("SUBTRACT", n.math("FRACT", n.math("ADD", n.math("MULTIPLY", turn, across / TAU), 0.5)), 0.5), 1.0)
        v = n.math("DIVIDE", n.math("SUBTRACT", x.outputs[1], first), pitch)
        inside = n.math("MULTIPLY", n.math("GREATER_THAN", v, 0.0), n.math("LESS_THAN", v, float(rows)))
        w = n.math("SUBTRACT", n.math("FRACT", v), 0.5)
        d = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", w, w)))
        if skip:
            row = n.math("FLOORED_MODULO", n.math("FLOOR", n.math("ADD", n.math("MULTIPLY", turn, across / TAU), 0.5)), float(skip))
            inside = n.math("MULTIPLY", inside, n.math("GREATER_THAN", row, 0.5))
        k = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(d, 0.27, 0.35)), inside)
        return n.mix(k, c, rgb(0x141414)), r, (n.math("SUBTRACT", 1.0, k), 0.02)
    return paint


def tube(p):
    m = Mesh("tube")
    C = f"{p}.clay"
    y = lambda px: -(2.95 / 2 - (px - 60) * A)
    turned = lambda stations, mat=C, sides=16, **k: m.lathe([(y(a), r * R) for a, r in stations], mat, sides=sides, **k)
    # Muzzle brake on a thin barrel.
    turned([(120, 0), (120, 16), (60, 17), (60, 28), (85, 28), (88, 53), (346, 53), (350, 28), (505, 28)], f"{p}.brake.clay", 12, caps=False, flow=1)
    # Dark core: a half shell over two growths, seen between rods and sleeve.
    m.prism([(86 * R * cos(pi * i / 6), 86 * R * sin(pi * i / 6)) for i in range(7)], y(590), y(470), C, axis="y", bevel=0)
    for a, r in ((540, 62), (800, 74)):
        m.ball((0, y(a), -10 * R), (r * R, 46 * A, r * R), C, sides=8, rings=5)
    # Perforated sleeve with rolled rims, then two discs and the black end cap.
    turned([(585, 121), (593, 121), (593, 116), (766, 116), (766, 121), (774, 121)], f"{p}.sleeve.clay", 16)
    turned([(774, 80), (820, 80), (820, 114), (840, 114), (840, 104), (862, 104), (862, 116), (920, 116), (920, 52), (985, 36)])
    # Front cage: four bent rods carrying springs, joined by a ring.
    for i in range(4):
        m.xf = Matrix.Rotation(i * TAU / 4, 4, "Y")
        m.tube([(0, y(a), r * R) for a, r in ((308, 45), (305, 90), (325, 108), (400, 109), (590, 109))], 5 * R, C, sides=4, caps=False)
        coil = []
        for k in range(5):
            a = 408 + k * 35
            coil += [(y(a), 5.5 * R), (y(a + 17), 11 * R)]
        m.lathe(coil, C, at=(0, 0, 109 * R), sides=4, caps=False)
        m.xf = Matrix()
    hoop = lambda a, r: turned([(a - 6, r - 4), (a, r + 5), (a + 6, r - 4), (a - 6, r - 4)], sides=14, caps=False, flow=1)
    hoop(395, 109)
    # Rear cage: six rods and three hoops round the glowing growth.
    for i in range(6):
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 6, 4, "Y")
        m.tube([(0, y(a), r * R) for a, r in ((958, 30), (962, 98), (1312, 102), (1322, 84))], 5 * R, C, sides=4, caps=False)
        m.xf = Matrix()
    for a in (1085, 1195, 1312):
        hoop(a, 101)
    # The growth sheds its fibres downwards.
    rows = []
    for j in range(9):
        t = pi * j / 8
        ring = []
        for i in range(14):
            a = i * TAU / 14
            low = max(0, -sin(a))
            shag = 1 + (0.08 + 0.30 * low) * (1 if (i + j) % 2 else -0.15) * sin(t)
            r = 86 * sin(t) ** 0.7 * shag
            ring.append(m.v((r * R * cos(a), y(1148 - 170 * cos(t)), r * R * sin(a) - 8 * R * low * sin(t))) if 0 < j < 8 else None)
        if ring[0] is None:
            ring = [m.v((0, y(1148 - 170 * cos(t)), 0))] * 14
        rows.append(ring)
    m.grid(rows, C, wrap=True, flip=True)
    return m.object()


def light():
    p = "light-disruptor-beam"
    material(f"{p}.clay", 0x9A9A96, 0.6, 0.1)
    y = lambda px: -(2.95 / 2 - (px - 60) * A)
    material(f"{p}.sleeve.clay", 0x9A9A96, 0.6, 0.1, custom=holes(5, 24, y(606), 29.5 * A, 6))
    material(f"{p}.brake.clay", 0x9A9A96, 0.6, 0.1, custom=holes(3, 6, y(130), 82 * A))
    left = tube(p)
    left.name = "tube_l"
    left.matrix_world = Matrix.Translation((GAP, 0, DROP))
    place(left, "tube_r", (-GAP, 0, DROP))
    # The plates show no fixing. A short yoke joins the two sleeves.
    m = Mesh("yoke")
    m.box((-GAP - 0.14, -0.13, -0.29), (GAP + 0.14, 0.17, -0.13), f"{p}.clay", 0.05)
    m.box((-0.18, -0.32, -0.20), (0.18, 0.36, 0.0), f"{p}.clay", 0.05)
    yoke = m.object()
    bake([left, yoke], 512, occlusion=0.6)
    socket("mount", (0, 0, 0), None, aim=(0, -1, 0))
    socket("muzzle", (0, y(60), DROP), None, aim=(0, -1, 0))


MODELS = {
    "light-disruptor-beam": (light, {
        "kind": "pod", "space": "city", "status": "blockout", "fits": "weapon", "cells": [2, 2],
        "covers": ["VEQUIPMENTTYPE_LIGHT_DISRUPTOR_BEAM"],
        "inferred": ["yoke and saddle", "end of the rear cage"]}),
}
