"""The Astrodrome's goal: three rings, one behind the other, between two
uprights on a single leg. Leg and rings are separate, because some goals stand
on a wall instead."""

from fairground_parts import *

USES = ["fairground_parts.py"]

LEAN = math.radians(22)
WIDE = 19.2


def surfaces(p, *names):
    make = {
        "post": lambda: paint(f"{p}.post.paint", 0x7C3F6C, rough=0.38, metal=0.15, vary=(0x673158, 0.3, 0.35), grime=(0x35182F, 0.3), bevel=0.06),
        "knob": lambda: paint(f"{p}.knob.paint", 0xA84FA2, rough=0.3, metal=0.1, bevel=0.06),
        "joint": lambda: paint(f"{p}.joint.dark", 0x1B1B1D, rough=0.55, metal=0.2, bevel=0.06),
        "foot": lambda: paint(f"{p}.foot.plate", 0x63676A, rough=0.42, metal=0.8, vary=(0x4F5356, 0.4, 0.4), grime=(0x2B2A27, 0.35), bevel=0.08),
        "outer": lambda: paint(f"{p}.outer.trim", 0xCFA24A, rough=0.26, metal=0.95, vary=(0xB08330, 0.3, 0.35), bevel=0.0),
        "middle": lambda: paint(f"{p}.middle.paint", 0xB52C70, rough=0.24, metal=0.35, bevel=0.0),
        "inner": lambda: paint(f"{p}.inner.paint", 0x1233CC, rough=0.22, metal=0.35, bevel=0.0),
    }
    return {n: make[n]() for n in names}


def hoop(m, r, thick, out, mat, around, sides):
    """A ring around the goal's axis, `out` along it from the uprights."""
    rows, hearts = [], []
    for i in range(around):
        a = i * TAU / around

        def point(s, along):
            up = s * sin(a)
            return Vector((along * cos(LEAN) - up * sin(LEAN), -s * cos(a), 10.6 * TALL + up * cos(LEAN) + along * sin(LEAN)))
        rows.append([point(r + thick * cos(b), out + thick * sin(b)) for b in (j * TAU / sides for j in range(sides))])
        hearts.append(point(r, out))
    skin(m, rows, mat, hearts, wrap=True, close=True)


def goal():
    M = surfaces("ring-goal", "post", "knob", "joint", "outer", "middle", "inner")
    m = Mesh("goal")
    bend = [(WIDE, 2.4), (WIDE - 0.25, 1.65), (WIDE - 0.85, 1.05), (WIDE - 1.8, 0.8)]
    m.tube([at(0, -WIDE, 16.4), *(at(0, -y, h) for y, h in bend), *(at(0, y, h) for y, h in reversed(bend)), at(0, WIDE, 16.4)], 0.98, M["post"], sides=10, caps=False)
    for y in (-WIDE, WIDE):
        turned(m, [(16.2, 0.95), (16.35, 1.28), (16.85, 1.28), (17.35, 0.85), (17.55, 0.0)], [M["knob"]] * 4, 10, centre=(0, y))
        turned(m, [(5.0, 0.95), (5.1, 1.45), (6.7, 1.45), (6.8, 0.95)], [M["joint"]] * 3, 10, centre=(0, y))
    turned(m, [(0.0, 1.7), (1.5, 1.7), (1.7, 0.7), (1.8, 0.0)], [M["joint"]] * 3, 10)
    hoop(m, 15.3, 0.8, 0, M["outer"], 40, 8)
    hoop(m, 8.2, 0.8, 4.6, M["middle"], 28, 8)
    hoop(m, 3.9, 1.0, 9, M["inner"], 20, 8)
    bake([m.object()], 512, occlusion=2.0)


def leg():
    M = surfaces("ring-goal-leg", "post", "joint", "foot")
    m = Mesh("leg")
    f, q, j = M["foot"], M["post"], M["joint"]
    turned(m, [(0.0, 2.0), (7.3, 2.0), (7.6, 1.75), (7.7, 1.25), (18.6, 1.25), (18.7, 1.7), (TOP, 1.7), (TOP, 0.0)], [f, f, f, q, j, j, j], 12)
    bake([m.object()], 512, occlusion=2.0)


SAME = {"kind": "prop", "space": "ground", "status": "pilot"}
MODELS = {
    "ring-goal": (goal, {**SAME, "covers": ["10F241", "10F242", "10F246", "10F247"],
        "inferred": ["the rings float; the sprites show nothing holding them"]}),
    "ring-goal-leg": (leg, {**SAME, "covers": ["10F243", "10F248"], "inferred": []}),
}
