"""The Temple of Sirius' closed double doors: a spiked iron ring over both leaves, the
seam between them and the jambs. Each door covers two tiles and two storeys, and the
leaves part at the tile edge, so every wall sprite has a piece of its own that moves
or breaks with it. The wall keeps its red paint. The relief is shallow and lies on
the painted ring, because a door that moves shows only the paint.

A door is laid out on its wall: `along` from the corner of the map, 0 to 48, and
`up` in map steps, 0 to 40. x is the way out of the wall, with its face at 0."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]

FOOT = -0.3  # inside the wall, so no face shares its plane
LIP, RIDGE = 0.3, 0.6
BAND = (0.975, 1.045, 1.1)  # inner edge, ridge and outer edge, in shares of the ring
SPIKE = 9  # degrees from a spike's tip to its foot
# The ring's middle, its half width and half height, and each spike's direction and
# reach. The two walls show the same ring from two sides, drawn a little differently.
RINGS = {
    "left": ((24.7, 21.2), (12.1, 14.7), [
        (0, 1.46), (15, 1.48), (32, 1.42), (50, 1.34), (83, 1.21), (120, 1.3), (145, 1.36), (161, 1.43),
        (178, 1.3), (197, 1.45), (215, 1.42), (233, 1.32), (268, 1.16), (300, 1.31), (318, 1.29), (338, 1.3)]),
    "right": ((26.1, 21.5), (13.3, 14.8), [
        (0, 1.34), (17, 1.32), (37, 1.29), (54, 1.26), (88, 1.24), (121, 1.22), (141, 1.28), (160, 1.3),
        (177, 1.31), (197, 1.32), (217, 1.28), (236, 1.25), (264, 1.19), (298, 1.22), (321, 1.25), (340, 1.28)]),
}
JAMBS = {"left": ((0, 3.3), (46.9, 48)), "right": ((0, 3.6), (46.9, 48))}
SEAM = (24.8, 25.8)
TOP = 39.99  # the maps start the next storey at 40
IRON = {"left": (0x0E0A0A, 0x171110), "right": (0x121113, 0x1B191B)}
GAP = {"left": 0x120303, "right": 0x4E1213}


def ring(side):
    """Rows across the band, all the way round."""
    (along, up), (wide, high), spikes = RINGS[side]
    stops = {float(a): None for a in range(0, 360, 6)}
    for at, _ in spikes:
        for a in [a for a in stops if abs((a - at + 180) % 360 - 180) < SPIKE + 1]:
            del stops[a]
        stops.update({(at + d) % 360: None for d in (-SPIKE, 0, SPIKE)})
    inner, mid, outer = BAND
    rows = []
    for a in sorted(stops):
        reach, lip = outer, LIP
        for at, tip in spikes:
            if abs((a - at + 180) % 360 - 180) < 1e-6:
                reach, lip = tip, LIP / 2
        c, s = cos(math.radians(a)), sin(math.radians(a))
        rows.append([(x, along + wide * r * c, up + high * r * s) for x, r in
                     ((FOOT, inner), (LIP, inner), (RIDGE, mid), (lip, reach), (FOOT, reach))])
    return rows


def bar(lo, hi, rise):
    """A bar up the whole door, with chamfered long edges."""
    edge = min(0.35, (hi - lo) / 3)
    shape = [(FOOT, lo), (rise - edge / 2, lo), (rise, lo + edge), (rise, hi - edge), (rise - edge / 2, hi), (FOOT, hi)]
    return [[(x, a, up) for x, a in shape] for up in (0, TOP)]


def piece(name, side, leaf, storey):
    def build():
        iron = material(f"{name}.iron.dark", IRON[side][0], 0.62, vary=(IRON[side][1], 0.9, 0.6), bevel=0.06).name
        gap = material(f"{name}.seam.dark", GAP[side], 0.7, bevel=0).name
        # `along` runs to the right on one wall and to the left on the other.
        hand = -1 if side == "left" else 1
        m = Mesh("door")
        for rows, mat, closed in [(ring(side), iron, True), (bar(*SEAM, 0.2), gap, False)] + [(bar(*j, 0.5), iron, False) for j in JAMBS[side]]:
            bm = bmesh.new()
            points = [[bm.verts.new((x, hand * a, z(up))) for x, a, up in row] for row in rows]
            for one, two in zip(points, points[1:] + points[:1] if closed else points[1:]):
                for i in range(len(one)):
                    j = (i + 1) % len(one)
                    bm.faces.new((one[i], one[j], two[j], two[i]))
            if not closed:
                bm.faces.new(points[0])
                bm.faces.new(points[-1])
            # Cut at the seam and the floor line, and close the cuts.
            for at, way in (((0, hand * 24 * leaf, 0), (0, -hand, 0)), ((0, hand * 24 * (leaf + 1), 0), (0, hand, 0)),
                            ((0, 0, z(20 * storey)), (0, 0, -1)), ((0, 0, z(20 * storey + 20)), (0, 0, 1))):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=at, plane_no=way, clear_outer=True)
                rim = [e for e in bm.edges if e.is_boundary]
                if rim:
                    bmesh.ops.holes_fill(bm, edges=rim, sides=0)
            if bm.faces:
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                m.bm(bm, mat, smooth=False)
        # Painted where it stands on the door, so the grain runs on across the joins.
        door = m.object()
        bake([door], 128, occlusion=1.2, margin=3)
        door.data.transform(Matrix.Translation((0, 24 * leaf if side == "left" else -24 * (leaf + 1), -z(20 * storey))))
    return build


GUESSES = ["depth of the ring and jambs: the sprites are flat", "sides away from the camera"]
SPRITES = {"left": ("36L", 56), "right": ("36R", 55)}
MODELS = {}
for side, (sheet, first) in SPRITES.items():
    for n, part in enumerate(("near-lower", "far-lower", "near-upper", "far-upper")):
        name = f"wall-door-{side}-{part}"
        MODELS[name] = prop(piece(name, side, n % 2, n // 2), [f"{sheet}{first + n}"], GUESSES)
