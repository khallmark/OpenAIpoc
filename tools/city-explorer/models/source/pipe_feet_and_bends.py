"""Feet, risers and bends of the big pipes in the factories, the Water Purifier and
the slums. Steel ones share the finish of steel-stack-pipe, which is their riser.

Every pipe is 7 units thick to its middle with a wall of 1. An upright end is at
the middle of the tile and a level one at the middle of its side, 11 steps up, so
any two pieces meet at the tile's edge."""

from steel_pipe import brushed
from vat_parts import *

USES = ["steel_pipe.py", "vat_parts.py"]
R, WALL, SIDES = 7, 1, 24
LEVEL, TOP = 11, 19.995  # height of a level pipe's middle, and just under the next floor
BEND = 12  # radius of a bend, so that it reaches the tile's side


# ---------------------------------------------------------------- finishes


def around(n, *spots):
    """1 near any of the spots on an upright pipe, with a ragged edge. A spot is
    (degrees from the map's +y towards +x, lowest step, highest step, half width)."""
    x, y, h = axes(n)[:3]
    ragged = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.28, 4), 0.5), 1.5)
    out = 0.0
    for turn, low, top, wide in spots:
        a = math.radians(turn)
        size = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))
        # Blender's y runs against the map's.
        toward = n.math("DIVIDE", n.math("ADD", n.math("MULTIPLY", x, sin(a)), n.math("MULTIPLY", y, -cos(a))), size)
        across = n.math("DIVIDE", n.math("ARCCOSINE", toward), math.radians(wide))
        middle, half = (high(low) + high(top)) / 2, (top - low) / 2 * TALL
        along = n.math("DIVIDE", n.math("SUBTRACT", h, middle), half)
        far = n.math("ADD", n.math("MULTIPLY", across, across), n.math("MULTIPLY", along, along))
        out = n.math("MAXIMUM", out, n.math("SUBTRACT", 1.0, n.ramp(n.math("ADD", far, ragged), 0.8, 1.15)))
    return out


def scorched(patches, brown):
    """Dark burnt steel: brown scale, places worn pale with blue paint left at the
    bottom, and bright chips where the pipes are joined."""
    def pattern(n, c, r):
        h = axes(n)[2]
        c = n.mix(n.ramp(n.noise(0.3, 4), 0.42, 0.6), c, rgb(0x3A3634))
        c = n.mix(around(n, *brown), c, rgb(0x6E5C58))
        worn = around(n, *patches)
        blue = n.math("SUBTRACT", 1.0, n.ramp(n.math("ADD", h, n.math("MULTIPLY", n.noise(0.4), 5.0)), high(5), high(8)))
        c = n.mix(worn, c, n.mix(blue, rgb(0xA6ACA4), rgb(0x5C8AAA)))
        joint = n.ramp(h, high(17.2), high(18.2))
        c = n.mix(n.math("MULTIPLY", joint, 0.6), c, rgb(0x262423))
        chips = n.math("MULTIPLY", joint, n.ramp(n.noise(0.75, 2), 0.60, 0.66))
        c = n.mix(chips, c, rgb(0xCFCBB8))
        return c, n.math("ADD", r, n.math("MULTIPLY", worn, 0.12)), (n.noise(0.9, 3), 0.06)
    return pattern


def speckled(n, c, r):
    """Teal paint with paler flecks."""
    return n.mix(n.math("MULTIPLY", n.ramp(n.noise(2.2, 2), 0.52, 0.62), 0.55), c, rgb(0x6CCBB2)), r, None


def rusted(n, c, r):
    """Olive brown primer with rust that has crept up from the floor."""
    h = axes(n)[2]
    creep = n.math("ADD", n.math("MULTIPLY", n.noise(0.24, 4), 17.0), n.math("MULTIPLY", h, -0.55))
    rust = n.math("MAXIMUM", n.ramp(creep, 8.0, 9.6), around(n, (25, -4, 9, 13), (150, -4, 7, 11), (268, -4, 8, 15)))
    c = n.mix(n.ramp(n.noise(1.4, 3), 0.4, 0.62), c, rgb(0x3E3F22))
    return n.mix(rust, c, rgb(0x94651F)), n.math("ADD", r, n.math("MULTIPLY", rust, 0.15)), (n.noise(1.6, 3), 0.05)


def finish(p, look, patches=((-15, 0, 11, 38), (170, 2, 13, 32)), brown=((25, 10, 19, 75), (215, 6, 18, 70))):
    """The materials of one model: pipe, cut end, inside, foot and its collar."""
    skin = {"steel": (0xBAC2C2, 0.3, 0.55, brushed), "teal": (0x38AA9A, 0.42, 0.05, speckled),
            "scorched": (0x2A2725, 0.5, 0.12, scorched(patches, brown))}[look]
    made = lambda name, color, rough, metal, pattern=None: coat(f"{p}.{name}", color, rough, metal, bevel=0, pattern=pattern)
    mats = {"pipe": made("pipe.paint" if look == "teal" else "pipe.plate", *skin), "inside": made("inside.dark", *((0x4C5254, 0.5, 0.6) if look == "steel" else (0x2C2A2A, 0.6, 0.3)))}
    # A bend is a fitting of its own, in duller steel.
    mats["bend"] = made("bend.plate", 0x8E9698, 0.55, 0.3) if look == "steel" else mats["pipe"]
    mats["rim"] = mats["pipe"] if look == "steel" else made("rim.trim", 0x6C6C6A, 0.5, 0.3)
    return mats, made


# ------------------------------------------------------------------ shapes


def circle(at, side, up, r):
    """A ring of points round `at`; side and up are true directions across the pipe."""
    out = []
    for i in range(SIDES):
        a = i * TAU / SIDES
        c, s = r * cos(a), r * sin(a)
        out.append((at[0] + c * side[0] + s * up[0], at[1] + c * side[1] + s * up[1], at[2] + (c * side[2] + s * up[2]) / TALL))
    return out


def tube(m, path, mats):
    """An open pipe along [(middle, side, up), ...], with a cut face at both ends."""
    outer, inner = ([circle(*step, r) for step in path] for r in (R, R - WALL))
    m.sheet(outer, path[0][0], lambda k: mats["bend" if k and len(path) > 2 else "pipe"], wrap=True)
    # A point far outside, on the side of the first quad.
    (x, y, z), (a, b, c), _ = path[0]
    m.sheet(inner, (x + 40 * a, y + 40 * b, z + 40 * c), mats["inside"], wrap=True)
    for i, j in ((0, 1), (-1, -2)):
        m.sheet([outer[i], inner[i]], path[j][0], mats["rim"], wrap=True, smooth=False)


UPRIGHT = ((1, 0, 0), (0, 1, 0))


def riser(p, look):
    m = Plan("pipe", (1, 1))
    mats, _ = finish(p, look)
    tube(m, [((12, 12, z), *UPRIGHT) for z in (0, TOP)], mats)
    return m


def bend(p, look, end, way, **more):
    """From the upright end at step `end` to the level end on the map's +y side, or
    on the -y side when way is -1."""
    m = Plan("bend", (1, 1))
    mats, _ = finish(p, look, **more)
    rise = 1 if end == 0 else -1
    stub = abs(LEVEL - end) * TALL - BEND
    path = [((12, 12, end), *UPRIGHT)]
    steps = 9
    for i in range(steps + 1):
        a = pi / 2 * i / steps
        out, up = BEND * (1 - cos(a)), stub + BEND * sin(a)
        path.append(((12, 12 + way * out, end + rise * up / TALL), (1, 0, 0), (0, cos(a), -way * rise * sin(a))))
    tube(m, path, mats)
    # The bead of weld where the straight end meets the bend.
    x, y, z = path[1][0]
    bead = [circle((x, y, z + d / TALL), *UPRIGHT, R + h) for d, h in ((-0.35, -0.05), (-0.18, 0.16), (0.18, 0.16), (0.35, -0.05))]
    m.sheet(bead, (12, 12, z), mats["pipe"], wrap=True)
    return m


def foot(p, look):
    """The pipe stands in a flared cup. Eight wedges hold it, with slots between."""
    m = Plan("foot", (1, 1))
    mats, made = finish(p, look, patches=((-8, 0, 10, 38), (62, 0, 6, 9), (190, 1, 9, 32)), brown=((15, 12, 18, 70), (215, 11, 18, 70)))
    if look == "steel":
        mats["cup"] = made("cup.paint", 0x4C3A20, 0.72, 0.1, rusted)
        mats["wedge"] = made("wedge.trim", 0xA2A8A6, 0.42, 0.45)
    else:
        mats["cup"] = mats["wedge"] = mats["pipe"]
    ring = lambda r, z: circle((12, 12, z), *UPRIGHT, r)
    # The pipe goes on through the floor to the top of a pipe below.
    tube(m, [((12, 12, z), *UPRIGHT) for z in (0, TOP)], mats)
    m.sheet([ring(11.98, 1.3), ring(11.98, 2.8), ring(11.3, 4.6), ring(10.85, 6.6), ring(10.6, 10.8), ring(10.45, 11)], (12, 12, 5), mats["cup"], wrap=True)
    m.sheet([ring(10.45, 11), ring(9.8, 11)], (12, 12, 5), mats["cup"], wrap=True, smooth=False)
    m.sheet([ring(9.8, 11), ring(9.8, 8.6)], (60, 12, 9.8), mats["inside"], wrap=True)
    m.sheet([ring(9.8, 8.6), ring(R - 0.1, 8.6)], (12, 12, 0), mats["inside"], wrap=True, smooth=False)
    for i in range(8):
        # The slots lie where the sprites show them.
        middle = math.radians(i * 45 + 37.5)
        at = lambda r, z, s: (12 + r * cos(middle + math.radians(17.5) * s), 12 + r * sin(middle + math.radians(17.5) * s), z)
        section = ((R - 0.15, 8.6), (9.85, 8.6), (9.85, 10.7), (9.5, 11.1), (R - 0.15, 14.6))
        hub = at(8, 10, 0)
        for (r, z), (q, h) in zip(section[1:], section[2:]):
            for s in (-1, 0):
                m.face([at(r, z, s), at(r, z, s + 1), at(q, h, s + 1), at(q, h, s)], hub, mats["wedge"])
        for s in (-1, 1):
            m.face([at(r, z, s) for r, z in section], hub, mats["wedge"])
    return m


def model(shape, covers, *inferred, size=512):
    def build():
        bake([shape().object()], size, occlusion=4, margin=8)
    return build, prop(covers.split(), *inferred)


BACK = "the sides away from the camera"
MODELS = {
    "pipe-foot-steel": model(lambda: foot("pipe-foot-steel", "steel"), "21F143", BACK),
    "pipe-foot-teal": model(lambda: foot("pipe-foot-teal", "teal"), "20F87", BACK),
    "pipe-foot-scorched": model(lambda: foot("pipe-foot-scorched", "scorched"), "28F87", BACK),
    "pipe-riser-teal": model(lambda: riser("pipe-riser-teal", "teal"), "20F86", BACK),
    "pipe-riser-scorched": model(lambda: riser("pipe-riser-scorched", "scorched"), "28F86", BACK),
    # From the floor below to a side, and from a side to the floor above.
    "pipe-bend-steel-rising": model(lambda: bend("pipe-bend-steel-rising", "steel", 0, 1), "22F52 27F124 27F125", BACK),
    "pipe-bend-steel-hanging": model(lambda: bend("pipe-bend-steel-hanging", "steel", 20, -1), "22F54", BACK),
    "pipe-bend-scorched-hanging": model(lambda: bend("pipe-bend-scorched-hanging", "scorched", 20, 1, patches=((200, 9, 14, 26),), brown=((-20, 8, 17, 80), (200, 6, 13, 60))), "28F82", BACK),
}
