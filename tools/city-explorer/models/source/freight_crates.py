"""Blue steel freight crates with a sunk lid and a lifting boss, in the eight
sizes the maps use. Port stacks two crates in one tile and holds 1,394 tiles of
them, so every face earns its place: 90 triangles for one crate, 122 for two.

The origin is the middle of the crate on its floor. The narrow spaceport crates
stand against one side of their tile; their place on the map says where."""

from kit import *

SOFT = 0.45  # chamfer along the top
OUT = 0.24  # how far the steel frames stand off a side
RISE = 1.633  # one old map height in tile units


class Shell(Mesh):
    """Flat faces that share corners. `out` is any direction the face looks."""

    def __init__(self, name):
        super().__init__(name)
        self.known = {}

    def face(self, points, out, mat):
        points = [Vector(p) for p in points]
        normal = sum((a.cross(b) for a, b in zip(points, points[1:] + points[:1])), Vector())
        if normal.dot(Vector(out)) < 0:
            points.reverse()
        ids = []
        for p in points:
            key = tuple(round(c, 4) for c in self.xf @ p)
            if key not in self.known:
                self.known[key] = self.v(p)
            ids.append(self.known[key])
        self.f(ids, mat, False)

    def band(self, a, b, mat, inward=False):
        """Faces between two level rings around the origin."""
        for i in range(len(a)):
            j = (i + 1) % len(a)
            quad = [Vector(p) for p in (a[i], a[j], b[j], b[i])]
            out = sum(quad, Vector()) / 4
            out.z = 0
            self.face(quad, -out if inward else out, mat)


def crate(p, tiers, wide, deep, colors):
    body, lid, lip, trim, boss = colors
    enamel = dict(rough=0.42, metal=0.1, bevel=0.3)
    material(f"{p}.side.paint", body, **enamel)
    material(f"{p}.lid.paint", lid, **enamel)
    material(f"{p}.lip.paint", lip, **enamel)
    material(f"{p}.frame.trim", trim, 0.42, 0.3, bevel=0.12)
    material(f"{p}.boss.dark", boss, 0.6, 0.3, bevel=0.15)
    m = Shell("crate")
    top = sum(tiers)
    shoulder = top - SOFT
    for turn, half, reach in ((0, wide, deep), (90, deep, wide), (180, wide, deep), (270, deep, wide)):
        m.xf = Matrix.Rotation(math.radians(turn), 4, "Z")
        front = (0, -1, 0)
        m.face([(-half, -reach, 0), (half, -reach, 0), (half, -reach, shoulder), (-half, -reach, shoulder)], front, f"{p}.side.paint")

        # Four steel bars slope in to each panel and meet in mitres.
        z = 0
        for h in tiers:
            x, a, b = half - 1.5, z + 0.98, z + h - 2.2
            outer = [(u, -reach - OUT, v) for u, v in ((-x, a), (x, a), (x, b), (-x, b))]
            inner = [(u, -reach - 0.02, v) for u, v in ((1 - x, a + 1), (x - 1, a + 1), (x - 1, b - 1), (1 - x, b - 1))]
            for i in range(4):
                j = (i + 1) % 4
                m.face([outer[i], outer[j], inner[j], inner[i]], front, f"{p}.frame.trim")
            z += h
    m.xf = Matrix()

    def ring(i, z):
        return [(x * (wide - i), y * (deep - i), z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(ring(0, 0), (0, 0, -1), f"{p}.side.paint")
    m.band(ring(0, shoulder), ring(SOFT, top), f"{p}.lip.paint")
    # A raised lip runs round the sunk lid.
    for a, b in zip(ring(SOFT, top), ring(SOFT, top)[1:] + ring(SOFT, top)[:1]):
        inner = [(math.copysign(wide - 1.5, x), math.copysign(deep - 1.5, y), z) for x, y, z in (b, a)]
        m.face([a, b, *inner], (0, 0, 1), f"{p}.lip.paint")
    m.band(ring(1.5, top), ring(1.9, top - 0.8), f"{p}.lid.paint", inward=True)
    m.face(ring(1.9, top - 0.8), (0, 0, 1), f"{p}.lid.paint")

    def disc(r, z):
        return [(r * cos(i * TAU / 8), r * sin(i * TAU / 8), z) for i in range(8)]
    m.band(disc(2.6, top - 0.8), disc(2.1, top - 0.16), f"{p}.boss.dark")
    m.face(disc(2.1, top - 0.16), (0, 0, 1), f"{p}.boss.dark")
    bake([m.object()], 512, occlusion=3)


PORT = (0x4D8ADB, 0x456DCF, 0x82CBFF, 0xAAAAAA, 0x414141)
SPACEPORT = (0x456DCF, 0x456DCF, 0x8AAEDB, 0x98809A, 0x49384D)


def entry(name, tag, tiers, colors, deep=11.6):
    return name, (lambda: crate(name, [h * RISE for h in tiers], 11.6, deep, colors),
                  dict(kind="prop", space="ground", status="pilot", covers=[tag],
                       inferred=["left and rear sides", "underside"]))


MODELS = dict([
    entry("port-crate-low", "08F136", [5], PORT),
    entry("port-crate-tall", "08F137", [10], PORT),
    entry("port-crate-stack-low", "08F11", [10, 4.5], PORT),
    entry("port-crate-stack-tall", "08F12", [10, 9.5], PORT),
    entry("spaceport-crate-narrow-low", "10F191", [4.5], SPACEPORT, 6.6),
    entry("spaceport-crate-narrow-tall", "10F193", [9.5], SPACEPORT, 6.6),
    entry("spaceport-crate-low", "10F194", [4.5], SPACEPORT),
    entry("spaceport-crate-tall", "10F195", [10.5], SPACEPORT),
])
