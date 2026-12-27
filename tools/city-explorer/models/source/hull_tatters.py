"""Inner walls, exposed ribs and diagonal cuts through the hulls of UFOs 51 to 58.

In a wall's frame u measures distance along the wall, d depth into the room.
A run of lining has a shared cross section at either end. The dark ribs swell
out of a red membrane. The opposite face has a shallower impression of them.
"""

from tabletop_parts import *
from ufo_hull_hide import hide, OLIVE, UP

USES = ["tabletop_parts.py", "ufo_hull_hide.py"]
MODELS = {}


def build(name, tags, draw, *args):
    def make():
        k, f = Plan("hull"), Finish("ufo-" + name, bevel=0)
        with k.at((-12, -12)):
            draw(k, f, *args)
        k.done(256, occlusion=1.8, sharp=54, margin=4)
    MODELS["ufo-" + name] = entry(make, tags, "the reverse of the hull and the depth of its folds")


def pigment(f, label, tones, marks=None):
    def mottled(n, c, r):
        blot = n.noise(0.21, 3, distort=0.6)
        for edge, tone in zip((0.42, 0.52, 0.64), tones[1:]):
            c = n.mix(n.ramp(blot, edge - 0.03, edge + 0.03), c, rgb(tone))
        grain = n.noise(0.83, 3)
        if marks:
            c = n.mix(n.ramp(grain, 0.68, 0.74), c, rgb(marks))
        return c, r, (grain, 0.22)
    return f.new(label + ".hide", tones[0], 0.65, custom=mottled)


def lining(f, left):
    red = pigment(f, "lining", (0x390706, 0x490D08, 0x501322, 0x702326))
    shade = pigment(f, "socket", (0x100E0B, 0x191610, 0x252216))
    tones = (0x242316, 0x30301C, 0x39372D, 0x4B4041) if left else (0x302E21, 0x38372F, 0x453C3D, 0x55494A)
    rib = pigment(f, "rib", tones, 0x86503C)
    return red, shade, rib


def wall(k, left):
    return k.within(lambda p: (p[1], p[0], p[2]) if left else p)


# The centre lines of the raised ribs, with their radii. Several panels
# have the same frame with the cross ribs growing in different directions.
FOOT = ((0, 3, 2), (6, 3.6, 2.7), (15, 3.4, 2.8), (24, 3, 2))
HEAD = ((0, 18.4, 1), (7, 18.8, 1.6), (15, 18.1, 1.4), (24, 18.4, 1))
POST = ((3, 2, 3), (4, 10, 3.3), (2, 19, 2.2))
RIBS = {
    2: (((21, 3, 6), (15, 6, 4), (14, 11, 3.1), (11, 16, 5.8), (18, 19, 3.8)),
        ((1, 8, 1.1), (6, 8.5, 2.1), (14, 9, 1.7))),
    3: (((9, 19, 3.5), (14, 15, 3.7), (16, 12, 2.5), (11, 4, 4.8)),
        ((2, 16, 3), (2, 13, 1.2)), ((2, 10, 1), (3, 3, 3))),
    1: (((2, 18, 2.7), (4, 13, 3.6), (9, 10.6, 2.6), (16, 10.2, 2), (24, 11, 2)),),
    4: (((4, 18, 4), (11, 14, 5), (10, 10, 5.7), (10, 4, 5), (17, 2, 5)),),
    5: (((10, 18, 4.5), (10, 14, 3.5), (20, 16, 2.5), (24, 16, 2)),
        ((10, 14, 3), (14, 11, 3), (7, 9, 1.6)), ((22, 11, 2), (16, 7, 2), (8, 6, 1.7))),
    6: (((3, 16, 4), (13, 12, 5), (13, 7, 5.8), (19, 2, 4)), ((17, 18, 4), (14, 12, 4))),
    7: (((14, 19, 4.5), (13, 15, 2.8), (11, 7, 4), (10, 2, 4.6)), POST),
    8: (((13, 18, 3.1), (15, 12, 5), (14, 5, 3.5), (17, 1, 3.6)), ((4, 18, 2), (4, 12, 3.5), (11, 10, 2))),
    9: (((2, 17, 4), (6, 14, 3), (12, 13, 2), (22, 14, 2)), ((0, 9, 1.7), (15, 8, 2.4), (24, 9, 1.8))),
    10: (((6, 17, 3.5), (13, 14, 6), (17, 9, 5), (19, 3, 4)),),
    11: (((14, 19, 4), (14, 15, 3.2), (14, 9, 3.4), (9, 4, 4.5)), POST),
}


def distance(u, z, paths):
    """Distance to the edge of a tapering rib in the plane of the wall."""
    nearest = 30
    for path in paths:
        for (a, b, r), (x, y, s) in zip(path, path[1:]):
            dx, dy = x - a, (y - b) * TALL
            t = max(0, min(1, ((u - a) * dx + (z - b) * TALL * dy) / (dx * dx + dy * dy)))
            nearest = min(nearest, math.hypot(u - a - t * dx, (z - b) * TALL - t * dy) - lerp(r, s, t))
    return nearest


def panel(k, f, left, number, foot=False, diagonal=False, charred=False):
    red, shade, rib = lining(f, left)
    paths = (*RIBS[number], HEAD, FOOT)
    if not left:
        paths += (POST,)
        if number in (2, 6, 10):
            paths += (((7, 13, 8), (17, 10, 9.8), (20, 16, 5)),)
    if foot:
        footplate(k, rib)

    def vertex(u, z, rear):
        # Suppress the undulation at the joints. The shallow rim at the
        # ceiling exposes the red core even on the solid panels.
        fade = smoothstep(0, 3.5, min(u, 24 - u))
        wave = sin(0.6 * u + z * 0.8) + 0.5 * sin(1.1 * u - 0.45 * z)
        peak = distance(u, z, paths) + wave * 0.35
        swell = 1 - smoothstep(-2.5, 2, peak)
        edge = 1 - smoothstep(17.8, 20, z + 0.48 * fade * wave)
        toe = smoothstep(0, 2.4, z) if number <= 3 and not foot else 1
        common = 1.8 + (3 if left else 2.3) * edge * smoothstep(0, 2.4, z)
        high = 1.8 + (3.3 * swell + wave * 0.23) * edge * toe
        depth = lerp(common, high, fade)
        if number > 3 and not diagonal:
            depth = lerp(depth, 5.95, fade * (1 - smoothstep(0.4, 3, z)))
        if foot:
            depth += 9 * (1 - smoothstep(1, 7, z)) * (0.32 + 0.68 * fade)
        if rear:
            depth = 0.43 * fade * (1 - swell) * edge
        return (u, depth, 0.1 + 0.98 * z if foot else z), peak * fade, edge

    def point(u, d, z):
        if diagonal:
            return u + (1 - u / 24) * d, 24 - u + u / 24 * d, z
        return u, d, z

    with wall(k, left), k.part():
        faces = []
        for rear in ((False,) if diagonal else (False, True)):
            grid = [[vertex(i * 1.5, j * UP / 18, rear) for i in range(17)] for j in range(19)]
            for a, b in zip(grid, grid[1:]):
                for i in range(16):
                    corners = (a[i], a[i + 1], b[i + 1], b[i])
                    ps, peaks, edges = zip(*corners)
                    h, e = sum(peaks) / 4, sum(edges) / 4
                    ink = red if h > 1.7 or e < 0.51 else shade if h > 0.25 else rib
                    u, d, z = (sum(v) / 4 for v in zip(*ps))
                    k.face([point(*p) for p in ps], point(u, d + (1 if rear else -1), z), ink)
            faces.append([[point(*v[0]) for v in row] for row in grid])
        if diagonal:
            # The diagonal wall encloses the whole far triangle. Fan out
            # from the opposite corner to the ripples of the cut.
            front = faces[0]
            lid = pigment(f, "scab", (0x0E0811, 0x21191A, 0x412633, 0x65381C)) if charred else red
            for j, inside, ink in ((0, 1, shade), (-1, 18, lid)):
                for a, b in zip(front[j], front[j][1:]):
                    k.face([(0, 0, a[2]), a, b], (12, 12, inside), ink)
                for p, corner in ((front[j][0], (0, 24)), (front[j][-1], (24, 0))):
                    k.face([(0, 0, p[2]), p, (*corner, p[2])], (12, 12, inside), ink)
            for i, corner in ((0, (0, 24)), (-1, (24, 0))):
                for a, b in zip(front, front[1:]):
                    p, q = a[i], b[i]
                    k.face([p, q, (*corner, q[2]), (*corner, p[2])], (12, 12, 10), rib)
                    k.face([(0, 0, p[2]), (*corner, p[2]), (*corner, q[2]), (0, 0, q[2])], (12, 12, 10), red)
            return
        front, back = faces
        for j, inside, ink in ((0, 1, shade), (-1, 18, red)):
            for a, b, c, d in zip(front[j], front[j][1:], back[j], back[j][1:]):
                k.face([a, b, d, c], (12, 12, inside), ink)
        for i in (0, -1):
            for a, b, c, d in zip(front, front[1:], back, back[1:]):
                k.face([a[i], b[i], d[i], c[i]], (12, 12, 10), rib)


def wall_tags(side, number):
    tags = ["51" + side + str(number)]
    group = 53 if number >= 12 or (number == 8 and side == "L") else 52
    tags.append(str(group) + side + str(number))
    if side == "R" and number in (1, 3, 5, 9):
        tags.append("57R" + str(number))
    return " ".join(tags)


for number in RIBS:
    for side in ("R", "L"):
        build(f"inner-{side.lower()}{number}", wall_tags(side, number), panel, side == "L", number)


def footplate(k, rib):
    """At the foot of 58F82/83 the last fold spreads over a whole floor tile."""
    k.molding(rect((0, 0), (24, 24)), [(0, 0), (0, 0.4), (0.5, 0.8)], rib, top=rib, bottom=rib)


for index, pattern in ((93, 1), (91, 5), (92, 3), (90, 11), (208, 7)):
    tag = "58F208" if index == 208 else "51F" + str(index)
    build("inner-slant-" + str(index), tag, panel, False, pattern, False, True, index == 208)
build("inner-foot-r", "58F83", panel, False, 4, True)
build("inner-foot-l", "58F82", panel, True, 2, True)


# ------------------------------------------------------------------ scorched walls


def strand(k, ink, path, sides=7):
    """A torn strand following (along, depth, height, radius). Cut its ends
    on the same planes as the underlying wall."""
    with k.within(lambda p: (max(0, min(24, p[0])), max(0, p[1]), max(0, min(UP, p[2])))):
        k.tube([p[:3] for p in path], [p[3] for p in path], ink, sides)


def cinder(k, f, left, number):
    """Blackened webs. In the lower group a pale tendon stands proud of the char."""
    coal = pigment(f, "char", (0x040303, 0x0B0710, 0x180A21, 0x201815))
    rust = pigment(f, "oxide", (0x271226, 0x532632, 0x713F21, 0x954D39))
    bone = pigment(f, "ash", (0x332730, 0x60505B, 0x887A74, 0xAD9B8D))
    low = number >= 28
    turn = number % 4
    with wall(k, left):
        # The ripped lower margin sags most below the severed branches.
        stations = (0, 3, 6, 9, 12, 15, 18, 21, 24)
        if low:
            hem = (2.6, 2.6, 2.5, 2.6, 2.8, 2.8, 2.7, 2.5, 2.6)
            if turn in (1, 2):
                hem = (2.6, 0.7, 0.6, 1.1, 2, 2.3, 2.6, 2.5, 2.6)
        else:
            hem = (0.1, 2.7, 1.8, 2.3, 2.4, 1.7, 0.8, 0.6, 0.1)
        with k.part():
            for j, (a, b) in enumerate(zip(stations, stations[1:])):
                def section(i):
                    u, z = stations[i], hem[i]
                    d = 1.1 + 0.32 * sin(u * pi / 6)
                    return [(u, 0, z), (u, d, z), (u, d + 0.4, 13), (u, d, UP), (u, 0, UP)]
                p, q = section(j), section(j + 1)
                inside = ((a + b) / 2, 0.5, 11)
                for i in range(5):
                    k.face([p[i - 1], p[i], q[i], q[i - 1]], inside, coal)
                if a == 0:
                    k.face(p, inside, coal)
                if b == 24:
                    k.face(q, inside, coal)

        # Each ridge ends in a hooked point at the broken edge.
        for i, h in enumerate((18.3, 14.1, 10, 6.2, 2.6)):
            if i == 4 and low:
                break
            bend = sin(turn * 2 + i * 1.5)
            line = [(0, 5.5, h, 0.65), (2, 4, h + 0.2, 1.7), (6, 2.6, h + bend, 1.45),
                    (11, 2.3, h - 0.8, 1.6), (16, 2, h + bend, 1.95), (21, 2.4, h, 1.5), (24, 2, h, 1.4)]
            strand(k, coal, line)
            if (turn + i) % 3 != 0:
                strand(k, rust, [(u, d + r * 0.89, z + 0.24, 0.18 + 0.28 * r) for u, d, z, r in line[1:6]])
        for i in range(3):
            u = 6 + i * 6
            sway = 3 * sin(1.7 * (turn + i))
            strand(k, coal, [(u, 1.8, 19, 1), (u + sway, 3.1, 15, 1.6), (u, 3.4, 12, 1),
                             (u - sway, 3, 8, 1.7), (u, 2, 5 if low else 2, 1.4)])
            if turn == i or turn == 3:
                strand(k, rust, [(u, 2.8, 19, 0.26), (u + sway, 4.4, 15, 0.78),
                                 (u, 4.3, 12, 0.46), (u - sway, 4.7, 8, 0.22)])
        if low:
            dip = (0, 2.8, 1.6, 0.4)[turn]
            # The narrower core runs square through the join behind the torn end.
            strand(k, bone, [(0, 2.7, 6.3, 1.2), (1.5, 2.7, 6.3, 1.2), (5, 5.7, 9 - dip, 1.4)], 9)
            strand(k, bone, [(0, 9.8, 9.6, 1.1), (2, 8.1, 9.4, 2.3), (5, 5.7, 9 - dip, 2.6),
                             (10, 4, 7.6 - dip, 1.85), (15, 4, 7 - dip * 0.65, 1.5),
                             (19, 4.2, 6.5, 2.2), (22.5, 2.7, 6.3, 1.2), (24, 2.7, 6.3, 1.2)], 9)
            if turn in (1, 2):
                strand(k, coal, [(2, 3.4, 14, 1.7), (3, 5.2, 9, 2.4), (2, 4.3, 4, 2.1), (0, 5, 2.4, 0.55)])
        else:
            for u, d in ((0, 7.8), (11 if left else 15, 6.6), (18 if left else 22, 6.2)):
                strand(k, coal, [(u, 2.4, 8, 1.6), (u + 0.7, 4.1, 4.6, 2), (u, d, 2.2, 0.65)])
                strand(k, rust, [(u, 4, 8, 0.4), (u + 0.7, 5.9, 4.6, 0.62), (u, d, 2.2, 0.42)])


BURNS = {
    "r30": "52R30", "l30": "51L30 52L30", "l24": "51L24 52L24", "r24": "52R24",
    "r29": "52R29", "r28": "52R28", "l29": "51L29 52L29", "r26": "51R26 53R26",
    "r31": "52R31 58R31", "l31": "51L31 52L31", "l28": "51L28 52L28", "r25": "51R25 53R25",
    "l25": "51L25 54L25", "l26": "51L26 54L26 55L26", "r27": "53R27", "l27": "51L27 54L27",
}
for code, tags in BURNS.items():
    build("cinder-" + code, tags, cinder, code[0] == "l", int(code[1:]))


# ------------------------------------------------------------------ broken ribs


def stump(k, f, left, number):
    _, dark, rib = lining(f, left)

    def branch(*sections):
        # Cross sections of a bent prong, given by height, centre along
        # the wall, half width along it and depth into the room.
        rings = []
        for z, u, width, d in sections:
            rings.append([(u + width * cos(a), d * (0.51 + 0.49 * sin(a)), z)
                          for a in (i * TAU / 10 for i in range(10))])
        k.loft(rings, lambda i, j: dark if 5 <= j < 9 else rib)

    with wall(k, left):
        # A low, ragged sill joining the two ends.
        middle = 3.9 if number == 13 else 3
        runs = ((0, 5, 2.7), (3, 6, 3.9), (8, 5.7, middle), (14, 6, middle), (20, 5, 3), (24, 3.6, 2))
        if number == 12:
            runs = ((0, 5.2, 2.5), (4, 7, 4.3), (11, 9, 4.6), (17, 9.2, 4.4), (21, 8.7, 4), (24, 7.5, 2.6))
        elif number == 15:
            runs = tuple((u, d + (1.5 if u >= 8 else 0), h) for u, d, h in runs)
        rings = [[(u, 0, 0), (u, d - 1, 0), (u, d, 1), (u, d * 0.84, h * 0.81),
                  (u, d * 0.45, h), (u, 0, h * 0.82)] for u, d, h in runs]
        k.loft(rings, lambda i, j: dark if j in (0, 5) else rib)
        if number == 13:
            # Both the lower opening and the slit at the crown go right through.
            a, b = (7, 19.5) if left else (8.6, 20)
            apex = 13 if left else 16
            branch((1, a, 5.9, 5.8), (6, a, 4.8, 6.6), (11, a, 3.1, 5),
                   (14, a + 1, 2.7, 4.5), (16.6, a + 3, 2.6, 4), (18.1, apex, 1.7, 3))
            branch((1, b, 4, 4.2), (6, b, 4, 5.6), (10, b, 3 if left else 4, 5.4),
                   (14, b - 1, 2.7, 5), (16.1, apex + 3, 2.4, 4.3), (18.1, apex, 1.1, 3.6))
            strand(k, rib, [(a, 2, 11, 1.8), (11, 2.8, 12.3, 2.3), (15, 2.8, 12, 1.9), (b, 2, 11, 2)], 9)
        elif number == 12:
            branch((1, 12, 10.2, 5.8), (5, 14, 7.8, 6.4), (8.7, 12.6, 5, 6),
                   (10, 10, 4.6, 5.7), (11.5, 7.2, 4, 5), (11.95, 5.1, 1.5, 3))
        elif number == 14:
            branch((1, 12, 11.9, 5.5), (4, 13.5, 10.5, 5.8), (7, 13, 10.6, 5.5),
                   (9, 11, 9.6, 4.9), (9.8, 6, 4, 4.8), (11.1, 1.8, 1.7, 5.9))
            strand(k, rib, [(1, 4, 10.75, 1.2), (0, 5.6, 11.25, 0.6)])
        elif left:
            branch((1, 8, 8, 6.8), (4, 8, 7.5, 6.5), (7.2, 7, 6, 5.5), (8.4, 6, 3.7, 4.9), (8.6, 6, 1, 3))
        else:
            branch((1, 12, 11, 5), (4, 13, 8.8, 5.4), (6.6, 15, 5.7, 5.3), (8, 15, 3.8, 4.2), (8.7, 15, 1, 3))


for number in (13, 14, 12, 15):
    for side in ("R", "L"):
        build(f"stump-{side.lower()}{number}", wall_tags(side, number), stump, side == "L", number)


# ------------------------------------------------------------------ hull cuts

# Use the repeating hide of the olive hull halves 54F22 and 54F23. The
# transverse cuts are eased at their exposed edge, square at both joints.
HIDES = {
    "olive": OLIVE,
    "mauve": ([(0, 0x40363A), (0.46, 0x4F424B), (0.54, 0x713C61), (0.64, 0x963379)], [(0x66595D, 0.52, 0.65, 5)]),
    "pink": ([(0, 0x4A3645), (0.41, 0x534F58), (0.49, 0x7B3868), (0.54, 0x953A7D), (0.63, 0xB57194)], []),
    "umber": ([(0, 0x410804), (0.39, 0x551C14), (0.50, 0x572833), (0.56, 0x703F21)], []),
    "red": ([(0, 0x541013), (0.4, 0x701819), (0.53, 0x8F231D), (0.62, 0x833821)], []),
    "coral": ([(0, 0x642318), (0.41, 0x872820), (0.49, 0x944336), (0.63, 0xB06D57)], []),
}


def membrane(k, f, color, shape):
    ink = f.new("hide", HIDES[color][0][0][1], 0.72, custom=hide(*HIDES[color]))
    if shape in ("left", "right", 22, 23):
        # A raised, scalloped bead along the diagonal. The other two sides
        # remain flush with the neighbouring tiles, even at the narrow ends.
        deep = color == "umber"
        rounded = shape in (22, 23)
        with wall(k, shape in ("right", 22)):
            rim = pigment(f, "edge", (0x272238, 0x353451, 0x15514D)) if deep else ink
            rings = []
            for i in range(21):
                z = i * UP / 20
                lap = (0.5 + 0.5 * cos(1.31 * z + 0.5)) ** 2
                extent = 4.8 + 2.15 * lap if deep else 2.3 + 1.4 * lap
                if rounded:
                    extent = 0.4 if shape == 23 else 2 + 1.8 * lap
                e = extent * (0.34 + 0.66 * smoothstep(0, 2.5, min(z, 20 - z)))
                # From the back corner round the exposed tip to the edge.
                line = [(0, 0), (e * 0.72, 0), (1.6 + 0.9 * e, 1.6), (e + 4, 4),
                        (8 + e * 0.82, 8), (13 + e * 0.78, 13), (18 + 0.48 * e, 18 - 0.42 * e),
                        (24, 24 - 0.68 * e), (24, 24), (0, 24)]
                rings.append([(*pt, z) for pt in line])
            k.loft(rings, lambda i, j: rim if j in (2, 3, 5, 6) and i % 5 in (0, 4) else ink)
    elif shape in (21, 24, "near"):
        plan = [(0, 0), (24, 0), (0, 24)] if shape == 21 else [(24, 24), (0, 24), (24, 0)]
        ease = 0.65 if shape == "near" else 2.6
        # Only the diagonal is bevelled. Its ends slide along the two joins.
        k.molding(plan, [(ease, 0), (ease * 0.24, 0.45), (0, 1.9), (0, 18.1),
                         (ease * 0.24, 19.55), (ease, UP)], ink, joints=(0, 2), top=ink, bottom=ink)
    else:
        top = {59: 12.6, 62: UP, 64: 2.9}[shape]
        ease = 0.65 if shape == 64 else 1.7
        # At the deepest inset the short corner must still have positive length.
        k.molding(rect((0, 0), (24, 24), 0.8 if shape == 64 else 1.2),
                  [(ease, 0), (0, ease * 0.8), (0, top - ease), (0.32 * ease, top - 0.23 * ease), (ease, top)],
                  ink, top=ink, bottom=ink)


for color, side, tags in (
    ("red", "right", "51F67 57F50"), ("red", "left", "51F66"), ("red", "near", "51F89"),
    ("umber", "near", "51F88"), ("umber", "right", "51F65 56F67"), ("umber", "left", "51F64 56F66"),
):
    build(f"membrane-{color}-{side}", tags, membrane, color, side)

for group, color, shapes in (("51", "mauve", (62, 21, 22, 23, 24)), ("54", "olive", (21, 24)),
                             ("58", "coral", (64, 59)), ("52", "pink", (21, 22, 23, 24))):
    label = "red" if color == "coral" else color
    for shape in shapes:
        build(f"membrane-{label}-{shape}", group + "F" + str(shape), membrane, color, shape)
