"""Low platform with a flat top and five lipped tiers, in three pieces of one
tile: the middle repeats on some maps. Units walk over it, so the top is where
the map's record puts their feet: 12.5 steps in the People Tubes, as drawn, and
15 in the Shopping Mall, where the same drawing is taller here to meet them."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]

REAR, TOP = 3.4, 12.5
# Each tier's lip: its reach, where it stops at the far end, and its height.
LIPS = [(15.2, 4.2, 11.5), (17.5, 3.2, 9.25), (19.7, 2.2, 7), (22.1, 1.2, 4.75), (24, 0.3, 2.5)]


def ramp(h):
    """How far the sloping near end reaches at a height."""
    return 9.5 + 14.2 * (12.1 - h) / 12.1


def levels():
    """(reach, far end, height, setback, surface) from the top plate down: a
    tread to each lip, then the dark slot under it."""
    out = [(11.3, 5.2, 12.1, 0, "step")]
    for i, (x, far, h) in enumerate(LIPS):
        out += [(x, far, h, 0, "step"), (x, far, h - 0.6, 0, "lip"), (x - 1.1, far + 0.7, h - 0.8, 1.1, "gap")]
        if i < 4:
            out.append((x + 0.9, far - 0.4, LIPS[i + 1][2] + 0.35, 0.9, "gap"))
    return out + [(23.3, 1, 1.5, 0.8, "gap"), (23.7, 0.6, 0, 0.4, "step")]


def path(x, far, h, setback, part, z):
    if part == "middle":
        return [(x, 0, z(h)), (x, 24, z(h))]
    if part == "front":
        end, r, way, seam, stop = ramp(h) - 0.15 - setback, 5, 1, 0, 10.7
    else:
        end, r, way, seam, stop = far, 2, -1, 24, REAR
    turn = []
    for i in range(6):
        a = i * pi / 10
        turn.append((10.8 + (x - 10.8) * cos(a) ** 0.8, end - way * r * (1 - sin(a) ** 0.8), z(h)))
    return [(x, seam, z(h)), *turn, (stop, end, z(h))]


def plinth(name, part, walk, top, step, lip, gap):
    """walk is the height of the top, in map steps. The tiers share the rise."""
    def z(steps):
        return steps * RISE * walk / TOP

    def build():
        def look(piece, *args, **options):
            return material(f"{name}.{piece}", *args, **options).name

        ink = {
            "top": look("top.paint", top, 0.85, bevel=0),
            "step": look("tread.plate", step, 0.85, bevel=0.1),
            "lip": look("lip.trim", lip, 0.32, 0.45, bevel=0.15),
            "gap": look("slot.dark", gap, 0.85, bevel=0),
        }
        m = tiled("plinth")
        steps = levels()
        rows = [path(*s[:4], part, z) for s in steps]
        skin(m, rows, [ink[s[4]] for s in steps[1:]], back=part == "back")
        if part == "middle":
            face(m, [(REAR, 24, 0), (REAR, 0, 0), (REAR, 0, z(12.1)), (REAR, 24, z(12.1))], ink["top"])
        elif part == "back":
            face(m, [(REAR, 24, 0), *(r[-1] for r in rows[::-1]), (REAR, 24, z(12.1))], ink["top"])
        else:
            high, low = ramp(12.1), ramp(0)
            face(m, [(REAR, low, 0), (REAR, 0, 0), (REAR, 0, z(12.1)), (REAR, high, z(12.1))], ink["top"])
            face(m, [(10.9, low, 0), (REAR, low, 0), (REAR, high, z(12.1)), (10.9, high, z(12.1))], ink["top"])
            # The polished string that the tiers stop against; it widens downward.
            polish = look("string.trim", 0xE6E8E8, 0.18, 0.3, bevel=0.15)
            under = [(10.7, high - 0.5, z(12.1)), (12.7, high - 0.5, z(12.1)), (15.4, low - 1.1, 0), (10.7, low - 0.5, 0)]
            over = [(10.7, high + 0.4, z(12.1)), (12.7, high + 0.2, z(12.1)), (15.4, low - 0.4, 0), (10.7, low + 0.3, 0)]
            face(m, over, polish)
            face(m, under[::-1], polish)
            for j in range(4):
                k = (j + 1) % 4
                face(m, [under[j], under[k], over[k], over[j]], polish)

        outline = {
            "front": [(0, 0), (11.6, 0), (11.6, 7.6), (11.2, 8.7), (1.2, 17), (0, 17.2)],
            "middle": [(0, 0), (11.6, 0), (11.6, 24), (0, 24)],
            "back": [(0, 0), (1, 0), (4.8, 1.8), (9.8, 5.8), (11.2, 7.6), (11.6, 9.4), (11.6, 24), (0, 24)],
        }[part]
        m.prism(outline, z(12), z(TOP), ink["top"], axis="z", bevel=0)
        if part == "front":
            lens = look("lens.paint", 0xDADCDC, 0.15)
            m.lathe([(z(TOP - 0.1), 3), (z(TOP + 0.12), 3), (z(TOP + 0.35), 2.2), (z(TOP + 0.45), 0.01)], lens, axis="z", at=(7.2, 4.4, 0), sides=16, caps=False, squash=(1, 1.25))
        if part == "back":
            for r, up, piece in ((2.6, 0.12, "lip"), (1.9, 0.2, "gap"), (1.1, 0.28, "lip")):
                m.box((7 - r, 9.4 - r, z(TOP - 0.1)), (7 + r, 9.4 + r, z(TOP + up)), ink[piece], 0)
        bake([m.object()], 512, margin=4)
    return build


PAINT_JOBS = {
    "shop": ((15, 0x201818, 0x363C3C, 0x9A9A9A, 0x0C0C0C), ("12F108", "12F109", "12F110")),
    "tubes": ((12.5, 0x232318, 0x343640, 0x8C9486, 0x0A0A08), ("35F172", "35F173", "35F174")),
}
MODELS = {
    f"tiered-plinth-{where}-{part}": prop(plinth(f"tiered-plinth-{where}-{part}", part, *look), [tile], ["straight rear side", *(["turn at the far end"] if part == "back" else [])])
    for where, (look, tiles) in PAINT_JOBS.items()
    for part, tile in zip(("front", "middle", "back"), tiles)
}
