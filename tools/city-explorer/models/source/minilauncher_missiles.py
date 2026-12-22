"""MiniLauncher missiles. Plates W23 to W25: one tail with four folding fins, three heads.

Authored nose up, as held, in W23 pixels from the tail end. The side views of
W24 and W25 are drawn smaller; matching their fins to W23 gives their length.
The fins are folded, as in the held sprites and the side views."""

from item_parts import *

USES = ["item_parts.py"]

U = 3.9 / 712  # the AG missile is 712 pixels long
GRIP = 330  # where the tail meets the head, the same on all three


def fin(look):
    """Drilled blade between two lugs, on the +X side of the tail."""
    m = begin("fin_0", U, (0, 0, GRIP))
    r0, r1, t, hole = 67, 131, 6, 16
    mid = (r0 + r1) / 2
    bm = bmesh.new()
    made = {}

    def at(r, s, z):
        k = (round(r, 3), s, round(z, 3))
        if k not in made:
            made[k] = bm.verts.new((r, s * t, z))
        return made[k]

    def face(points):
        for s in (-1, 1):
            bm.faces.new([at(r, s, z) for r, z in points])

    def edge(a, b):
        bm.faces.new([at(a[0], -1, a[1]), at(b[0], -1, b[1]), at(b[0], 1, b[1]), at(a[0], 1, a[1])])

    cells = [(84, 156, 120), (156, 228, 192), (228, 300, 264)]
    for lo, hi, z in cells:
        rim = [(r1, z), (r1, hi), (mid, hi), (r0, hi), (r0, z), (r0, lo), (mid, lo), (r1, lo)]
        bore = [(mid + hole * cos(i * TAU / 8), z + hole * sin(i * TAU / 8)) for i in range(8)]
        for i in range(8):
            j = (i + 1) % 8
            face([rim[i], rim[j], bore[j], bore[i]])
            edge(bore[i], bore[j])
        for i in (0, 7, 3, 4):
            edge(rim[i], rim[(i + 1) % 8])
    root = [(r1, 84), (mid, 84), (r0, 84), (r0, 42), (r1, 42)]
    tip = [(r0, 300), (mid, 300), (r1, 300), (r1 - 4, 320), (mid + 14, 336), (mid - 14, 336), (r0 + 4, 320)]
    for shape, seam in ((root, 2), (tip, 2)):
        face(shape)
        for i in range(seam, len(shape)):
            edge(shape[i], shape[(i + 1) % len(shape)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m.bm(bm, look.steel, smooth=False)
    for s in (-1, 1):
        lo, hi = sorted((s * 7, s * 20))
        m.prism([(40, 37), (118, 37), (129, 49), (129, 77), (118, 89), (40, 89)], lo, hi, look.black, axis="y", bevel=0)
    m.lathe([(-25, 9), (25, 9)], look.chrome, axis="y", at=(108, 0, 63), sides=6)
    return m.object()


def missile(p, tail, head, extra):
    def make():
        look = Look(p)
        m = begin("body", U, (0, 0, GRIP))
        skin = [(z, r, *(getattr(look, c) for c in paint)) for z, r, *paint in [(0, 58), (6, 64), (6, 64), head[0], *head[1:]]]
        m.lathe(skin, getattr(look, tail), axis="z", sides=20)
        extra(m, look)
        body = m.object()
        blade = fin(look)
        blade.matrix_world = Matrix.Rotation(TAU / 8, 4, "Z")
        done([body, blade] + [place(blade, f"fin_{i}", turn=45 + 90 * i) for i in (1, 2, 3)])
    return make


def nut(z0, z1, r):
    return lambda m, look: m.lathe([(z0, r), (z1 - 4, r), (z1, r - 4)], look.chrome, axis="z", sides=6)


def canards(m, look):
    """HE only: four wedge fins ahead and four strakes between them."""
    for i in range(4):
        corner = {(0, 0): (100, 593), (1, 0): (143, 603), (1, 1): (161, 749), (0, 1): (66, 796)}

        def wedge(v):
            r, z = corner[(round(v.x), round(v.z))]
            return (r, v.y * lerp(17, 11, (r - 66) / 95), z)

        with moved(m, (90 * i, "Z")):
            m.box((0, -1, 0), (1, 1, 1), look.steel, 2.5, wedge)
        with moved(m, (90 * i + 45, "Z")):
            m.box((100, -14, 417), (134, 14, 603), look.steel, 3, lambda v: (v.x, v.y, v.z + (0 if v.x < 120 else 14 if v.z < 500 else -22)))


# (height, radius, colour from here up when it changes)
AG = [(332, 64), (332, 64), (350, 89), (365, 99), (380, 90), (380, 90, "red"), (427, 96, "red"), (474, 90, "red"), (474, 90), (490, 101), (505, 89), (505, 89), (662, 44), (662, 44), (690, 44), (695, 39)]
HE = [(358, 64), (358, 64), (358, 85), (358, 85), (409, 85), (409, 85), (409, 116), (414, 121), (414, 121), (735, 121), (743, 113), (743, 113), (743, 83, "red"), (743, 83, "red"), (800, 73, "red"), (850, 58, "red"), (884, 34, "red"), (902, 0, "red")]
IN = [(370, 64), (370, 64), (384, 98), (399, 120), (419, 130), (524, 133), (629, 130), (664, 114), (692, 89), (692, 89), (741, 86), (772, 75), (793, 58), (803, 34)]

MODELS = {
    f"minilauncher-{kind.lower()}-missile": entry(missile(f"minilauncher-{kind.lower()}-missile", tail, head, extra), f"MINILAUNCHER_{kind}_MISSILE", "tail end face")
    for kind, tail, head, extra in (("AG", "bottle", AG, nut(690, 712, 21)), ("HE", "gunmetal", HE, canards), ("IN", "orange", IN, nut(775, 819, 25)))
}
