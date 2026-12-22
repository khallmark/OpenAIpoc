"""Colours, materials and fittings shared by all vehicle equipment.

This is the place to change the style. Every item takes its surfaces from
COATS and its lights from LIGHTS by name, so one edit here restyles the whole
family. Rebuild all equipment after a change."""

from types import SimpleNamespace

from kit import *

CELL = 1.46  # one equipment cell in city units, the pitch of the Valkyrie's screen

# ------------------------------------------------------------------ patterns


def brushed(light, grain=0.7):
    """Fine streaks along the item, as on the silver pods."""
    def paint(n, c, r):
        s = n.noise(1.0, 4, n.scaled((9, grain, 9)), 0.7)
        return n.mix(n.ramp(s, 0.3, 0.75), c, rgb(light)), n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.25)), (s, 0.003)
    return paint


def pebbled(light, size=14, depth=0.012):
    """Hammered or leathery skin: brass castings, jade shells."""
    def paint(n, c, r):
        s = n.noise(size, 3, rough=0.6)
        k = n.ramp(s, 0.38, 0.66)
        return n.mix(n.math("MULTIPLY", k, 0.55), c, rgb(light)), n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", 0.5, k), 0.18)), (k, depth)
    return paint


def cells(ridge, size, width=0.16, depth=0.05, dark=0x0B0A05):
    """Alien casing: sunken plates in a net of raised veins."""
    def paint(n, c, r):
        v = n.new("VectorMath", {0: n.pos, 1: n.new("TexNoise", {"Vector": n.pos, "Scale": size * 0.6, "Detail": 2}).outputs[1]}, operation="ADD").outputs[0]
        d = n.cells(size, "DISTANCE_TO_EDGE", v)
        k = n.math("SUBTRACT", 1.0, n.ramp(d, width * 0.35, width))
        rim = n.math("MULTIPLY", n.ramp(d, width * 0.7, width), n.math("SUBTRACT", 1.0, n.ramp(d, width, width * 1.8)))
        tone = n.mix(n.ramp(n.noise(size * 0.7, 4), 0.3, 0.7), c, n.mix(0.5, c, rgb(dark)))
        tone = n.mix(n.math("MULTIPLY", rim, 0.75), tone, rgb(dark))
        lit = n.mix(n.ramp(n.noise(size * 2.2, 3), 0.35, 0.7), rgb(ridge), n.mix(0.45, rgb(ridge), rgb(dark)))
        return n.mix(k, tone, lit), n.math("SUBTRACT", r, n.math("MULTIPLY", k, 0.12)), (k, depth)
    return paint


def shaggy(light, tip):
    """Hanging fibres, combed down and drawn by streaks."""
    def paint(n, c, r):
        s = n.noise(1.0, 4, n.scaled((26, 26, 3.5)), 0.75)
        t = n.noise(1.0, 3, n.scaled((55, 55, 6)), 0.6)
        c = n.mix(n.ramp(s, 0.32, 0.66), c, rgb(light))
        return n.mix(n.math("MULTIPLY", n.ramp(t, 0.55, 0.72), 0.8), c, rgb(tip)), r, (s, 0.05)
    return paint


def printed(ink, base):
    """Rows of tiny lettering on a maker's plate."""
    def paint(n, c, r):
        x = n.new("SeparateXYZ", {0: n.pos}).outputs
        row = n.math("GREATER_THAN", n.math("FRACT", n.math("MULTIPLY", x[2], 24)), 0.62)
        word = n.math("GREATER_THAN", n.noise(1.0, 1, n.scaled((26, 26, 40))), 0.5)
        return n.mix(n.math("MULTIPLY", n.math("MULTIPLY", row, word), 0.75), c, rgb(ink)), r, (row, 0.0005)
    return paint


# ------------------------------------------------------------------ surfaces
# name: (material slot, colour, roughness, metal, everything else)
WORN = dict(wear=(0x80858D, 0.6), bevel=0.03)
SOOT = dict(grime=(0x26272B, 0.7), grime_size=0.6)
COATS = {
    "steel": ("plate", 0xC4C6CA, 0.33, 0.95, dict(custom=brushed(0x9A9DA3), wear=(0xF0F1F4, 0.6), bevel=0.035, **SOOT)),
    "black": ("dark", 0x1D1F24, 0.45, 0.7, dict(vary=(0x31343A, 3, 0.8), **WORN)),
    "copper": ("trim", 0x77593A, 0.4, 1.0, dict(grime=(0x1C1510, 0.6), bevel=0.03)),
    "chrome": ("chrome.trim", 0xDFE2E9, 0.16, 1.0, dict(grime=(0x3A3C44, 0.5), grime_size=0.4, bevel=0.03)),
    "brass": ("brass.plate", 0xA9A06E, 0.38, 0.75, dict(custom=pebbled(0xC8C092, 22, 0.004), grime=(0x2A230E, 0.75), grime_size=0.6, wear=(0xF3EDB4, 0.6), bevel=0.035)),
    "bronze": ("bronze.plate", 0x9C6526, 0.27, 0.95, dict(custom=pebbled(0xA8702E, 9, 0.002), grime=(0x1E1006, 0.75), grime_size=0.8, wear=(0xF0BE6A, 0.65), bevel=0.05)),
    "umber": ("umber.plate", 0x5A3A16, 0.34, 0.9, dict(custom=pebbled(0x6E4A1E, 9, 0.003), grime=(0x120A04, 0.75), grime_size=0.8, wear=(0xC98F48, 0.6), bevel=0.05)),
    "gunmetal": ("gun.dark", 0x24272B, 0.24, 0.85, dict(vary=(0x3B4046, 1.6, 0.6), wear=(0xA5ABB2, 0.55), bevel=0.05)),
    "graphite": ("frame.dark", 0x4A4C52, 0.48, 0.75, dict(vary=(0x5E6067, 2.2, 0.7), wear=(0x9EA2AA, 0.6), bevel=0.03, **SOOT)),
    "olive": ("paint", 0x33491F, 0.5, 0.2, dict(vary=(0x263716, 2, 0.8), wear=(0x8C937F, 0.4), bevel=0.03)),
    "red": ("red.paint", 0xA5080B, 0.26, 0.3, dict(vary=(0x7E0507, 1.2, 0.7), grime=(0x240203, 0.6), grime_size=0.8, wear=(0xD9A9A0, 0.45), bevel=0.05)),
    "blue": ("blue.paint", 0x1620B4, 0.26, 0.3, dict(vary=(0x0E1684, 1.2, 0.7), grime=(0x04062A, 0.6), wear=(0xA9B2E2, 0.45), bevel=0.03)),
    "jade": ("jade.paint", 0x3E8F69, 0.5, 0.25, dict(custom=pebbled(0x62B88F, 28, 0.008), grime=(0x0C2B1D, 0.7), grime_size=0.7, wear=(0xA9E0C4, 0.35), bevel=0.03)),
    "warhead": ("claw", 0xC01A14, 0.38, 0.1, dict(bevel=0)),
    "amber": ("amber.claw", 0xD8861A, 0.36, 0.15, dict(vary=(0xB4640E, 1.5, 0.5), bevel=0)),
    "ochre": ("claw", 0xC98A24, 0.45, 0.3, {}),
    "white": ("white.plate", 0xDADCE2, 0.42, 0.25, dict(vary=(0xBFC2C9, 3, 0.6), bevel=0.02)),
    "label": ("label.paint", 0x1A168C, 0.35, 0.2, dict(custom=printed(0xC9CCEE, 0x1A168C), bevel=0)),
    "warning": ("warning.paint", 0xC2231C, 0.4, 0.1, dict(custom=printed(0xF6E9E4, 0xC2231C), bevel=0)),
    "cable": ("cable.grip", 0xB3161A, 0.5, 0.0, dict(bevel=0)),
    "vine": ("vine.grip", 0x1F9A2C, 0.45, 0.0, dict(bevel=0)),
    "rubber": ("grip", 0x101114, 0.72, 0.0, dict(vary=(0x202226, 4, 0.6), bevel=0.02)),
    "leather": ("red.suit", 0xA31712, 0.44, 0.0, dict(vary=(0x7C0F0C, 3, 0.7), grime=(0x260403, 0.6), grime_size=0.3, bevel=0.03)),
    "cream": ("suit", 0xDCCFA6, 0.6, 0.0, dict(vary=(0xBFB081, 2.5, 0.6), grime=(0x4A3F26, 0.7), grime_size=0.3, bevel=0.03)),
    "moss": ("hide", 0x3D5516, 0.42, 0.15, dict(custom=cells(0xB87A24, 3.6))),
    "maroon": ("hide", 0x5A1410, 0.40, 0.15, dict(custom=cells(0xC06A1E, 3.6))),
    "scales": ("hide", 0x4B4C4C, 0.44, 0.3, dict(custom=cells(0x7D7A1E, 6.5, 0.12, 0.03), grime=(0x0A0C06, 0.7), grime_size=0.6)),
    "amberweb": ("web.hide", 0x4A3A10, 0.45, 0.2, dict(custom=cells(0xB87A24, 7.0, 0.10, 0.02), bevel=0.02)),
    "vein": ("vein", 0xB9681F, 0.38, 0.2, dict(vary=(0x8A4712, 4, 0.7), grime=(0x2A1405, 0.6), grime_size=0.3, bevel=0.02)),
    "shag": ("shag.hide", 0x123F08, 0.75, 0.0, dict(custom=shaggy(0x5FE01E, 0xE6FF7A), bevel=0)),
}
# name: (colour, strength)
LIGHTS = {
    "beam": (0x6FD0FF, 3), "jet": (0x8FD8FF, 4), "plasma": (0x7DFFB0, 3), "ember": (0xFF5A1E, 3),
    "toxic": (0x4CFF2A, 3), "lamp": (0xFF2418, 2.5), "pale": (0xDDE8FF, 3),
}


def coat(p, *names):
    """Create the named surfaces for model p and return their material names."""
    made = SimpleNamespace()
    for name in names:
        if name in LIGHTS:
            hue, power = LIGHTS[name]
            slot = "glow" if not any(n in LIGHTS for n in vars(made)) else f"{name}.glow"
            material(f"{p}.{slot}", hue)
            PAINT[f"{p}.{slot}"]["glow"] = power
        else:
            slot, hue, rough, metal, more = COATS[name]
            material(f"{p}.{slot}", hue, rough, metal, **more)
        setattr(made, name, f"{p}.{slot}")
    return made


# ------------------------------------------------------------------ workmanship
# Seams, rivets and vents are drawn into the maps in the coordinates of their
# object: they cost no triangles, and copies that share a map share them too.


def axes(n):
    """The object's own x, y and z."""
    return n.new("SeparateXYZ", {0: n.new("TexCoord").outputs["Object"]}).outputs


def _line(n, d, half):
    return n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", d), half * 0.6, half * 1.6))


def seam(at, half=0.012, axis=1):
    """An engraved line across the item at one station."""
    return lambda n, x: (_line(n, n.math("SUBTRACT", x[axis], at), half), -1.0)


def panel(y0, y1, a0, a1, r, z=0.0, half=0.012):
    """The outline of a hatch on both flanks of a round body: a0 and a1 are
    degrees above the horizon, r its radius and z the height of its axis."""
    def mark(n, x):
        a = n.math("ARCTAN2", n.math("SUBTRACT", x[2], z), n.math("ABSOLUTE", x[0]))
        u = n.math("SUBTRACT", n.math("ABSOLUTE", n.math("SUBTRACT", x[1], (y0 + y1) / 2)), abs(y1 - y0) / 2)
        v = n.math("SUBTRACT", n.math("ABSOLUTE", n.math("MULTIPLY", n.math("SUBTRACT", a, math.radians((a0 + a1) / 2)), r)), math.radians(a1 - a0) / 2 * r)
        return _line(n, n.math("MAXIMUM", u, v), half), -1.0
    return mark


def hatch(lo, hi, axes_=(0, 1), half=0.014):
    """The outline of a hatch on a flat face, on two of the three axes."""
    def mark(n, x):
        d = [n.math("SUBTRACT", n.math("ABSOLUTE", n.math("SUBTRACT", x[k], (a + b) / 2)), (b - a) / 2) for k, a, b in zip(axes_, lo, hi)]
        return _line(n, n.math("MAXIMUM", *d), half), -1.0
    return mark


def rivets(at, count, r, size=0.022, z=0.0):
    """A ring of round heads about the item's long axis."""
    def mark(n, x):
        a = n.math("ARCTAN2", n.math("SUBTRACT", x[2], z), x[0])
        u = n.math("MULTIPLY", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", a, count / TAU)), 0.5), TAU * r / count)
        v = n.math("SUBTRACT", x[1], at)
        d = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", v, v)))
        return n.math("SUBTRACT", 1.0, n.ramp(d, size * 0.6, size * 1.3)), 1.0
    return mark


def pierced(pitch, size, at, axes_=(1, 2)):
    """A row of round holes along the first axis; at is where the row lies on
    the second."""
    def mark(n, x):
        u = n.math("MULTIPLY", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", x[axes_[0]], pitch)), 0.5), pitch)
        v = n.math("SUBTRACT", x[axes_[1]], at)
        d = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", v, v)))
        return n.math("SUBTRACT", 1.0, n.ramp(d, size * 0.85, size * 1.15)), -1.0
    return mark


def worked(p, name, base, *marks, ink=0x17181C, deep=0.02, **over):
    """A coat with marks worked into it; returns the material's name. A mark
    gives (mask, +1 for raised or -1 for sunken)."""
    slot, hue, rough, metal, more = COATS[base]
    more = {**more, **over}
    under = more.pop("custom", None)

    def paint(n, c, r):
        h = 0.0
        if under:
            c, r, (s, d) = under(n, c, r)
            h = n.math("MULTIPLY", s, d / deep)
        x = axes(n)
        for mark in marks:
            k, way = mark(n, x)
            c = n.mix(n.math("MULTIPLY", k, 0.85 if way < 0 else 0.35), c, rgb(ink))
            h = n.math("ADD", h, n.math("MULTIPLY", k, way))
        return c, r, (h, deep)
    full = f"{p}.{name}.{slot.split('.')[-1]}"
    material(full, hue, rough, metal, custom=paint, **more)
    return full


# ------------------------------------------------------------------ fittings


def pod(cells_, slot, item, status="pilot", **more):
    return {"kind": "pod", "space": "city", "status": status, "cells": cells_, "fits": slot, "covers": [f"VEQUIPMENTTYPE_{item}"], **more}


def finish(objects, tip=None, parent=None, exhaust=None, occlusion=0.8):
    """Bake the finished nodes and add the attachment points."""
    bake(objects, 512, occlusion=occlusion)
    parent = parent or objects[0]
    socket("mount", (0, 0, 0), None, aim=(0, -1, 0))
    if tip:
        socket("muzzle", tip, None, aim=(0, -1, 0))
    if exhaust:
        socket("exhaust", exhaust, None, aim=(0, 1, 0))


def saddle(m, mat, front, back, z=0.0, deep=0.42):
    """The block between a hanging weapon and its mount."""
    m.box((-0.16, -front, z - deep), (0.16, -back, z), mat, 0.05)


def bolt(m, mat, at, r, turn=0.0, high=0.05, sides=8, side=1):
    """A round bolt head standing on a barrel-shaped flank: at is (radius,
    forward, axis height), turn the degrees above the horizon."""
    keep = m.xf.copy()
    m.xf = keep @ Matrix.Translation((0, -at[1], at[2])) @ Matrix.Rotation(-side * math.radians(turn), 4, "Y")
    m.lathe([(side * (at[0] - 0.05), r), (side * (at[0] + high), r * 0.92), (side * (at[0] + high), r * 0.5), (side * (at[0] + high * 0.4), 0.0)], mat, axis="x", sides=sides, caps=False, flow=side)
    m.xf = keep
