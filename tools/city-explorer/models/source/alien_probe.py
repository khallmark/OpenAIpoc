"""Alien Probe: an egg of hide with one long mouth, filled by a perforated net.
Follows the 02UFO-F plate and the city sprites; one egg was fitted to both
outlines. On this hull degrees run round the long axis (0 is the front, 90 is
up) and v runs along it, from the end on the viewer's left (0) to the right (1)."""

from creature_parts import bake_hide
from saucer_parts import *

R = "alien-probe"
USES = ["creature_parts.py", "saucer_parts.py"]
LENGTH, DEPTH, HEIGHT, TAPER, SQUARE, HEADING = 14.23, 6.82, 7.73, -0.05, 1.12, math.radians(-14.3)
# Edge of the mouth, traced on the plate from the left end over the top. The
# last seven points close it underneath, where no art shows it.
MOUTH = [(-40, 0.21), (-25, 0.215), (-12, 0.24), (3, 0.29), (11, 0.34), (16, 0.40), (20, 0.46), (24, 0.52), (25, 0.58), (23, 0.65), (18, 0.71), (11, 0.76), (-2, 0.81), (-31, 0.855),
         (-62, 0.85), (-92, 0.79), (-108, 0.68), (-112, 0.55), (-108, 0.42), (-94, 0.30), (-64, 0.225)]


def place_on(d):
    """Egg point for a direction (left to right, front, up)."""
    x, y, z = d
    s = math.hypot(y, z)
    k = s**SQUARE * (1 - TAPER * x) / max(s, 1e-9)
    x, y, z = LENGTH * x, DEPTH * y * k, HEIGHT * z * k
    return Vector((x * cos(HEADING) - y * sin(HEADING), -(x * sin(HEADING) + y * cos(HEADING)), z))


def direction(degrees, v):
    a, t = math.radians(degrees), pi * v
    return Vector((-cos(t), sin(t) * cos(a), sin(t) * sin(a)))


def egg(degrees, v, out=0.0):
    d = direction(degrees, v)
    p = place_on(d)
    return p + lift(d) * out if out else p


def lift(d):
    """Outward normal at a direction."""
    side = d.orthogonal().normalized()
    up = d.cross(side)
    e = 0.01
    n = (place_on((d + side * e).normalized()) - place_on((d - side * e).normalized())).cross(
        place_on((d + up * e).normalized()) - place_on((d - up * e).normalized())).normalized()
    return n if n.dot(place_on(d)) > 0 else -n


def build():
    c = COLOURS[R]
    skin, net, crease = f"{R}.hide", f"{R}.net.gill", f"{R}.vein"

    def charred(n, col, r):
        """The left end and the back burn black in long strands."""
        x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
        strands = n.noise(1.0, 4, n.scaled((0.16, 1.1, 1.1)), 0.6)
        lit = n.math("MULTIPLY", n.ramp(x, -14.5, -8.5), n.math("SUBTRACT", 1.0, n.ramp(y, -3.0, 3.5)))
        lit = n.math("ADD", lit, n.math("MULTIPLY", n.ramp(strands, 0.48, 0.70), 0.7), clamp=True)
        return n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, lit), 0.85), col, rgb(c["hide"][0])), r

    def rind(n):
        """Long fibres. The cracks traced below go on over the back as a net."""
        line, h = crackle(n, 0.15, 0.035, 1.0)
        back = n.ramp(n.new("SeparateXYZ", {0: n.pos}).outputs[1], 0.5, 2.5)
        fibres = n.math("ADD", n.math("MULTIPLY", n.noise(1.0, 4, n.scaled((0.2, 1.6, 1.6)), 0.6), 0.6), n.math("MULTIPLY", n.noise(2.2, 5), 0.5))
        line = n.math("MULTIPLY", line, back)
        return line, n.math("SUBTRACT", fibres, line)

    hide(skin, c["hide"], relief=rind,
         depth=0.22, rough=0.34, size=1.3, after=charred)
    web(net, c["net"])
    worm(crease, c["crease"])
    m = Mesh(R)
    # Rings spread from the middle of the mouth to its edge, then on round the
    # egg to the far side, so the lip is an edge loop of any shape.
    centre = direction(-43, 0.53)
    e1 = (Vector((1, 0, 0)) - centre * centre.x).normalized()
    e2 = centre.cross(e1)
    edge = sorted((math.atan2(d.dot(e2), d.dot(e1)) % TAU, centre.angle(d)) for d in (direction(*p) for p in MOUTH))
    edge = [(edge[-2][0] - TAU, edge[-2][1]), (edge[-1][0] - TAU, edge[-1][1]), *edge, (edge[0][0] + TAU, edge[0][1]), (edge[1][0] + TAU, edge[1][1])]
    sides, inner, outer = 132, 34, 15
    rows = []
    steps = [(k / inner, 0) for k in range(inner)] + [(1, 0), (1, 0.012), (1, 0.035)] + [(1, 0.035 + 0.965 * (k / outer) ** 1.15) for k in range(1, outer + 1)]
    for s, beyond in steps:
        row = []
        for i in range(sides):
            f = i * TAU / sides
            lip = curve(edge, f)[0]
            t = lip * s + (pi - lip) * beyond
            d = centre * cos(t) + (e1 * cos(f) + e2 * sin(f)) * sin(t)
            p, pit = place_on(d), 0.0
            if beyond:
                out = {0.012: 0.26, 0.035: 0.24}.get(beyond, 0.2 * max(0, 1 - beyond * 6))
            elif s == 1:
                out = -0.15
            else:
                # Bean-shaped pits between the cords of the net.
                q = Vector((p.x * 0.42, p.y * 0.58, p.z * 0.58))
                # noise_vector is seeded from the clock, so take three samples.
                q += 0.36 * Vector([noise.noise(q * 1.3 + Vector((9.1 * k, 4.7 * k, 0))) for k in range(3)])
                near = noise.voronoi(q)[0]
                pit = smoothstep(0.07, 0.21, near[1] - near[0]) * (1 - smoothstep(0.46, 0.66, near[0])) * (1 - smoothstep(0.88, 0.96, s))
                out = lerp(-0.1, -0.7, s**6) - 0.8 * pit
            row.append(m.v(p + lift(d) * out, mask=pit))
        rows.append(row)
    for row, at in ((rows[0], 0), (rows[-1], -1)):
        rows[at] = [row[0]] * sides
    m.grid(rows[: inner + 1], net, wrap=True)
    m.grid(rows[inner:], skin, wrap=True)

    # Dark creases of the hide, traced on the plate.
    for path in (
        [(42, 0.24), (34, 0.29), (30, 0.31), (20, 0.33), (14, 0.335)],
        [(34, 0.29), (36, 0.325), (28, 0.345)],
        [(39, 0.37), (40, 0.40), (52, 0.42)],
        [(71, 0.41), (50, 0.43), (42, 0.47), (39, 0.50), (30, 0.51), (24, 0.50)],
        [(39, 0.50), (47, 0.54), (48, 0.60), (37, 0.605), (29, 0.57), (30, 0.51)],
        [(47, 0.60), (57, 0.60), (68, 0.565), (79, 0.54)],
        [(46, 0.60), (39, 0.62), (32, 0.67), (23, 0.71)],
        [(40, 0.64), (47, 0.655), (52, 0.67), (60, 0.68)],
    ):
        vein(m, egg, path, 0.24, crease, tip=0.6, sides=5, jag=0.25)
    z = [p.z for p in m.verts]
    m.verts = [p - Vector((0, 0, (min(z) + max(z)) / 2)) for p in m.verts]
    bake_hide(m.object(), 1024, occlusion=4)  # its pits fold over in the kit's unwrap


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_PROBE"],
                      "inferred": ["lower edge of the mouth and the underside", "creases on the far side"]})}
