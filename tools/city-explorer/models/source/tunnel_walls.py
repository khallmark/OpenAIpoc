"""Curved walls, one Ground tile thick, that the maps join into pipes to walk
through and round-sided pools. A wall bulges to one side over two floors, or over
one in the Recycling Plant.

Each file holds every shape of one set, joined as an S on three by three tiles:
a straight wall, a tight corner, a wall on a foot, a wide corner and a straight
wall. The other directions are quarter turns of these tiles, and every tile is
closed at its own ends. Two more files hold a ship's propeller in a pipe."""

from vat_parts import *

USES = ["vat_parts.py"]
R, REACH, THICK = 36.7, 20.5, 2.3
STEPS = [0, 5.5, 10.5, 14.5, 17.6, 19.995]  # heights from the widest point; the last is the open edge


def bulge(r, h, reach=REACH):
    """How far a wall stands out at a true height from its middle, 0 to 24."""
    return max(0, reach - r + math.sqrt(max(0, r * r - h * h)))


def outline(x, y, bx, by, out):
    """The wall seen from above, as ((x, y), way out). x and y name the edge each
    arm reaches, bx and by which way it bulges."""
    u, v = (out if bx > 0 else 24 - out), (out if by > 0 else 24 - out)
    if x == "through":
        return [((0, v), (0, by)), ((24, v), (0, by))]
    if y == "through":
        return [((u, 0), (bx, 0)), ((u, 24), (bx, 0))]
    dx, dy = (1 if x == "+" else -1), (1 if y == "+" else -1)
    arm, wide = (24 - u if dx > 0 else u), dx != bx
    r, n = min(arm, 24 if wide else 5), 7 if wide else 3
    turn = [((u + dx * r * (1 - sin(a)), v + dy * r * (1 - cos(a))), (bx * sin(a), by * cos(a))) for a in (pi / 2 * i / n for i in range(n + 1))]
    return [((24 if dx > 0 else 0, v), (0, by)), *turn, ((u, 24 if dy > 0 else 0), (bx, 0))]


class Tunnel(Plan):
    tile = (0, 0, 0)

    def spot(self, p):
        return super().spot(tuple(a + b * c for a, b, c in zip(p, self.tile, (24, 24, 20))))


def wall(m, mats, tile, x=None, y=None, bx=1, by=1, level="up", foot=False):
    m.tile = tile
    up, rust = level != "low", mats.get("rust")
    z = (lambda h: h) if up else (lambda h: 20 - h)
    line = lambda out: outline(x, y, bx, by, out)
    outer = [line(bulge(R, h * TALL) + (0.4 if h == STEPS[-1] else 0)) for h in STEPS]
    inner = [line(bulge(R - THICK, h * TALL, REACH - THICK)) for h in STEPS]
    flat = lambda rows: [[(*p, z(h)) for p, _ in row] for row, h in zip(rows, STEPS)]
    a, b = flat(outer), flat(inner)
    for rows, normals, way, mat in ((a, outer, 1, mats["shell"]), (b, inner, -1, mats["lining"])):
        # An arm can shrink to nothing at a corner, so the way out is judged in the middle.
        k = (len(rows[0]) - 1) // 2
        (px, py, pz), (nx, ny) = rows[2][k], normals[2][k][1]
        m.sheet(rows, (px - way * nx * 9, py - way * ny * 9, pz), mat, test=(2, k))
    # The open edge, and the two ends.
    top = [a[-1], b[-1]]
    for j in range(len(a[0]) - 1):
        m.face([top[0][j], top[0][j + 1], top[1][j + 1], top[1][j]], (12, 12, 0 if up else 20), mats["shell"])
    ends = {0: (0, -1) if y == "through" else (1 if x == "+" else -1, 0), -1: (1, 0) if x == "through" else (0, -1 if y == "-" else 1)}
    for j, (ex, ey) in ends.items():
        for i in range(len(STEPS) - 1):
            quad = [a[i][j], a[i + 1][j], b[i + 1][j], b[i][j]]
            m.face(quad, (quad[0][0] - ex * 5, quad[0][1] - ey * 5, quad[0][2]), mats["shell"])
    if rust:
        # A rusty lip round the top, and a rusty weld at the widest point.
        for h, H, low, far in {"up": [(18.6, 19.96, 0, 4.6)], "low": [(12.6, 14.6, 17.4, 19.6)], "half": [(18.6, 19.96, 0, 4.6), (2, 4.4, 18.4, 21)]}[level]:
            p, q = line(low), line(far)
            for j in range(len(p) - 1):
                mid = [(p[j][0][i] + p[j + 1][0][i] + q[j][0][i] + q[j + 1][0][i]) / 4 for i in (0, 1)]
                centre = (*mid, (h + H) / 2)
                band = lambda rows, h, H: [(*rows[j][0], h), (*rows[j + 1][0], h), (*rows[j + 1][0], H), (*rows[j][0], H)]
                m.face(band(q, h, H), centre, rust)
                m.face(band(p, h, H), centre, rust)
                for k in (h, H):
                    m.face([(*p[j][0], k), (*p[j + 1][0], k), (*q[j + 1][0], k), (*q[j][0], k)], centre, rust)
    if foot:
        side = lambda v: v if (by if x else bx) > 0 else 24 - v
        spot = (lambda a, b, c: (a, side(b), c)) if x else (lambda a, b, c: (side(b), a, c))
        m.slab(spot(4, 9, 2), spot(20, 23.8, 2.9), mats["shell"], 0.2)
        # A web under the curve.
        web = [(8, 2.9), (18.5, 2.9), (16.3, 9.5), (11.8, 6.2)]
        near, far = ([spot(a, b, c) for b, c in web] for a in (6, 18))
        mid = spot(12, 16, 4.5)
        m.face(near, mid, mats["shell"])
        m.face(far, mid, mats["shell"])
        for i in range(4):
            k = (i + 1) % 4
            m.face([near[i], near[k], far[k], far[i]], mid, mats["shell"])


def everywhere(n, scale):
    """Noise that repeats after a tile both ways across the map."""
    x = axes(n)
    p = [n.math("MULTIPLY", n.math(f, n.math("MULTIPLY", v, TAU / TILE)), scale) for v in x[:2] for f in ("COSINE", "SINE")]
    at = n.new("CombineXYZ", {0: p[0], 1: p[1], 2: p[2]}).outputs[0]
    return n.new("TexNoise", {"Vector": at, "W": p[3], "Scale": 1.0, "Detail": 3}, noise_dimensions="4D").outputs[0]


def drips(top, reach):
    """Rust that has run down from the lip."""
    def pattern(n, c, r):
        edge = n.math("ADD", axes(n)[2], n.math("MULTIPLY", n.math("SUBTRACT", everywhere(n, 9), 0.5), reach * 2.4))
        k = n.math("MULTIPLY", n.ramp(edge, top - reach, top - reach * 0.2), 0.8)
        return n.mix(k, c, rgb(0x7E4C22)), n.math("ADD", r, n.math("MULTIPLY", k, 0.3)), None
    return pattern


def paints(p, rust, top):
    marks = dict(pattern=drips(top, 9)) if rust else {}
    mats = {"shell": coat(f"{p}.paint", 0x2C8C9A, 0.3, 0.25, edge=0x64C4B4, soot=0.25, **marks),
            "lining": coat(f"{p}.lining.paint", 0x22707E, 0.36, 0.25, soot=0.25, bevel=0)}
    if rust:
        mats["rust"] = coat(f"{p}.rust.paint", 0x96551F, 0.7, 0.2, soot=0.3)
    return mats


def pipe(p, rust, floors):
    m = Tunnel("wall", (3, 3))
    mats = paints(p, rust, high(20 * floors))
    for z, level in ((0, "half"),) if floors == 1 else ((0, "low"), (1, "up")):
        wall(m, mats, (0, 0, z), x="through", by=1, level=level)
        wall(m, mats, (1, 0, z), x="-", y="+", bx=-1, by=1, level=level)
        wall(m, mats, (1, 1, z), y="through", bx=-1, level=level, foot=level == "low")
        wall(m, mats, (1, 2, z), x="+", y="-", bx=-1, by=1, level=level)
        wall(m, mats, (2, 2, z), x="through", by=1, level=level)
    bake([m.object()], 1024, occlusion=5)


def propeller(m, place, blade, hub):
    """Five cupped blades on a pointed hub. place(a, b, c) puts across, along and up."""
    size = 5.55
    for k in range(5):
        faces = []
        for side in (1, 0):
            rows = []
            stations = ((0.8, 0.32, 0.45), (1.9, 0.48, 0.62), (3.0, 0.52, 0.64), (4.0, 0.44, 0.52), (4.5, 0.33, 0.38), (4.75, 0.14, 0.18))
            for i, (r, w, pitch) in enumerate(stations):
                row = []
                for s in (-1, -0.5, 0, 0.5, 1):
                    a = k * TAU / 5 + s * w + r * 0.06
                    thick = (1 - s * s) * 0.22 * side if 0 < i < len(stations) - 1 else 0
                    row.append(place(size * r * cos(a), size * (s * pitch + thick), size * r * sin(a) / TALL))
                rows.append(row)
            a = k * TAU / 5 + 0.15
            behind = place(size * 2.5 * cos(a), -12 if side else 12, size * 2.5 * sin(a) / TALL)
            m.sheet(rows, behind, blade, test=(1, 1))
    profile = ((-2.55, 0.05), (-1.75, 0.8), (-0.45, 0.95), (0.35, 0.95), (0.95, 0.7), (1.3, 0.05))
    m.sheet([[place(size * r * cos(i * TAU / 12), size * b, size * r * sin(i * TAU / 12) / TALL) for i in range(12)] for b, r in profile], place(0, 0, 0), hub, wrap=True, test=(1, 0))


def fan(p, along):
    m = Tunnel("fan", (1, 3) if along else (3, 1))
    mats = paints(p, False, 0)
    if along:
        wall(m, mats, (0, 2, 1), x="through", by=1)
        wall(m, mats, (0, 0, 1), x="through", by=-1)
        m.tile = (0, 0, 0)
        m.slab((0, 24, 2), (24, 48, 3), mats["shell"], 0)
        place = lambda a, b, c: (14.3 + b, 36 + a, 20 + c)
    else:
        for z, level in ((0, "low"), (1, "up")):
            wall(m, mats, (2, 0, z), y="through", bx=1, level=level)
            wall(m, mats, (0, 0, z), y="through", bx=-1, level=level)
        m.tile = (0, 0, 0)
        m.slab((0, 0, 2), (72, 24, 3), mats["shell"], 0)
        place = lambda a, b, c: (36 + a, 15 + b, 20 + c)
    propeller(m, place, coat(f"{p}.blade.trim", 0x8E9294, 0.3, 0.8, soot=0.2, bevel=0), coat(f"{p}.hub.trim", 0xD8DADC, 0.15, 0.9, soot=0.2, bevel=0))
    bake([m.object()], 1024, occlusion=5)


MODELS = {
    "water-tunnel": (lambda: pipe("water-tunnel", False, 2), prop(["20F138-165"])),
    "sewage-tunnel": (lambda: pipe("sewage-tunnel", True, 2), prop(["19F138-165"])),
    "recycling-channel": (lambda: pipe("recycling-channel", True, 1), prop(["33F58", "33F63", "33F66", "33F71", "33F74", "33F76", "33F78", "33F80", "33F83", "33F85", "33F87", "33F89"])),
    "tunnel-propeller": (lambda: fan("tunnel-propeller", False), prop(["20F166-171"])),
    "tunnel-propeller-across": (lambda: fan("tunnel-propeller-across", True), prop(["20F172-175"])),
}
