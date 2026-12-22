"""Transport modules: one open crate, three interiors (plates V32 to V34;
VEHEQUIP icons 39 to 41). Geometry only until the pilots' finish is approved.

The original always shows the crate without roof and front wall. The origin is
the middle of its underside and the open side faces forward."""

from kit import *

W, D, H = 2.80, 2.76, 2.09  # 2 x 2 cells; depth and height from the plate's perspective


def shell(p):
    """Floor, back and side walls, with framed and cross-braced outsides."""
    m = Mesh("crate")
    C = f"{p}.clay"
    x, y = W / 2, D / 2
    m.box((-x + 0.08, -y + 0.015, 0.015), (x - 0.08, y - 0.03, 0.15), C, 0.015)
    m.box((-x + 0.12, y - 0.16, 0.10), (x - 0.12, y - 0.06, H - 0.02), C, 0.01)
    for s in (-1, 1):
        # A thin sheet in a deep frame; the front post is the thick light edge.
        across = lambda a, b: sorted((s * a, s * b))
        def part(a, b, f0, f1, z0, z1, bevel=0.025):
            lo, hi = across(a, b)
            m.box((lo, f0, z0), (hi, f1, z1), C, bevel)
        part(x - 0.17, x - 0.10, -y + 0.05, y - 0.05, 0.10, H - 0.04, 0.01)
        part(x - 0.26, x, -y, -y + 0.15, 0.0, H)
        part(x - 0.16, x, y - 0.18, y, 0.0, H)
        part(x - 0.19, x - 0.01, -y + 0.10, y - 0.10, H - 0.15, H - 0.01)
        part(x - 0.15, x - 0.01, -y + 0.10, y - 0.10, 0.01, 0.20)
        # Cross brace: a round tube, broken at the crossing, over a flat strap.
        f0, f1, z0, z1 = -y + 0.17, y - 0.19, 0.22, H - 0.17
        for a, b in ((0.03, 0.44), (0.56, 0.97)):
            m.tube([(s * (x - 0.06), lerp(f1, f0, t), lerp(z1, z0, t)) for t in (a, b)], 0.05, C, sides=8)
        run = Vector((0, f1 - f0, z0 - z1))
        m.xf = Matrix.Translation((s * (x - 0.085), (f0 + f1) / 2, (z0 + z1) / 2)) @ Matrix.Rotation(math.atan2(run.z, run.y), 4, "X")
        n = run.length / 2 - 0.06
        m.box((-0.025, -n, -0.10), (0.025, n, 0.10), C, 0.01)
        # Holes along the strap, as raised rings in the clay.
        for k in range(12):
            m.lathe([(s * 0.02, 0.075), (s * 0.04, 0.07), (s * 0.04, 0.05), (s * 0.026, 0.045), (s * 0.026, 0.0)], C, axis="x", at=(0, lerp(-n, n, (k + 0.5) / 12), 0), sides=6, caps=False, flow=s)
        m.xf = Matrix()
    # Outside of the back wall, framed like the sides.
    m.box((-x + 0.10, y - 0.17, H - 0.15), (x - 0.10, y - 0.01, H - 0.01), C, 0.025)
    m.box((-x + 0.10, y - 0.14, 0.01), (x - 0.10, y - 0.01, 0.20), C, 0.025)
    return m


def cargo(m, p):
    """Two roller tracks in the floor, and a door with two lamps at the back."""
    C = f"{p}.clay"
    for cx in (-0.70, 0.49):
        for e in (-0.27, 0.27):
            m.box((cx + e - 0.015, -1.27, 0.13), (cx + e + 0.015, 0.78, 0.175), C, 0.005)
        for k in range(13):
            m.lathe([(-0.24, 0.045), (0.24, 0.045)], C, axis="x", at=(cx, -1.20 + k * 0.16, 0.16), sides=6)
    back = D / 2 - 0.16
    m.box((0.02, back - 0.03, 0.17), (1.10, back + 0.02, H - 0.08), C, 0.012)
    m.box((0.69, back - 0.08, 1.73), (1.16, back - 0.01, 1.80), C, 0.02)
    m.box((0.70, back - 0.08, 0.99), (0.90, back - 0.01, 1.05), C, 0.02)


def module(p, fill):
    def make():
        material(f"{p}.clay", 0x9A9A96, 0.6, 0.1)
        m = shell(p)
        fill(m, p)
        ob = m.object()
        bake([ob], 512, occlusion=0.8)
        socket("mount", (0, 0, 0), None, aim=(0, -1, 0))
    return make


MODELS = {
    "cargo-module": (module("cargo-module", cargo), {
        "kind": "pod", "space": "city", "status": "blockout", "fits": "general", "cells": [2, 2],
        "covers": ["VEQUIPMENTTYPE_CARGO_MODULE"],
        "inferred": ["back and right outside walls", "underside"]}),
}
