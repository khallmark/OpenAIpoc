"""Multiworm. The 07MLTWRM plate gives the maw, fangs and lumpy hide, its
autopsy plate the flank stubs and blunt tail; the sprites give the flat,
tapering body and the pose that bunches it up to half its length."""

from worm_parts import *

R = "multiworm"
CLAY, WET, HORN = f"{R}.clay", f"{R}.wet.clay", f"{R}.horn.clay"

# along, centre height, half width, half height
BODY = [(-19.0, 4.0, 5.9, 3.4), (-18.4, 4.05, 6.5, 3.85), (-17.0, 4.1, 6.9, 4.05), (-14.0, 4.2, 7.0, 4.2), (-10.5, 4.0, 6.5, 4.0), (-6.0, 3.6, 5.5, 3.5),
        (-1.0, 3.1, 4.5, 2.95), (4.0, 2.6, 3.6, 2.4), (8.0, 2.3, 3.0, 2.0), (10.8, 2.1, 2.5, 1.7), (12.0, 2.05, 1.5, 1.05), (12.3, 2.05, 0.3, 0.2)]
JOINTS = [-16.0, -12.0, -8.5, -5.0, -1.5, 2.0, 5.5, 9.0]
WORM = Worm(BODY, JOINTS, sides=36, rough=0.13, corner=3.2)
# The maw, from the lips to the throat.
MAW = [(-19.35, 4.0, 5.35, 2.95), (-19.2, 4.0, 4.75, 2.45), (-18.4, 4.0, 4.4, 2.2), (-16.5, 4.05, 4.3, 2.25), (-13.5, 4.1, 3.7, 2.0), (-11.0, 4.1, 2.4, 1.4), (-9.6, 4.1, 0.9, 0.6)]


def build():
    material(CLAY, 0xA9AA94, 0.72, bevel=0)
    material(WET, 0x8A605E, 0.35, bevel=0)
    material(HORN, 0xDDD5C2, 0.4, bevel=0)
    arm = WORM.rig()
    m = Mesh(R)
    stations = [-19.0, -18.7, -18.2, -17.4] + [-16.5 + 0.8 * k for k in range(33)] + [10.2, 11.0, 11.6, 12.05, 12.3]
    WORM.skin(m, stations, MAW, CLAY, WET, WET, gum=2)

    # Fangs: the middle pair of the upper row is the longest. Each stands in
    # a swollen gum. (degrees from the top, length, thickness)
    upper = [(9, 3.5, 0.62), (25, 2.5, 0.52), (40, 2.2, 0.48), (56, 1.8, 0.42), (73, 1.4, 0.36)]
    lower = [(170, 2.0, 0.50), (154, 1.7, 0.44), (138, 1.5, 0.40), (121, 1.2, 0.34), (104, 1.0, 0.30)]
    m.bone = "spine_1"
    for row, inset in ((upper, 0.0), (lower, 0.12)):
        for turn, long, thick in row:
            for s in (-1, 1):
                a = math.radians(turn) * s
                back = WORM.corner * abs(sin(a)) ** 3
                root = Vector((5.05 * sin(a), -19.05 + inset + back, 4.0 + 2.7 * cos(a)))
                down = Vector((-0.22 * sin(a), 0, -1 if cos(a) > 0 else 1)).normalized()
                m.ball(root - down * 0.12, (thick * 1.6, thick * 1.3, thick * 1.0), WET, 10, 6)
                tip = [root - down * 0.3, root + down * long * 0.45 + Vector((0, -0.28 * thick * 2, 0)), root + down * long + Vector((0, 0.10 * long, 0))]
                m.tube([Vector(curve([(k, *p) for k, p in enumerate(tip)], t / 3)) for t in range(7)],
                       lambda t, r=thick: max(0.02, r * (1 - t) ** 0.6), HORN, sides=8)
    # Small teeth deeper in the throat.
    for i in range(12):
        a = (i + 0.5) * TAU / 12
        p = Vector((3.95 * sin(a), -14.6, 4.05 + 2.1 * cos(a)))
        q = Vector((2.7 * sin(a), -15.3, 4.05 + 1.4 * cos(a)))
        m.bone = WORM.bone(-14.6)
        m.tube([p, p.lerp(q, 0.5), q], lambda t: [0.26, 0.17, 0.02][round(t * 2)], HORN, sides=6)

    # Broken-off stubs along the flanks and a few on the back.
    def stub(turn, y, r, long, lean=0.45):
        m.xf = WORM.frame(math.radians(turn), y)
        m.bone = WORM.bone(y)
        back = m.xf.to_3x3().inverted() @ Vector((0, 1, 0))
        path = [Vector((0, 0, -0.4)), Vector((0, 0, long * 0.45)) + back * lean * long * 0.3, Vector((0, 0, long)) + back * lean * long]
        m.tube(path, lambda t: r * [1.75, 1.0, 0.86][round(t * 2)], CLAY, sides=9, caps=False)
        tip, out = path[-1], (path[-1] - path[-2]).normalized()
        side = out.orthogonal().normalized()
        up = out.cross(side)
        ring = lambda f, k: [m.v(tip + out * f + (side * cos(i * TAU / 9) + up * sin(i * TAU / 9)) * r * k) for i in range(9)]
        m.grid([ring(0, 0.86), ring(0.10 * r, 0.70), ring(-0.35 * r, 0.45), ring(-0.45 * r, 0.02)], WET, wrap=True, flip=(side.cross(up).dot(out) < 0))
        m.xf = Matrix()

    for turn, y, r, long in ((82, -11.5, 0.5, 0.9), (96, -7.6, 0.55, 1.1), (78, -4.0, 0.45, 0.8), (94, -0.6, 0.5, 1.0), (84, 3.0, 0.45, 0.9), (98, 6.2, 0.4, 0.9), (80, 9.4, 0.35, 0.7)):
        for s in (-1, 1):
            stub(s * turn, y + 0.6 * s, r, long)
    for turn, y, r, long in ((14, -12.8, 0.42, 0.6), (-22, -9.5, 0.45, 0.8), (30, -6.5, 0.42, 0.6), (-8, -3.4, 0.45, 0.7), (24, 0.8, 0.38, 0.5), (-26, 3.6, 0.38, 0.6)):
        stub(turn, y, r, long)
    # Craters behind the jaw.
    for turn, y, r in ((52, -13.6, 0.55), (66, -12.2, 0.42), (44, -11.6, 0.36), (70, -14.6, 0.38), (58, -10.2, 0.75)):
        for s in (-1, 1):
            m.xf = WORM.frame(math.radians(s * turn), y)
            m.bone = WORM.bone(y)
            m.lathe([(-0.3, r * 1.7), (r * 0.25, r * 1.2), (r * 0.38, r * 0.9), (r * 0.2, r * 0.65)], CLAY, axis="z", sides=11, caps=False, flow=1)
            m.lathe([(r * 0.2, r * 0.66), (-0.05, 0.0)], WET, axis="z", sides=11, caps=False, flow=1)
            m.xf = Matrix()

    ob = m.object(arm)
    bake([ob], 512, occlusion=2.5)

    straight = [((0, 0, 0), (0, 0, 0), (1, 1, 1))] * len(JOINTS)
    height = [curve(BODY, y)[0] for y in JOINTS]

    # Bunched up: where each joint goes, and how its rings swell.
    place_at = [-6.3, -3.4, -1.5, 0.3, 2.1, 3.9, 5.8, 7.6]
    width = [0.80, 0.95, 1.15, 1.32, 1.42, 1.40, 1.15, 0.95]
    tall = [0.95, 1.00, 1.15, 1.38, 1.55, 1.45, 1.20, 1.00]
    long = [0.80, 0.62, 0.52, 0.52, 0.52, 0.52, 0.52, 0.55]

    def bunched(phase):
        out = []
        for i, y in enumerate(JOINTS):
            breath = 1 + 0.03 * sin(phase * TAU - i * 0.5)
            out.append(((0, place_at[i] - y, height[i] * (tall[i] * breath - 1)), (0, 0, 0), (width[i] * breath, long[i], tall[i] * breath)))
        return out

    def hump(phase):
        """One wave runs from the neck to the tail; the length barely changes."""
        out = []
        for i, y in enumerate(JOINTS):
            w = max(0, cos((phase * 9.5 - 0.6 - i) / 2.2 * pi / 2)) ** 2 if abs(phase * 9.5 - 0.6 - i) < 2.2 else 0
            pull = 0.9 * sin(phase * TAU) * (1 - i / 9)
            tall_ = 1 + 0.30 * w
            out.append(((0, pull, height[i] * (tall_ - 1)), (0, 0, 0), (1 + 0.05 * w, 1 - 0.1 * w, tall_)))
        return out

    crawl(arm, "idle", [(k * 0.25, bunched(k / 8)) for k in range(9)])
    crawl(arm, "walk", [(k / 12, hump(k / 10)) for k in range(11)])
    crawl(arm, "prone", [(0, straight), (1 / 24, straight)])


MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "blockout", "covers": ["AGENTTYPE_MULTIWORM"], "rig": "own",
                      "inferred": ["belly", "throat beyond the first teeth"]})}
USES = ["worm_parts.py"]
