"""Hoverbike and Blazer Turbo Bike. Plans from the VBIKEFLY and VBIKGRND
equipment screens, sides and noses from the 12BIKE2 and 13BIKE plates. Both
are a cowl, a saddle and a tail with a slatted back rest. u runs back from the
nose and z up from the belly."""

from xcom_craft_parts import *
from craft_seams_parts import CraftMesh

LONG = 10.7
MID = 1.7
F = lambda u: LONG / 2 - u
Z = lambda z: z - MID


def slots_for(p):
    return (f"{p}.{s}" for s in ("paint", "trim", "dark", "visor"))


def shell(m, keys, mat, steps, x=0.0, power=2.4, n=28, tip=0.5):
    """Hull at x from [(u, half width, bottom, top)]. Its last tip units
    round off like an egg, with the rings closer together there."""
    h = Hull([(F(u), w, Z(lo), Z(hi)) for u, w, lo, hi in keys], power)
    flat, f0, f1 = h.at, F(keys[-1][0]), F(keys[0][0])

    def at(f, a, out=0.0):
        near = min(1, max(0, min(f - f0, f1 - f)) / tip)
        k = max(0.05, math.sqrt(1 - (1 - near) ** 2))
        px, _, pz = flat(f, a, out)
        mid = (flat(f, 0)[2] + flat(f, pi)[2]) / 2
        return px * k + x, f, mid + (pz - mid) * k

    h.at = at
    where = [lerp(f0, f1, 0.4 * k / steps + 0.3 * (1 - cos(pi * k / steps))) for k in range(steps + 1)]
    loft(m, [[at(f, (i + 0.5) * TAU / n) for i in range(n)] for f in where], mat)
    return h


def headlamp(m, p, hull, u, a, r, turn):
    """Lens in a rolled socket on the skin, turned outwards by turn."""
    q = hull.at(F(u), a, 0.0)
    m.xf = Matrix.Translation((q[0], -q[1], q[2])) @ Matrix.Rotation(turn, 4, "Z")
    turned(m, [(-0.75, r * 1.25), (0.02, r * 1.42), (0.10, r * 1.36), (0.10, r * 1.22), (-0.05, r * 1.02)], f"{p}.paint", sides=20, caps=False, flow=-1)
    lamp(m, p, 0, 0.06, 0, r, 0.3, 16)
    m.xf = Matrix()


def backrest(m, p, x, u, z, r):
    """Dark, slatted disc in a rolled ring that faces the rider."""
    turned(m, [(F(u + 0.6), r * 0.9), (F(u), r * 1.02), (F(u - 0.10), r), (F(u - 0.12), r * 0.88), (F(u + 0.06), r * 0.82)], f"{p}.dark", (x, 0, Z(z)), 24, caps=False, flow=-1)
    turned(m, [(F(u + 0.05), r * 0.84), (F(u + 0.05), 0)], f"{p}.dark", (x, 0, Z(z)), 24, caps=False, flow=-1)
    for k in range(7):
        b = (k - 3) * r * 0.24
        w = math.sqrt(max(0.01, (r * 0.84) ** 2 - b * b))
        m.box((x - w, -F(u - 0.06), Z(z) + b - 0.035), (x + w, -F(u + 0.08), Z(z) + b + 0.035), f"{p}.grip", 0.01)


def saddle(m, p, x, u0, u1, z, w):
    """Quilted seat that curls up at both ends."""
    rows = []
    for k in range(15):
        t = k / 14
        lift = 0.75 * abs(2 * t - 1) ** 3
        q = 1 + 0.05 * cos(t * 11 * TAU / 2)
        rows.append([(x + a * q, F(lerp(u0, u1, t)), Z(z + lift) + b * q) for a, b in ring(w, 0.24, 2.6, 18)])
    loft(m, rows, f"{p}.grip")


def bars(m, p, x, u, z):
    for s in (-1, 1):
        m.tube([(x + s * 0.25, -F(u - 0.35), Z(z - 0.15)), (x + s * 0.75, -F(u - 0.1), Z(z + 0.12)), (x + s * 1.15, -F(u + 0.25), Z(z + 0.05))], 0.07, f"{p}.trim", sides=6)
        m.tube([(x + s * 0.98, -F(u + 0.12), Z(z + 0.08)), (x + s * 1.25, -F(u + 0.34), Z(z + 0.02))], 0.12, f"{p}.grip", sides=8)


def coats(p):
    paints(p, seams=None, wear=0.25)
    material(f"{p}.grip", 0x121214, 0.72, 0.0, vary=(0x1F1F22, 3, 0.7), bevel=0.03)
    lacquer(f"{p}.lamp.paint", (0xA00808, 0xFF2418), seams=None, wear=0)


def line(h, pts, out=0.02):
    return [(q[0], -q[1], q[2]) for q in (h.at(F(u), a, out) for u, a in pts)]


def blazer():
    p = "blazer-turbo-bike"
    coats(p)
    RED, CHROME, DARK, VISOR = slots_for(p)
    m = CraftMesh("hull")
    cowl = shell(m, [(0.0, 0.55, 1.55, 2.10), (0.35, 1.12, 1.20, 2.45), (1.0, 1.55, 0.72, 2.75), (2.2, 1.92, 0.22, 3.10), (3.8, 2.06, 0.03, 3.45), (4.7, 1.92, 0.0, 3.35), (5.5, 1.50, 0.0, 2.65), (6.3, 1.16, 0.0, 1.95), (7.6, 1.10, 0.08, 1.75), (8.6, 0.8, 0.3, 1.5)], RED, 34, n=36)
    tail = shell(m, [(7.35, 1.02, 1.0, 3.05), (7.7, 1.22, 0.75, 3.32), (8.6, 1.32, 0.62, 3.28), (9.5, 1.14, 0.78, 2.85), (10.2, 0.80, 1.10, 2.38), (10.6, 0.35, 1.45, 2.0)], RED, 16)
    # Tall smoked screen on a chrome rim.
    screen = shell(m, [(0.42, 0.55, 2.05, 2.52), (1.1, 1.08, 2.2, 3.05), (2.2, 1.38, 2.4, 3.68), (3.3, 1.46, 2.6, 4.08), (4.0, 1.38, 2.8, 4.18), (4.12, 1.2, 3.0, 4.08)], VISOR, 18, n=30, tip=0.25)
    m.tube([(x, -f, z) for x, f, z in [screen.at(F(lerp(4.05, 0.42, k / 12)), 1.62, 0.02) for k in range(13)] + [screen.at(F(lerp(0.42, 4.05, k / 12)), -1.62, 0.02) for k in range(13)]], 0.055, CHROME, sides=6)
    # Lower intake with a chrome lip.
    cowl.pane(m, lambda s, t: (F(lerp(0.42, 1.75, t) + 0.35 * abs(2 * s - 1) ** 2), pi + (2 * s - 1) * (0.62 + 0.45 * sin(pi * t))), DARK, CHROME, 0.075, 14, 8, 0.02)
    for s in (-1, 1):
        # Lamp set into the shoulder, six slanted gills.
        headlamp(m, p, cowl, 0.50, s * 1.12, 0.33, s * 0.55)
        for k in range(6):
            m.tube(line(cowl, [(2.9 + 0.32 * k + 0.45 * j / 4, s * lerp(1.58, 2.02, j / 4)) for j in range(5)], 0.0), 0.055, DARK, sides=6)
        # Slits in the tail and a wrap-round lamp.
        for k in range(4):
            m.tube(line(tail, [(8.3 + 0.36 * k, s * lerp(0.45, 1.05, j / 4)) for j in range(5)], 0.0), 0.055, DARK, sides=6)
        m.tube(line(tail, [(10.05 - 0.35 * (j / 5) ** 2, s * lerp(0.1, 1.5, j / 5)) for j in range(6)], 0.0), 0.10, f"{p}.lamp.paint", sides=8)
        # Foot peg on a strut.
        m.tube([(s * 0.8, -F(7.7), Z(0.75)), (s * 1.5, -F(8.6), Z(0.50)), (s * 2.0, -F(9.2), Z(0.38))], 0.11, CHROME, sides=8)
        m.box((s * 2.0 - 0.16, -F(8.8), Z(0.28)), (s * 2.0 + 0.16, -F(9.75), Z(0.46)), DARK, 0.05)
        # Engine cheek in the open waist.
        m.box((min(s * 0.7, s * 1.22), -F(6.0), Z(0.45)), (max(s * 0.7, s * 1.22), -F(7.4), Z(1.45)), DARK, 0.1)
        for k in range(4):
            m.box((min(s * 1.1, s * 1.30), -F(6.1), Z(0.55 + 0.22 * k)), (max(s * 1.1, s * 1.30), -F(7.3), Z(0.65 + 0.22 * k)), CHROME, 0.03)
    saddle(m, p, 0, 5.0, 7.7, 2.02, 0.82)
    backrest(m, p, 0, 7.35, 2.45, 0.86)
    bars(m, p, 0, 4.6, 3.35)
    done(m, {0: (0, F(6.4), Z(1.0))}, (0, F(10.4), Z(1.2)))


def hover():
    p = "hoverbike"
    coats(p)
    RED, CHROME, DARK, VISOR = slots_for(p)
    m = CraftMesh("hull")
    x = 1.15   # bike to the left, its shorter equipment car to the right
    cowl = shell(m, [(0.0, 0.45, 1.35, 1.95), (0.4, 1.0, 0.95, 2.35), (1.2, 1.42, 0.48, 2.70), (2.5, 1.70, 0.15, 3.05), (3.7, 1.74, 0.03, 3.15), (4.6, 1.52, 0.0, 2.85), (5.4, 1.15, 0.0, 2.15), (6.2, 1.0, 0.0, 1.75), (7.6, 1.05, 0.05, 1.7), (9.0, 0.95, 0.25, 1.5), (9.9, 0.55, 0.7, 1.35)], RED, 34, x, n=32)
    tail = shell(m, [(6.75, 0.95, 0.9, 2.75), (7.1, 1.18, 0.6, 3.02), (8.2, 1.26, 0.5, 2.88), (9.4, 1.02, 0.75, 2.52), (10.2, 0.60, 1.30, 2.26), (10.7, 0.12, 1.98, 2.14)], RED, 16, x)
    screen = shell(m, [(0.25, 0.35, 2.0, 2.35), (0.8, 0.92, 2.1, 3.0), (1.8, 1.24, 2.2, 3.75), (2.8, 1.30, 2.4, 4.22), (3.5, 1.18, 2.6, 4.40), (3.62, 1.0, 2.8, 4.28)], VISOR, 16, x, n=28, tip=0.25)
    m.tube([(a, -f, z) for a, f, z in [screen.at(F(lerp(3.55, 0.25, k / 12)), 1.62, 0.02) for k in range(13)] + [screen.at(F(lerp(0.25, 3.55, k / 12)), -1.62, 0.02) for k in range(13)]], 0.05, RED, sides=6)
    for s in (-1, 1):
        headlamp(m, p, cowl, 0.42, s * 1.25, 0.28, s * 0.5)
    cowl.pane(m, lambda s, t: (F(lerp(0.45, 1.5, t) + 0.3 * abs(2 * s - 1) ** 2), pi + (2 * s - 1) * (0.55 + 0.4 * sin(pi * t))), DARK, None, 0.06, 12, 8, 0.02)
    saddle(m, p, x, 4.6, 7.1, 1.80, 0.74)
    backrest(m, p, x, 6.78, 2.15, 0.80)
    bars(m, p, x, 4.35, 3.0)
    for s in (-1, 1):
        for k in range(3):
            m.tube(line(tail, [(8.0 + 0.4 * k, s * lerp(0.45, 1.0, j / 4)) for j in range(5)], 0.0), 0.05, DARK, sides=6)

    # Side car: an egg with a cut-away top, small screen and its own back rest.
    y = -1.62
    car = shell(m, [(1.35, 0.25, 0.75, 1.15), (1.8, 0.85, 0.42, 1.72), (2.8, 1.20, 0.12, 2.18), (4.0, 1.30, 0.0, 2.25), (5.2, 1.28, 0.0, 1.72), (6.2, 1.24, 0.03, 1.70), (7.4, 1.08, 0.18, 1.8), (8.4, 0.72, 0.5, 1.7), (8.9, 0.22, 0.95, 1.4)], RED, 26, y, n=32)
    shell(m, [(6.15, 0.85, 0.9, 2.45), (6.45, 1.08, 0.7, 2.72), (7.3, 1.08, 0.6, 2.62), (8.3, 0.70, 0.8, 2.05), (8.8, 0.2, 1.2, 1.65)], RED, 12, y)
    shell(m, [(2.45, 0.45, 1.7, 2.12), (3.0, 0.90, 1.7, 2.36), (3.8, 1.08, 1.7, 2.56), (4.4, 1.05, 1.7, 2.58), (4.5, 0.95, 1.75, 2.5)], VISOR, 10, y, n=24, tip=0.2)
    car.pane(m, lambda s, t: (F(lerp(4.35, 6.35, t)), (2 * s - 1) * 1.0), f"{p}.grip", DARK, 0.09, 14, 8, 0.02)
    backrest(m, p, y, 6.18, 1.95, 0.80)
    # Struts between bike and car.
    for u in (3.4, 6.6):
        m.box((y + 0.7, -F(u), Z(0.75)), (x - 0.7, -F(u + 1.0), Z(1.25)), DARK, 0.08)
    done(m, {0: (y, F(3.6), Z(0.05)), 1: (x, F(8.3), Z(1.3))}, (x, F(10.0), Z(1.0)))


def done(m, slots, exhaust):
    ob = m.object()
    bake([ob], 1024, occlusion=2)
    mounts(ob, slots, exhaust)


# The plate and the equipment screen put the side car on the right, the city
# sprites on the left; the slot follows the equipment screen. The sprites also
# carry a rider, which is not part of the hull.
# Hoverbike cells: (9,5) 1x3 is the nose of the side car, (7,8) 2x2 the tail.
# Blazer cells: (7,7) 2x2 lie below the saddle.
MODELS = {
    "hoverbike": (hover, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_HOVERBIKE"],
                          "slots": {"slot_00": "weapon", "slot_01": "engine"}, "hidden": ["slot_01"],
                          "inferred": ["underside", "far side of the bike", "tail end", "weapon mount below the side car"]}),
    "blazer-turbo-bike": (blazer, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_BLAZER_TURBO_BIKE"],
                                   "slots": {"slot_00": "engine"}, "hidden": ["slot_00"],
                                   "inferred": ["underside", "tail end", "engine in the open waist"]}),
}
USES = ["xcom_craft_parts.py", "craft_seams_parts.py"]
