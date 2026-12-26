"""Outer hulls of the UFOs: rounded scales that fill a tile and lie in ten heights.

Sprites F1 to F14 of tilesets 51 to 56 and 58, and second hides of 52, 55, 56 and 58. Each
height is two steps lower than the one before, and the maps build a whole saucer from
them, up to 8,700 on one map. So a scale has few faces, and all scales of one craft share
a file and its picture. The viewer cuts out the one it needs, see group-ufo-hulls.js.

A run closes because of four rules. The sides stand on the edge of the tile, down to the
storey's foot. The rim is the same on all four sides, so scales of one height meet along
all of it, and beside a lower one the bare side shows. No scale leaves its tile open to what
lies there: a full one is level and just covers the top of a wall and the foot of the next
storey, and the lowest one clears the floor's slab. And the hide is a solid pattern that
repeats after one tile and one storey, so it goes on over every joint, from any side."""

from tabletop_parts import *
from statistics import NormalDist

USES = ["tabletop_parts.py"]

HALF = 12
# How far the rim lies below the crown: at a corner, NEAR units along from it, and between.
PIT, RIM, NEAR = 2.2, 0.6, 4.5
# The tops of a full scale and of the slab under all scales.
FULL, SLAB = 20.02, 2
# Scales stand on every second tile of the file, so that the cut leaves no side of the next.
ACROSS = 5


def scale(k, spot, height, hide):
    """One scale. The rim dips at the corners, where four scales leave a pit."""
    if height == 20:
        k.block((spot[0] - HALF, spot[1] - HALF, 0), (spot[0] + HALF, spot[1] + HALF, FULL), hide)
        return
    drop = min(1, height / 5)
    top, low, rim = max(height, SLAB + 0.5), max(height - PIT * drop, SLAB + 0.04), max(height - RIM * drop, SLAB + 0.1)
    a, b = HALF, HALF - NEAR
    with k.at(spot), k.part():
        middle = (0, 0, height / 2)
        outer, inner = [], []
        for turn in range(4):
            co, si = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
            at = lambda x, y, z: (x * co - y * si, x * si + y * co, z)
            outer += [at(a, -a, low), at(a, -b, rim), at(a, b, rim)]
            inner += [at(7.5, -4, top), at(7.5, 4, top)]
            k.face([at(a, -a, 0), at(a, a, 0), at(a, a, low), at(a, b, rim), at(a, -b, rim), at(a, -a, low)], middle, hide)
        for i in range(4):
            c, p, q = outer[3 * i:3 * i + 3]
            before, u, v = outer[3 * i - 1], inner[2 * i], inner[2 * i + 1]
            last = inner[2 * i - 1]
            k.face([p, q, v, u], middle, hide)
            for points in ((before, c, last), (c, p, u), (c, u, last)):
                k.face(points, middle, hide)
        k.face(inner, middle, hide)
        k.face([(x, y, 0) for x, y in corners(HALF, HALF)], middle, hide)


def round_off(ob):
    """The faces are few, so the normals make the scales round. They lean the same way on
    both sides of every joint: straight up in a pit, a little outward along the rim and
    beside the upright edges."""
    normals = []
    for face in ob.data.polygons:
        flat, middle = face.normal, [48 * round(v / 48) for v in face.center[:2]]
        for i in face.vertices:
            x, y, z = ob.data.vertices[i].co
            # -1 or 1 on an edge of the tile, else 0.
            side = Vector([int((v - m) / (HALF - 0.01)) for v, m in zip((x, y), middle)] + [0])
            if flat.z > 0.5:
                lean = side * 0.2 if side.length == 1 else Vector()
                normals.append((Vector((0, 0, 1)) + lean).normalized())
            elif flat.z < -0.5:
                normals.append(flat)
            else:
                along = side - flat * side.dot(flat)
                normals.append((flat + along * 0.3 + Vector((0, 0, 0.35 if z > 0.01 else 0))).normalized())
    ob.data.normals_split_custom_set(normals)


def mottle(n, longest, shortest, count, seed):
    """Noise that repeats after a tile and a storey: a sum of waves that fit into both.
    Its spread is 1."""
    pick, box, waves = random.Random(seed), (24, 24, 20 * TALL), []
    while len(waves) < count:
        turns = [pick.randint(-9, 9) for _ in range(3)]
        pace = math.hypot(*(t / side for t, side in zip(turns, box)))
        if 1 / longest <= pace <= 1 / shortest and turns not in waves:
            waves.append(turns)
    total = 0.0
    for turns in waves:
        way = n.new("VectorMath", {0: n.pos, 1: [TAU * t / side for t, side in zip(turns, box)]}, operation="DOT_PRODUCT").outputs["Value"]
        total = n.math("ADD", total, n.math("SINE", n.math("ADD", way, pick.uniform(0, TAU))))
    return n.math("MULTIPLY", total, math.sqrt(2 / count))


# How much of a hide is darker than the middle of each of its five colors.
SHARES = (0.07, 0.27, 0.62, 0.90, 0.985)


def hide(tones):
    """Blotches from dark to light, a shadow where the corners of four scales meet, and a
    groove with a worn lip along every joint. The groove is only paint and relief, so the
    skin stays closed."""
    def make(n, c, r):
        v = n.math("ADD", n.math("MULTIPLY", mottle(n, 9, 5, 20, 5), 0.8), n.math("MULTIPLY", mottle(n, 4.8, 3, 20, 9), 0.6))
        ramp = n.new("ValToRGB", {"Fac": n.math("ADD", n.math("MULTIPLY", v, 1 / 6), 0.5)})
        stops = ramp.color_ramp.elements
        while len(stops) < len(tones):
            stops.new(0.5)
        for stop, share, tone in zip(stops, SHARES, tones):
            stop.position, stop.color = 0.5 + NormalDist().inv_cdf(share) / 6, (*rgb(tone), 1)
        split = n.new("SeparateXYZ", {0: n.pos})
        # The distance from the middle of the tile, for a file with many of them.
        off = [n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", split.outputs[i], 24.0), 12.0)) for i in (0, 1)]
        pit = n.math("MULTIPLY", n.ramp(n.math("MINIMUM", *off), 8.5, 12.2), 0.55)
        # On top the joints run along the tile's four edges, on a side only up its two.
        level = n.math("GREATER_THAN", n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["True Normal"]}).outputs[2], 0.5)
        edge = n.math("ADD", n.math("MULTIPLY", level, n.math("MAXIMUM", *off)),
                      n.math("MULTIPLY", n.math("SUBTRACT", 1, level), n.math("MINIMUM", *off)))
        groove, lip = n.ramp(edge, 10.2, 11.3), n.ramp(edge, 7.6, 9.6)
        # The tops are calmer than the sides, or their blotches would hide the joints.
        c = n.mix(n.math("MULTIPLY", level, 0.55), ramp.outputs[0], rgb(tones[3]))
        c = n.mix(n.math("MULTIPLY", lip, 0.5), c, rgb(tones[4]))
        c = n.mix(n.math("MULTIPLY", groove, 0.95), c, rgb(tones[0]))
        c = n.mix(pit, c, rgb(tones[0]))
        r = n.math("SUBTRACT", r, n.math("MULTIPLY", v, 0.05))
        return c, r, (n.math("SUBTRACT", v, n.math("MULTIPLY", n.ramp(edge, 9.4, 12), 10)), 0.07)
    return make


def craft(name, hides):
    """hides: (name, five colors, heights in steps)."""
    def build():
        k, f = Plan("hull"), Finish(name, bevel=0)
        n = 0
        for part, tones, heights in hides:
            paint = f.new(f"{part}.hide", tones[2], 0.85, custom=hide(tones))
            for height in heights:
                scale(k, place_of(n), height, paint)
                n += 1
        ob = k.mesh.object()
        round_off(ob)
        bake([ob], 1024, occlusion=2.0, margin=4)
    return build


def place_of(n):
    """The middle of the nth scale's tile, seen from the middle of the file."""
    return (48 * (n % ACROSS) - 24 * (ACROSS - 1), 48 * (n // ACROSS) - 24 * (ACROSS - 1))


def steps(*numbers):
    """The heights of sprites, by their place in a set of ten."""
    return [20 - 2 * ((n - 1) % 10) for n in numbers]


MAIN, BRIGHT = range(1, 11), range(1, 5)
CRAFT = {
    "ufo-hull-transporter": ("51F1-14", [
        ("hide", (0x100619, 0x41252F, 0x5D2A3A, 0x6C3255, 0x874659), steps(*MAIN)),
        ("bright", (0x0E0412, 0x49202B, 0x6B2549, 0x7D3760, 0xA06759), steps(*BRIGHT))]),
    "ufo-hull-attack-ship": ("52F1-5 52F7 52F8 52F10 52F43", [
        ("hide", (0x2E3616, 0x573416, 0x654925, 0x714928, 0x7C592B), steps(1, 2, 3, 4, 5, 7, 8, 10)),
        ("violet", (0x453E49, 0x693459, 0x713165, 0x795070, 0x9B6269), steps(1))]),
    "ufo-hull-destroyer": ("53F1-14", [
        ("hide", (0x411E2E, 0x623722, 0x714928, 0x76502B, 0x7E5930), steps(*MAIN)),
        ("bright", (0x421F2E, 0x6A4122, 0x754E2A, 0x835B35, 0x8D6B42), steps(*BRIGHT))]),
    "ufo-hull-assault-ship": ("54F1 54F2 54F4-12 54F14", [
        ("hide", (0x45191F, 0x4B2C1C, 0x623120, 0x7E402A, 0x754C2A), steps(1, 2, 4, 5, 6, 7, 8, 9, 10)),
        ("bright", (0x471D24, 0x532E17, 0x843736, 0x7D432B, 0x9C5E4C), steps(1, 2, 4))]),
    "ufo-hull-bomber": ("55F1-10 55F12-14 55F43 55F44 55F46 55F48", [
        ("hide", (0x047C2E, 0x048434, 0x049630, 0x19972A, 0x59A32D), steps(*MAIN)),
        ("bright", (0x047B2F, 0x048C35, 0x0E9D1C, 0x5DA236, 0xA0A356), steps(2, 3, 4)),
        ("teal", (0x282820, 0x223A39, 0x104949, 0x105B46, 0x047945), steps(1, 2, 4, 6))]),
    "ufo-hull-escort": ("56F1 56F4-11 56F13 56F14", [
        ("hide", (0x301B27, 0x532638, 0x572C46, 0x693459, 0x6D345D), steps(1, 4, 5, 6, 7, 8, 9, 10)),
        ("bright", (0x341C29, 0x54263A, 0x673457, 0x6E3260, 0x884666), steps(1, 3, 4))]),
    "ufo-hull-mothership": ("58F1-14", [
        ("hide", (0x282810, 0x462026, 0x4C222E, 0x44363A, 0x4C4444), steps(*MAIN)),
        ("bright", (0x2A2711, 0x492028, 0x4A323D, 0x4D4848, 0x575353), steps(*BRIGHT))]),
    # The red scales inside two of the craft.
    "ufo-hull-red": ("56F45-48 56F50-54 58F49 58F55 58F56", [
        ("hide", (0x480F08, 0x6B1411, 0x612C14, 0x7C3624, 0x893A2D), steps(*MAIN)),
        ("bright", (0x4B110A, 0x6E1B13, 0x7B3624, 0x8D4032, 0x9E5D4D), steps(1, 2))]),
}
MODELS = {name: entry(craft(name, hides), tags, "far sides", "foot") for name, (tags, hides) in CRAFT.items()}
