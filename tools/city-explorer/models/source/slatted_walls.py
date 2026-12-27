"""Roller shutters, window shutters and blinds that stand on a wall tile.

The wall keeps its own paint and these lie on both of its faces, so a wall that
breaks takes them along. x=0 is the middle of the wall, which is 3 thick. The room
lies toward +x, and the back is the same thing seen through the wall. That way a
half turn puts a door's handle on its other side. `u` runs along the wall from 0 to
24, to the right as the room sees it, and heights are in the map's 20 steps."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]

WALL = 1.5
TOP = 19.98  # The next storey starts at 20.


class Panel:
    def __init__(self, model):
        self.model, self.mesh = model, Mesh("panel")

    def ink(self, name, color, rough=0.5, metal=0.0, **more):
        full = f"{self.model}.{name}"
        if full not in PAINT:
            material(full, color, rough, metal, **{"bevel": 0, **more})
        return full

    def loft(self, a, b, mats, ends=None):
        """Join two outlines of (x, u, z), once for each face of the wall. mats is
        one material, or one for every side of the outline."""
        n = len(a)
        mats = [mats] * n if isinstance(mats, str) else mats
        for side in (1, -1):
            bm = bmesh.new()
            rows = [[bm.verts.new((side * x, u - 12, z(h))) for x, u, h in ring] for ring in (a, b)]
            faces = [bm.faces.new((rows[0][i], rows[0][(i + 1) % n], rows[1][(i + 1) % n], rows[1][i])) for i in range(n)]
            caps = [bm.faces.new(row) for row in rows]
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            ink = dict(zip(faces, mats)) | {f: ends or mats[0] for f in caps}
            ids = {v: self.mesh.v(v.co) for v in bm.verts}
            for f in bm.faces:
                self.mesh.f([ids[v] for v in f.verts], ink[f])
            bm.free()

    def run(self, profile, u, U, mats, ends=None):
        """Push an outline of (x, z) along the wall."""
        self.loft([(x, u, h) for x, h in profile], [(x, U, h) for x, h in profile], mats, ends)

    def block(self, out, u, U, h, H, mat, start=WALL - 0.1):
        self.run([(start, h), (out, h), (out, H), (start, H)], u, U, mat)

    def plate(self, outline, out, mat, start=WALL - 0.1):
        """A flat outline of (u, z) that stands `out` from the middle of the wall."""
        self.loft([(start, u, h) for u, h in outline], [(out, u, h) for u, h in outline], mat)

    def slat(self, u, U, h, H, out, slope, lip, tip=0.0):
        """One sloping slat. Its bright lip hangs over the slat below; tip lowers its far end."""
        shape = [(WALL, h), (out, h), (out, h + 0.36), (WALL + 0.1, H), (WALL, H)]
        self.loft([(x, u, v) for x, v in shape], [(x, U, v - tip) for x, v in shape], [slope, lip, slope, slope, slope])

    def done(self, sharp=40):
        ob = self.mesh.object()
        ob.data.set_sharp_from_angle(angle=math.radians(sharp))
        bake([ob], 512, occlusion=1.6, margin=4)


def spots(places, color, ragged=0.9):
    """Dirt or growth at (u, z, half width, half height), with a ragged edge."""
    def make(n, c, r):
        _, along, up = n.new("SeparateXYZ", {0: n.pos}).outputs
        rag = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.1, 3), 0.5), ragged * 2)
        mask = None
        for u, h, w, t in places:
            a = n.math("DIVIDE", n.math("SUBTRACT", along, u - 12.0), w)
            b = n.math("DIVIDE", n.math("SUBTRACT", up, z(h)), t * RISE)
            far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b)))
            one = n.math("SUBTRACT", 1.0, n.ramp(n.math("ADD", far, rag), 0.85, 1.1))
            mask = one if mask is None else n.math("MAXIMUM", mask, one)
        return n.mix(mask, c, rgb(color)), n.math("ADD", r, n.math("MULTIPLY", mask, 0.25)), None
    return make


def mottled(color, scale, low, high):
    def make(n, c, r):
        return n.mix(n.ramp(n.noise(scale, 3), low, high), c, rgb(color)), r, None
    return make


# ------------------------------------------------------------ roller shutters


def roller(name, bands, valley, ridged):
    """Broad steel slats with dark joints, open to the next tile on every side."""
    def build():
        p = Panel(name)
        bright = p.ink("crest.plate", 0xDCDFDC, 0.4, 0.25)
        plain = p.ink("slat.plate", 0xB0AEAE, 0.45, 0.25, vary=(0x9C9A9E, 0.8, 0.4))
        groove = p.ink("groove.plate", 0x74777A, 0.5, 0.25)
        dark = p.ink("joint.dark", valley, 0.7)
        low = 0.0
        for h, H, crest in bands:
            if h > low:
                p.block(WALL + 0.08, 0, 24, low, h, dark)
            if ridged:
                # A sharp bright ridge below, a groove, and a duller round one above.
                line = [(1.6, h), (2.2, h), (2.5, h + .3), (2.52, h + .75), (2.35, h + 1.2), (2.05, h + 1.6)]
                inks = [dark, bright, bright, bright, plain]
                if H - h > 2.6:
                    line += [(2.1, h + 2.0), (2.3, h + 2.45), (2.3, H - .6), (2.1, H - .2), (1.6, H)]
                    inks += [groove, plain, plain, plain, plain]
                else:
                    line += [(2.0, H)]
                    inks += [groove]
            else:
                # One round slat with its crest in the middle.
                steps = [(h, 1.6), (h, 1.95), ((h * 2 + crest) / 3, 2.25), (crest - .45, 2.48), (crest + .45, 2.48), ((H * 2 + crest) / 3, 2.25), (H, 1.95 if H < TOP else 2.2)]
                line = [(x, v) for v, x in steps] + ([(1.6, H)] if H < TOP else [])
                inks = [dark, groove, plain, bright, plain, groove] + ([plain] if H < TOP else [])
            line += [(WALL - .1, H), (WALL - .1, h)]
            p.run(line, 0, 24, inks + [plain] * (len(line) - len(inks)), plain)
            low = H
        p.done(50)
    return build


SHOP = [(2.1, 5.6, 0), (7.4, 10.9, 0), (12.7, 16.0, 0), (17.8, TOP, 0)]
TUBE = [(1.9, 5.6, 3.7), (7.1, 10.9, 9.2), (12.7, 15.9, 14.3), (17.9, TOP, 19.4)]


# ------------------------------------------------------------- window shutters


OLIVE = [(5, 16.6, 1.9, .5), (17.5, 17.4, 1.7, .5), (7, 14.6, 1.8, .5), (16, 14.5, 1.7, .5), (5.2, 11.9, 1.4, .5),
         (17.8, 12, 1.7, .6), (8, 10.3, 1.8, .4), (18, 9, 2.3, .6), (5.6, 8.9, 1.7, .4), (8.5, 5.9, 1.8, .4), (18.6, 6, 1.2, 1)]
MOSS = [(6, 18.3, 1.5, .5), (16, 17.6, 2.1, .4), (8.4, 13, 1.9, .7), (17.6, 12.7, 1.3, 1.5), (17, 10.5, .8, 1.1),
        (6, 10.6, .9, .6), (7, 8.8, 1.4, .6), (6, 4.4, 1.8, .5), (17, 4.2, .9, 1.4)]


def window(name, places, color):
    def build():
        p = Panel(name)
        dirt = spots(places, color)
        slope = p.ink("slat.paint", 0xB0AEA8, 0.6, custom=dirt)
        lip = p.ink("lip.paint", 0xD2CCC5, 0.55, custom=dirt)
        wood = p.ink("frame.paint", 0x3E281F, 0.6, vary=(0x301F19, 0.7, 0.6), custom=spots(places, color) if color != 0x56553A else None)
        sill = p.ink("sill.paint", 0x64533D, 0.6)
        for u, U in ((0, 2), (11.5, 12.5), (22, 24)):
            p.block(2.45, u, U, 3.9, 19.05, wood)
        p.block(2.45, 0, 24, 0, 3.9, wood)
        p.block(2.45, 0, 24, 19.05, 19.7, wood)
        p.block(2.5, 0, 24, 19.7, TOP, sill)
        for u, U in ((2, 11.5), (12.5, 22)):
            p.block(2.6, u, U, 3.9, 4.35, sill)
            for i in range(10):
                h = 4.35 + i * 1.47
                p.slat(u, U, h, h + 1.47, 2.25, slope, lip)
        p.done()
    return build


# ------------------------------------------------------- a door with a blind


def door():
    p = Panel("shop-door-blind")
    green = p.ink("frame.paint", 0x489A7D, 0.45, vary=(0x418D73, 0.6, 0.5))
    teal = p.ink("bead.paint", 0x04786A, 0.4)
    slope, lip = p.ink("slat.paint", 0xB4B3B0, 0.55), p.ink("lip.paint", 0xD2CECA, 0.5)
    rail = p.ink("rail.plate", 0x747878, 0.4, 0.3)
    kick = p.ink("kick.dark", 0x2A302B, 0.75, custom=mottled(0x453B3A, 1.4, 0.4, 0.56))
    grip = p.ink("handle.plate", 0x555C60, 0.35, 0.4)
    p.block(2.3, 0, 2.6, 0, TOP, green)
    p.block(2.3, 21.4, 24, 0, TOP, green)
    p.block(2.3, 2.6, 21.4, 0, 2.2, green)
    p.block(2.3, 2.6, 21.4, 19.5, TOP, green)
    # The dark panel at the foot, with its lower corners cut.
    p.block(1.75, 2.6, 21.4, 2.2, 8.9, teal)
    p.plate([(4.4, 2.6), (19.6, 2.6), (21, 4.4), (21, 8.8), (3, 8.8), (3, 4.4)], 1.95, kick)
    p.block(2.2, 2.6, 21.4, 8.8, 9.4, rail)
    for i in range(7):
        h = 9.4 + i * 1.443
        p.slat(2.6, 21.4, h, h + 1.443, 2.15, slope, lip)
    for side in (1, -1):
        at = lambda x, h: (side * x, 22.4 - 12, z(h))
        p.mesh.tube([at(2.2, 8), at(3.6, 8.3), at(3.9, 9), at(3.9, 14.4), at(3.6, 15.1), at(2.2, 15.4)], 0.5, grip, sides=8)
    for h in (7.4, 14.8):
        p.block(2.5, 21.6, 23.2, h, h + 1.2, grip)
    p.done()


# ------------------------------------------- a broken shutter in a ruined house

# For each pane, the slats from the bottom up: None for a whole one, or where the
# hole starts and how wide it is, in shares of the pane.
HOLES = (
    (None, (.30, .42), None, (.52, .30), None, None, (.12, .58), None, (.38, .24), (.60, .22), None, (.25, .45)),
    ((.10, .74), None, None, (.18, .66), None, (.44, .26), None, None, (.05, .50), None, (.35, .38), None),
)
# A few hang from one end.
SLIPS = {(0, 4): .5, (0, 9): -.45, (1, 2): .5, (1, 7): .55}


def broken():
    p = Panel("window-shutter-broken")
    frame = p.ink("frame.paint", 0x2C2B24, 0.7, custom=mottled(0x17101C, 1.0, 0.55, 0.7))
    olive = p.ink("post.paint", 0x4C4C28, 0.65, custom=mottled(0x504C44, 0.5, 0.5, 0.62))
    void = p.ink("void.dark", 0x120E14, 0.9)
    slope = p.ink("slat.paint", 0x9C9995, 0.6, vary=(0x625E5C, 1.0, 0.75))
    lip = p.ink("lip.paint", 0xCFCAC4, 0.55, vary=(0x7E8A7C, 1.0, 0.5))
    p.block(2.5, 0, 2, 0, TOP, olive)
    for u, U in ((2, 5.6), (13, 15.4), (22.6, 24)):
        p.block(2.35, u, U, 3.7, 19.2, frame)
    p.block(2.35, 2, 24, 0, 3.7, frame)
    p.block(2.35, 2, 24, 19.2, TOP, frame)
    for side, (u, U) in enumerate(((5.6, 13), (15.4, 22.6))):
        p.block(1.6, u, U, 3.7, 19.2, void)
        for i, hole in enumerate(HOLES[side]):
            tip = SLIPS.get((side, i), 0)
            h = 3.85 + i * 1.27 + max(0, tip)
            at, wide = hole or (1, 0)
            for a, b in ((u, u + (U - u) * at), (u + (U - u) * (at + wide), U)):
                if b - a > .1:
                    p.slat(a, b, h, h + 1.2, 2.2, slope, lip, tip)
    p.done()


GUESSES = ["back: the sprites show one side of the wall"]
MODELS = {
    "roller-shutter-steel": prop(roller("roller-shutter-steel", SHOP, 0x2B3231, True), ["12R42", "12R46"], GUESSES),
    "roller-shutter-tube": prop(roller("roller-shutter-tube", TUBE, 0x2A2C32, False), ["35R23"], GUESSES),
    "window-shutter-brown": prop(window("window-shutter-brown", OLIVE, 0x56553A), ["28R18", "28L23"], GUESSES),
    "window-shutter-mossy": prop(window("window-shutter-mossy", MOSS, 0x86A636), ["28L98"], GUESSES),
    "shop-door-blind": prop(door, ["12R38", "12R39"], GUESSES),
    "window-shutter-broken": prop(broken, ["58R35", "58L40"], [*GUESSES, "what lies behind the gaps between the slats"]),
}
