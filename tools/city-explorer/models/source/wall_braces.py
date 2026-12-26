"""Steel bracing of factory walls: tubes on the panels, and open braced frames.

Every tube runs from corner to corner of its tile and is cut flush there, so the
panels beside, above and below carry it on without a gap. Shapes are drawn for a
left wall: the wall's outer side is at x = -12, its face 3 further in, y runs along
it and z = 0 is the bottom of the storey. A right wall mirrors them.

The original paints the light on. Its tubes are white where they face the lamp and
gray where they do not, on left and right walls in turn, so those are four files.
"""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

FACE = -9.0  # the wall's face
TOP = 19.995  # a hair below the next storey
SIDES = 12


def coat(chips, amount):
    """Old paint: soft blotches, and small chips down to the metal."""
    def make(n, c, r):
        soft = n.ramp(n.noise(0.35, 3), 0.35, 0.7)
        c = n.mix(n.math("MULTIPLY", soft, 0.16), c, n.mix(1.0, c, (0.62, 0.62, 0.58), "MULTIPLY"))
        chip = n.ramp(n.noise(1.5, 4), 0.63, 0.68)
        c = n.mix(n.math("MULTIPLY", chip, amount), c, rgb(chips))
        return c, n.math("ADD", r, n.math("MULTIPLY", soft, 0.12)), (chip, -0.03)
    return make


def diagonal(k, ink, cut, rising, x, r):
    """A round tube between opposite corners. Both its sides are cut where they
    reach the edge of the tile, one by the end and one by the top or the floor."""
    high = 20 * TALL
    size = math.hypot(24, high)
    # Along the tube, and across it in the plane of the wall, for a rising one.
    way, up = (24 / size, high / size), (-high / size, 24 / size)
    ends = [[], []]
    for i in range(SIDES):
        a = i * TAU / SIDES
        across, out = r * sin(a), r * cos(a)
        y, h = across * up[0], across * up[1]
        # Above the axis the tube meets the end of the tile first, then its top.
        spans = [((-E - y) / way[0], (0.005 - high / 2 - h) / way[1]), ((E - y) / way[0], (TOP * TALL - high / 2 - h) / way[1])]
        for end, t in zip(ends, (max(spans[0]), min(spans[1]))):
            q = y + t * way[0]
            end.append((x + out, q if rising else -q, (high / 2 + h + t * way[1]) / TALL))
    middle = (x, 0, 10)
    k.loft(ends, ink, caps=False)
    half = SIDES // 2
    for end in ends:
        # The axis meets the corner itself, so each half of a cut is flat. It has a dull
        # color, or a white tube would leave bright specks along the top of a wall.
        k.face(end[:half + 1], middle, cut)
        k.face(end[half:] + end[:1], middle, cut)


def panel(name, rising, slope, foot, chips):
    def build():
        k, f = Plan("brace"), Finish(name, bevel=0)
        tube = f.new("tube.paint", slope, 0.42, 0.15, custom=coat(chips, 0.7))
        rail = f.new("rail.paint", foot, 0.42, 0.15, custom=coat(chips, 0.7))
        # Sunk halfway to the wall, so it hides the tube painted there from every side.
        diagonal(k, tube, f.dark("cut", 0x55585A), rising, FACE + 0.5, 1.05)
        # The foot stands clear of a floor, which is 2 steps thick.
        k.tube([(FACE + 1.4, -E, 1.9), (FACE + 1.4, E, 1.9)], 1.35, rail, SIDES)
        k.done(256, occlusion=2.0, sharp=50, margin=4)
    return build


def frame(name):
    """Two posts of a skeleton wall with crossed rods between them."""
    def build():
        k, f = Plan("frame"), Finish(name, bevel=0)
        post = f.new("post.plate", 0xC6CDCD, 0.45, 0.1, custom=coat(0x7E8886, 0.45))
        web = f.new("web.plate", 0x6E7878, 0.55, 0.1)
        band = f.new("band.trim", 0xD9DEDC, 0.4, 0.1)
        cap = f.dark("cap", 0x2D3434)
        rod = f.new("rod.trim", 0xB4BBB9, 0.42, 0.1)
        # A left and a right frame share a corner post. This keeps their sides apart.
        outer, inner = -E + 0.05, FACE
        for y in (-E, 10.0):
            Y = y + 1.999
            # The low edge of each side is a dark groove between the flanges.
            outline = [(outer, y), (inner, y), (inner, y + 0.3), (inner - 0.35, y + 0.3), (inner - 0.35, y + 0.95), (inner, y + 0.95),
                       (inner, Y), (outer, Y), (outer, y + 0.95), (outer + 0.35, y + 0.95), (outer + 0.35, y + 0.3), (outer, y + 0.3)]
            for i, (a, b) in enumerate(zip(outline, outline[1:] + outline[:1])):
                inside = ((a[0] + b[0] + a[1] - b[1]) / 2, (a[1] + b[1] + b[0] - a[0]) / 2, 10)
                k.face([(*a, 0.005), (*b, 0.005), (*b, TOP), (*a, TOP)], inside, web if i in (2, 3, 4, 8, 9, 10) else post)
            for h, way in ((0.005, 1), (TOP, -1)):
                k.face([(*p, h) for p in outline], (outer, y, h + way), cap)
            # The splice halfway up.
            k.block((outer - 0.03, max(-E, y - 0.08), 9.7), (inner + 0.12, min(E, Y + 0.08), 10.5), band)
        for s in (-1, 1):
            # One rod passes in front of the other.
            x = (outer + inner) / 2 - s * 0.48
            k.tube([(x, -10.1, 10 - s * 7.7), (x, 10.1, 10 + s * 7.7)], 0.48, rod, 8)
            for e in (-1, 1):
                k.block((x - 0.25, min(e * 10.05, e * 8.6), 10 + s * e * 7.1 - 0.75), (x + 0.25, max(e * 10.05, e * 8.6), 10 + s * e * 7.1 + 0.75), band)
        k.done(256, occlusion=2.0, sharp=50, margin=3)
    return build


# rising, the slope's color, the foot's color, the metal under the paint
WARM, COOL = 0x6C6A60, 0x686A74
PANELS = {
    "wall-brace-left-rising": (True, 0x77776B, 0x86867D, WARM, "02L41 02L43 22L27 26L25 26L27 27L26 27L28"),
    "wall-brace-left-falling": (False, 0xF6F6F4, 0x86867D, WARM, "02L42 22L28 26L26 27L27"),
    "wall-brace-right-rising": (True, 0x8E9890, 0xF6F6F4, WARM, "02R42 05R30 26R27 27R28 30R42 30R44"),
    "wall-brace-right-falling": (False, 0xF6F6F4, 0xF6F6F4, WARM, "02R41 02R43 05R29 26R28 26R29 27R27 27R29 30R48"),
    "wall-brace-left-rising-cool": (True, 0x717177, 0x82828E, COOL, "05L25 05L27 21L25 21L27 23L25 23L27"),
    "wall-brace-left-falling-cool": (False, 0xE7EFF7, 0x82828E, COOL, "05L26 21L26 23L26"),
    "wall-brace-right-rising-cool": (True, 0x8A9294, 0xE7EFF7, COOL, "21R26 23R26"),
    "wall-brace-right-falling-cool": (False, 0xE7EFF7, 0xE7EFF7, COOL, "21R25 21R27 23R25"),
}
MODELS = {name: entry(panel(name, *look), tags, "side at the wall", "underside") for name, (*look, tags) in PANELS.items()}
MODELS["braced-wall-frame"] = entry(frame("braced-wall-frame"), "18L17 18R17 18R18 19L50 19L51 19R37", "side away from the camera")
