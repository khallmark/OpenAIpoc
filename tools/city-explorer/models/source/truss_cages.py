"""The steel under and inside the buildings: a lattice of pipes, a tower of flat girders
and a braced frame on four posts.

Sprites 02F221 to 02F223, 05F54, 10F2, 25F5 and 32F227. Each fills one tile and one
floor, and the maps lay them side by side and on top of each other by the thousand.
So nothing here has a cap where a neighbour or the floor hides it."""

from tabletop_parts import *
from tabletop_parts import _mean

USES = ["tabletop_parts.py"]
TOP = 19.997  # the next storey starts at 20


def worn(patch, amount=0.5):
    """Broad soft patches and a fine tooth. They fade out where the next tile begins."""
    def make(n, c, r):
        x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
        edge = n.math("MAXIMUM", n.math("ABSOLUTE", x), n.math("ABSOLUTE", y))
        inside = n.math("SUBTRACT", 1.0, n.ramp(edge, 9.5, 11.9))
        k = n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(n.noise(0.3, 3), 0.35, 0.7), inside), amount)
        return n.mix(k, c, rgb(patch)), n.math("ADD", r, n.math("MULTIPLY", k, 0.2)), None
    return make


# ------------------------------------------------------- the lattice of pipes
# The sprites hold a pipe every 6 units from one edge of the tile to the other, so two
# tiles share the pipes on their border and each draws half. The cut side is flat. Its
# bumps make it look round where a building ends and nothing covers it.

POST, RAIL = 1.45, 1.55  # true radii
STEP, LEVELS = 6, (1, 6, 11, 16)
LATTICE = {
    #        pipe, worn patches
    "pale": (0xB4B7B2, 0x9AA09B),
    "gray": (0x484B49, 0x3B3F3D),
    "black": (0x1F2627, 0x182021),
}


def rounded(axis, radius, step=0, middle=0.0):
    """Bumps of a pipe on a flat strip. The pipes stand at every `step` along the axis,
    or `middle` from the edge of the tile at a corner."""
    def make(n, c, r):
        at = n.new("SeparateXYZ", {0: n.pos}).outputs["xyz".index(axis)]
        if step:
            far = n.math("PINGPONG", n.math("SUBTRACT", at, LEVELS[0] * TALL if axis == "z" else 0.0), step / 2)
        else:
            far = n.math("SUBTRACT", n.math("SUBTRACT", 12.0, n.math("ABSOLUTE", at)), middle)
        high = n.math("SQRT", n.math("MAXIMUM", n.math("SUBTRACT", radius * radius, n.math("MULTIPLY", far, far)), 0.01))
        return c, r, (high, 1.0)
    return make


def lattice(look):
    color, patch = LATTICE[look]
    name = f"pipe-lattice-{look}"

    def build():
        k, f = Plan("lattice"), Finish(name, bevel=0)
        pipe = f.steel("pipe", color, 0.45, 0.35, custom=worn(patch))
        end = f.steel("end", color, 0.4, 0.35)
        face = lambda tag, *shape: f.steel(tag, color, 0.45, 0.35, custom=rounded(*shape))
        lines = range(-12, 13, STEP)

        def ring(x, y, radius):
            """The part of a hexagon round x, y that lies in the tile, and its center if cut."""
            turn = lambda a: (cos(math.radians(a)) * radius, sin(math.radians(a)) * radius)
            edges = [abs(x) == 12, abs(y) == 12]
            if not any(edges):
                return [(x + a, y + b) for a, b in map(turn, range(0, 360, 60))]
            if all(edges):
                arc = [turn(a) for a in (0, 45, 90)]
                return [(x - math.copysign(a, x), y - math.copysign(b, y)) for a, b in arc]
            arc = [turn(a) for a in (0, 60, 120, 180)]
            return [(x + a, y - math.copysign(b, y)) if edges[1] else (x - math.copysign(b, x), y + a) for a, b in arc]

        def hold(p):
            """Posts between the corners stop behind the strips that close the sides."""
            most = E if abs(p[0]) > 9 and abs(p[1]) > 9 else E - .06
            return tuple(max(-most, min(most, v)) for v in p)

        for x in lines:
            for y in lines:
                arc = ring(x, y, POST)
                cut = len(arc) < 6
                with k.part():
                    for a, b in zip(arc, arc[1:] + ([] if cut else arc[:1])):
                        k.face([(*hold(a), 0), (*hold(b), 0), (*hold(b), TOP), (*hold(a), TOP)], (x, y, 10), pipe)
                lid = [hold(p) for p in (arc + [(x, y)] if len(arc) == 3 else arc)]
                k.face([(*p, TOP) for p in lid], (x, y, 10), end)

        for z in LEVELS:
            for side in (-12, 0, 12):
                arc = [(cos(math.radians(a)) * RAIL, sin(math.radians(a)) * RAIL / TALL) for a in (range(-90, 270, 60) if side == 0 else range(-90, 91, 60))]
                most, end_at = E - .03, E - .06 if side == 0 else E
                points = [(max(-most, min(most, side + (a if side <= 0 else -a))), z + b) for a, b in arc]
                for along in (False, True):
                    put = (lambda t, s, h: (s, t, h)) if along else (lambda t, s, h: (t, s, h))
                    with k.part():
                        for (a, h), (b, H) in zip(points, points[1:] + (points[:1] if side == 0 else [])):
                            k.face([put(-end_at, a, h), put(end_at, a, h), put(end_at, b, H), put(-end_at, b, H)], put(0, side, z), pipe)

        # The flat outer sides: corner posts in front, then the rails, then the other posts.
        rail = face("rail-side", "z", RAIL * 1.06, 5 * TALL)
        wide = POST * 1.25
        for s in (-1, 1):
            for along in (False, True):
                axis = "y" if along else "x"
                put = (lambda t, h, d: (s * (E - d), t, h)) if along else (lambda t, h, d: (t, s * (E - d), h))
                quad = lambda a, b, z, Z, d, ink: k.face([put(a, z, d), put(b, z, d), put(b, Z, d), put(a, Z, d)], (0, 0, 10), ink)
                post, corner = face(f"post-side-{axis}", axis, POST * 1.06, STEP), face(f"corner-side-{axis}", axis, wide * .72, 0, wide / 2)
                for x in lines[1:-1]:
                    quad(x - POST, x + POST, 0, TOP, .06, post)
                for x in (-1, 1):
                    quad(x * E, x * (E - wide), 0, TOP, 0, corner)
                for z in LEVELS:
                    quad(-E, E, z - RAIL / TALL, z + RAIL / TALL, .03, rail)
        k.done(512, occlusion=4.0, sharp=70, margin=3)
    return build



# ---------------------------------------------------------- the tower of flat girders


def tower():
    """Four square rings a floor on thin corner posts. Every ring holds a flat cross, and
    every panel between two rings one brace. Opposite panels lean the same way."""
    k, f = Plan("tower"), Finish("girder-tower", bevel=0.15)
    look = lambda tag, color, **more: f.steel(tag, color, 0.5, 0.35, custom=worn(0x7F8380), **more)
    beam, brace, cross = look("beam", 0xA9ACAA), look("brace", 0x9FA3A1), look("cross", 0x868D8B)

    def bar(p, q, side, low, high):
        """A flat bar with open ends. `side` is half its width across, in the plan."""
        ring = lambda e: [(e[0] - side[0], e[1] - side[1], e[2] + low), (e[0] + side[0], e[1] + side[1], e[2] + low),
                          (e[0] + side[0], e[1] + side[1], e[2] + high), (e[0] - side[0], e[1] - side[1], e[2] + high)]
        k.loft([ring(p), ring(q)], cross if p[2] == q[2] else brace, caps=False)

    I = 10.0
    for z in (0, 6, 12, 18):
        out, inn = corners(E, E), corners(I, I)
        with k.part():
            for i in range(4):
                j, Z = (i + 1) % 4, min(z + 2, TOP)
                mid = _mean([(*out[i], z + 1), (*out[j], z + 1), (*inn[i], z + 1), (*inn[j], z + 1)])
                for a, h, b, H in ((out, z, out, Z), (inn, z, inn, Z), (out, Z, inn, Z), (out, z, inn, z)):
                    k.face([(*a[i], h), (*a[j], h), (*b[j], H), (*b[i], H)], mid, beam)
        r = 0.55 / math.sqrt(2)
        for s, drop in ((1, 0), (-1, 0.06)):
            bar((-I - .4, -s * (I + .4), min(z + 2, TOP) - drop), (I + .4, s * (I + .4), min(z + 2, TOP) - drop), (-s * r * 1.3, r * 1.3), -0.9, -0.04)
    for x in (-1, 1):
        for y in (-1, 1):
            a, b = sorted((x * (E - .04), x * (E - 1.3))), sorted((y * (E - .04), y * (E - 1.3)))
            k.loft([[(a[0], b[0], z), (a[1], b[0], z), (a[1], b[1], z), (a[0], b[1], z)] for z in (1, 19)], beam, caps=False)
    for z in (2, 8, 14):
        for s in (-1, 1):
            at = s * (E - .55)
            bar((-11, at, z + 3.4), (11, at, z - .6), (0, .45), -0.1, 1.1)
            bar((at, -11, z + 3.4), (at, 11, z - .6), (.45, 0), -0.1, 1.1)
    k.done(512, occlusion=5.0, margin=3)


# ------------------------------------------------ the braced frame on four round posts


def frame(name, foot):
    """The foot ends on top of a floor. The other one goes down to the frame below it."""
    def build():
        k, f = Plan("frame"), Finish(name, bevel=0)
        post = f.steel("post", 0xDAD8C8, 0.38, 0.3, custom=worn(0xBFC1BA, 0.4))
        rod = f.steel("rod", 0xCDCFC4, 0.42, 0.3)
        cap = f.dark("cap", 0x3A403E, 0.5)
        R = 1.6
        W = E - R
        # Round, but full enough at the corner of the tile to reach the edge of the sprite.
        turn = [(math.copysign(abs(cos(a)) ** .6, cos(a)) * R, math.copysign(abs(sin(a)) ** .6, sin(a)) * R) for a in ((i + .5) * TAU / 12 for i in range(12))]
        for x in (-W, W):
            for y in (-W, W):
                ring = lambda z: [(x + a, y + b, z) for a, b in turn]
                with k.part():
                    k.loft([ring(foot), ring(19.2)], post, caps=False)
                k.loft([ring(19.2), ring(TOP)], cap, caps=False)
                k.face(ring(TOP), (x, y, 10), cap)
        # The two sides that face the camera hold their braces a little higher. A brace
        # starts inside its post, above the floor that the foot stands on.
        for at, low, high in ((-10.8, 2.0, 16.0), (11.25, 2.85, 16.8)):
            for a, b in ((low, high), (high, low)):
                for put in (lambda t, h: (t, at, h), lambda t, h: (at, t, h)):
                    k.tube([put(-9.4, a), put(9.4, b)], .72, rod, 6, caps=False)
        k.done(256, occlusion=3.0, sharp=50, margin=3)
    return build


MODELS = {
    "pipe-lattice-pale": entry(lattice("pale"), "05F54", "sides away from the camera"),
    "pipe-lattice-gray": entry(lattice("gray"), "02F223", "sides away from the camera"),
    "pipe-lattice-black": entry(lattice("black"), "25F5", "sides away from the camera"),
    "girder-tower": entry(tower, "10F2", "sides away from the camera"),
    "braced-frame-foot": entry(frame("braced-frame-foot", 2), "02F221", "sides away from the camera"),
    "braced-frame": entry(frame("braced-frame", 0), "02F222", "sides away from the camera"),
}
