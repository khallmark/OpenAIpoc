"""MiniLauncher missiles. Plates W23 to W25: one tail with four folding fins, three heads.

Authored nose up, as held, in W23 pixels from the tail end. The side views of
W24 and W25 are drawn smaller; matching their fins to W23 gives their length.
The fins are folded, as in the held sprites and the side views."""

from kit import *

U = 3.9 / 712  # the AG missile is 712 pixels long
GRIP = 330  # where the tail meets the head, the same on all three


def fin(c):
    """Drilled blade between two lugs, on the +X side of the tail."""
    m = Mesh("fin_0")
    m.xf = Matrix.Translation((0, 0, -GRIP * U)) @ Matrix.Scale(U, 4)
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
    m.bm(bm, c, smooth=False)
    for s in (-1, 1):
        lo, hi = sorted((s * 7, s * 20))
        m.prism([(40, 37), (118, 37), (129, 49), (129, 77), (118, 89), (40, 89)], lo, hi, c, axis="y", bevel=0)
    m.lathe([(-25, 9), (25, 9)], c, axis="y", at=(108, 0, 63), sides=6)
    return m.object()


def missile(p, head, extra=None):
    def make():
        c = f"{p}.clay"
        material(c, 0xB8B4AA, 0.75, bevel=0.02)
        m = Mesh("body")
        m.xf = Matrix.Translation((0, 0, -GRIP * U)) @ Matrix.Scale(U, 4)
        m.lathe([(0, 58), (6, 64), (6, 64), head[0], *head[1:]], c, axis="z", sides=20)
        if extra:
            extra(m, c)
        body = m.object()
        blade = fin(c)
        blade.matrix_world = Matrix.Rotation(TAU / 8, 4, "Z")
        fins = [blade] + [place(blade, f"fin_{i}", turn=45 + 90 * i) for i in (1, 2, 3)]
        bake([body, *fins], 512, occlusion=0.5)
        socket("grip", (0, 0, 0), body, aim=(0, -1, 0))
    return make


def nut(z0, z1, r):
    return lambda m, c: m.lathe([(z0, r), (z1 - 4, r), (z1, r - 4)], c, axis="z", sides=6)


def canards(m, c):
    """HE only: four wedge fins ahead and four strakes between them."""
    base = m.xf.copy()
    for i in range(4):
        m.xf = base @ Matrix.Rotation(i * TAU / 4, 4, "Z")
        corner = {(0, 0): (100, 593), (1, 0): (143, 603), (1, 1): (161, 749), (0, 1): (66, 796)}

        def wedge(v):
            r, z = corner[(round(v.x), round(v.z))]
            return (r, v.y * lerp(17, 11, (r - 66) / 95), z)

        m.box((0, -1, 0), (1, 1, 1), c, 2.5, wedge)
        m.xf = base @ Matrix.Rotation((i + 0.5) * TAU / 4, 4, "Z")
        m.box((100, -14, 417), (134, 14, 603), c, 3, lambda v: (v.x, v.y, v.z + (0 if v.x < 120 else 14 if v.z < 500 else -22)))
    m.xf = base


AG = [(332, 64), (332, 64), (350, 89), (365, 99), (380, 90), (380, 90), (427, 96), (474, 90), (474, 90), (490, 101), (505, 89), (505, 89), (662, 44), (662, 44), (690, 44), (695, 39)]
HE = [(358, 64), (358, 64), (358, 85), (358, 85), (409, 85), (409, 85), (409, 116), (414, 121), (414, 121), (735, 121), (743, 113), (743, 113), (743, 83), (743, 83), (800, 73), (850, 58), (884, 34), (902, 0)]
IN = [(370, 64), (370, 64), (384, 98), (399, 120), (419, 130), (524, 133), (629, 130), (664, 114), (692, 89), (692, 89), (741, 86), (772, 75), (793, 58), (803, 34)]


def entry(p, kind, head, extra, guess):
    return missile(p, head, extra), {
        "kind": "item", "space": "ground", "status": "blockout", "covers": [f"AEQUIPMENTTYPE_MINILAUNCHER_{kind}_MISSILE"],
        "inferred": ["tail end face", *guess],
    }


MODELS = {
    f"minilauncher-{kind.lower()}-missile": entry(f"minilauncher-{kind.lower()}-missile", kind, head, extra, guess)
    for kind, head, extra, guess in (("AG", AG, nut(690, 712, 21), []), ("HE", HE, canards, []), ("IN", IN, nut(775, 819, 25), []))
}
