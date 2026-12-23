"""Tanks, jars, gas bottles, capsules, coils, pumps and pipe lengths."""

from functools import partial

from machine_prop_parts import *

USES = ["machine_prop_parts.py"]


def turned(m, profile, mat, at=(0, 0, 0), sides=12, axis="z", **more):
    """Turn [(radius, height, material?), ...]; the end that stands on something stays open."""
    m.lathe([(h, r, *rest) for r, h, *rest in profile], mat, axis=axis, at=at, sides=sides, caps=False, flow=1, **more)


def ring_of(n, r, start=0.0):
    return [(r * cos(start + i * TAU / n), r * sin(start + i * TAU / n)) for i in range(n)]


def specimen_tank():
    p = "specimen-tank"
    M = surfaces(p, shell=("enamel", 0xC7CBC7), seam=("black", 0x2A2C2E), lid=("enamel", 0x9EA69E), fluid=("lens", 0xC8AC90),
                 panel=("black", 0x17181A), one=("light", 0x6AB0E8, 0.7), two=("light", 0xE89A48, 0.7), three=("light", 0x5AC0A0, 0.7))
    m = Mesh(p)
    turned(m, [(8.8, 0), (8.8, 2.5, M.seam), (7.8, 2.9, M.seam), (7.8, 4.3), (8.8, 4.9), (8.8, 9.6), (6.2, 11.3)], M.shell, sides=16)
    turned(m, [(6.2, 11.2), (6.2, 24.4)], M.fluid, sides=16)
    turned(m, [(6.2, 24.1), (8, 24.8), (8, 27.9), (7.2, 29.1), (5.7, 29.1, M.lid), (5.4, 28.8, M.lid), (0, 28.8)], M.shell, sides=16)
    # The panel wraps a third of the foot, on the flats of the turned shell.
    for i in range(-2, 2):
        with on(m, "front", 0):
            m.xf = m.xf @ Matrix.Rotation((i + 0.5) * TAU / 16, 4, "Y") @ Matrix.Translation((0, 0, 8.8 * cos(pi / 16)))
            patch(m, -1.72, 5.4, 1.72, 9.1, 0.1, M.panel)
            buttons(m, -1.5, 5.8, 1.5, 8.7, ["ab" if i % 2 else "ca", "ca" if i % 2 else "bb"], {"a": M.one, "b": M.two, "c": M.three}, 0.18)
    done(m)


def specimen_jar():
    p = "specimen-jar"
    M = surfaces(p, box=("enamel", 0xD7D7DB), base=("steel", 0x86863C), jar=("lens", 0x8A9E24), panel=("black", 0x17181A),
                 one=("light", 0xC8301A, 0.7), two=("light", 0x4AA0E8, 0.7), white=("light", 0xE0E0E0, 0.6))
    m = Mesh(p)
    m.box((-5.6, -5.6, 0), (5.6, 5.6, 11.4), M.box, 0.5)
    turned(m, [(4.3, 11.3), (4.3, 12), (3.6, 12.5)], M.box, sides=14)
    turned(m, [(3.7, 12.2, M.base), (3.8, 13), (3.8, 21.2), (3.4, 22.9), (2.4, 23.8), (0, 24.1)], M.jar, sides=14)
    with on(m, "front", 5.6):
        plate(m, -3.6, 1.6, 2.6, 9.8, 0.2, M.panel)
        buttons(m, -3.2, 2, 2.2, 9.4, ["aba", "www", "bab", "aaa"], {"a": M.one, "b": M.two, "w": M.white}, 0.28)
    done(m)


def capsule(p, boxed):
    """A lit capsule between the floor plate and the canopy of an open frame."""
    M = surfaces(p, frame=("enamel", 0x55695D), back=("enamel", 0x495D55), canopy=("enamel", 0x616161), clamp=("steel", 0x4A4C4C),
                 collar=("enamel", 0x305D92), fluid=("lens", 0xC37528),
                 **(dict(red=("plastic", 0x7E2020), amber=("plastic", 0x8A7E45), green=("plastic", 0x18A828)) if boxed else {}))
    m = Mesh(p)
    block(m, (-5.8, -7.6, 0), (5.8, 8, 2.3), M.frame)
    block(m, (-4.8, -6.2, 2.2), (4.8, 7.2, 3.6), M.frame)
    block(m, (-5.8, 6.6, 2.2), (5.8, 8.2, 26.8), M.back)
    m.prism([(8.4, 26.8), (-7.6, 26.8), (-8.2, 27.6), (-7.8, 28.6), (8.4, 29.2)], -6.2, 6.2, M.canopy, bevel=0.2)
    turned(m, [(3.1, 3.5), (3.7, 4.6), (3.7, 13.7, M.clamp), (4.1, 13.9, M.clamp), (4.1, 15, M.clamp), (3.7, 15.2), (3.7, 23.2, M.collar),
               (4.4, 23.8, M.collar), (4.4, 25.5, M.collar), (3.9, 26.9)], M.fluid, at=(0, -3 if boxed else -0.8, 0), sides=12)
    for s in (-1, 1):
        if not boxed:
            lo, hi = sorted((s * 3.6, s * 5.6))
            block(m, (lo, 5.4, 13.8), (hi, 6.7, 15), M.clamp, under=True)
            continue
        lo, hi = sorted((s * 4.6, s * 5.8))
        block(m, (lo, -6.8, 2.2), (hi, 6.7, 26.9), M.frame)
        with on(m, "left" if s > 0 else "right", 5.8):
            for mat, y0, y1 in ((M.red, 3.6, 9), (M.amber, 9.6, 16.4), (M.green, 17, 25.8)):
                patch(m, -6.2, y0, 6.2, y1, 0.1, mat)
    done(m)


def gas_bottles():
    p = "gas-bottles"
    M = surfaces(p, bottle=("enamel", 0x8A5D20), tip=("chrome", 0xCFB345), strap=("steel", 0x8A9AA2), valve=("enamel", 0xCB1C0C))
    m = Mesh(p)
    turned(m, [(4.8, 0), (4.8, 3.3), (4.2, 3.8), (0, 3.8)], M.strap, sides=10)
    for x, y in ring_of(3, 2.5, pi / 2):
        turned(m, [(2.2, 3.6), (2.2, 13.7, M.tip), (1.6, 15.1, M.tip), (0, 15.6)], M.bottle, at=(x, y, 0), sides=8)
        m.tube([(x, y, 15.2), (x, y, 18)], 0.2, M.strap, sides=4, caps=False)
    turned(m, [(1.5, 10.4), (4.8, 10.4), (4.8, 11.9), (1.5, 11.9)], M.strap, sides=10)
    for x, y in ring_of(3, 4.3, -pi / 2):
        turned(m, [(1.1, 0), (1.1, 3.9), (0.6, 4.6), (0.6, 9.5), (0, 9.7)], M.valve, at=(x, y, 0), sides=6)
    done(m, size=256)


def loose_bottle():
    p = "loose-gas-bottle"
    M = surfaces(p, bottle=("enamel", 0x8A5D20), tip=("chrome", 0xCFB345))
    m = Mesh(p)
    turned(m, [(2.1, 0), (2.1, 10.5, M.tip), (1.6, 11.9, M.tip), (0.7, 12.4, M.tip), (0, 12.4)], M.bottle, sides=12)
    done(m, size=256)


def loose_tip():
    p = "loose-bottle-tip"
    M = surfaces(p, tip=("chrome", 0xCFB345), pin=("enamel", 0xD09048))
    m = Mesh(p)
    m.ball((0, 0, 3.4), 3.4, M.tip, sides=12, rings=8)
    m.tube([(3, 0, 4), (8.6, 0, 4)], 0.42, M.pin, sides=6)
    done(m, size=256)


def ribbed_canister():
    p = "blue-ribbed-canister"
    M = surfaces(p, body=("plastic", 0x3A92E8), rib=("plastic", 0x6EBAF8), cap=("steel", 0x59829A))
    m = Mesh(p)
    rows = [(3.6, 0), (4.6, 0.7)]
    for z in (2.6, 6.4, 10.1, 13.9):
        rows += [(4.4, z - 1, M.rib), (5.1, z, M.rib), (5.1, z + 1.1, M.rib), (4.4, z + 2.1)]
    turned(m, rows + [(4.2, 16.5), (2.4, 17.5, M.cap), (2, 17.5, M.cap), (2, 18.9, M.cap), (0, 18.9)], M.body, sides=14)
    m.tube([(-2.2, 0, 17.4), (-2.2, 0, 19.9), (2.2, 0, 19.9), (2.2, 0, 17.4)], 0.38, M.cap, sides=6)
    done(m, size=256)


def beaded_coil():
    p = "beaded-coil"
    M = surfaces(p, core=("plastic", 0x3C7EDC), rod=("steel", 0x59829A), post=("steel", 0x416CA0), collar=("steel", 0x9A6848), bead=("plastic", 0xC82A20))
    m = Mesh(p)
    turned(m, [(4.4, 0), (4.4, 1), (3.2, 3.3), (1.8, 4.9), (2.4, 8.2), (2.4, 15.7), (1.5, 18.6), (0.5, 20.3)], M.core, sides=12)
    m.tube([(0, 0, 20), (0, 0, 24.6)], 0.5, M.rod, sides=5, caps=False)
    turned(m, [(2, 5.2), (5.6, 5.2), (5.8, 6.2), (5.6, 7), (2, 7)], M.collar, sides=12)
    turned(m, [(2.2, 10.8), (3.9, 10.8), (3.9, 12.2), (2.2, 12.2)], M.collar, sides=12)
    for x, y in ring_of(4, 6.4):
        m.tube([(x, y, 4.2), (x, y, 27.6)], 0.7, M.post, sides=5)
        m.tube([(x, y, 27.1), (0, 0, 24.8)], 0.4, M.rod, sides=4, caps=False)
        m.tube([(x, y, 6.2), (x * 0.85, y * 0.85, 6.2)], 0.5, M.collar, sides=4, caps=False)
        for z in (13.4, 20.6, 27.8):
            m.ball((x, y, z), 1.25, M.bead, sides=6, rings=4)
    m.ball((0, 0, 24.8), 1.25, M.bead, sides=6, rings=4)
    done(m)


def drum_pump(p, cooler, fin):
    """A white drum behind a round lens, in a gray cradle, with a finned cooler."""
    M = surfaces(p, shell=("enamel", 0xE4E4E4), lens=("plastic", 0xDCDCDC), cradle=("steel", 0x85857C), neck=("steel", 0xA2AEAE),
                 cooler=("enamel", cooler), fin=("enamel", fin))
    m = Mesh(p)
    m.box((-7, -7.4, 1.3), (7, 0.8, 15.7), M.shell, 1.6)
    with on(m, "front", 7.3, up=8.5):
        turned(m, [(5.6, 0), (5.4, 0.8), (4.6, 0.9, M.lens), (3.4, 1.7, M.lens), (0, 2.1)], M.shell, sides=14)
    block(m, (-7.8, 0.4, 2.6), (7.8, 2.6, 16.7), M.cradle, under=True)
    for s in (-1, 1):
        lo, hi = sorted((s * 5.6, s * 8.2))
        m.prism([(3.4, 0), (-0.8, 0), (0.4, 3.9), (2.6, 3.9)], lo, hi, M.cradle, bevel=0)
    block(m, (-6, 2.5, 2.9), (6, 4.9, 14.7), M.neck, under=True)
    block(m, (-5.6, 4.8, 2.3), (5.6, 8, 13.7), M.cooler, under=True)
    with on(m, "back", 8):
        for i in range(4):
            plate(m, -5, 3.4 + i * 2.53, 5, 4.6 + i * 2.53, 0.7, M.fin)
    done(m)


def pipe_length():
    """Fills its tile from end to end, so lengths in a row join."""
    p = "insulated-pipe-length"
    M = surfaces(p, skin=("plastic", 0x38AA9A), cut=("black", 0x201A14), wire=("rubber", 0x6A5C5C), core=("rubber", 0x514941), post=("steel", 0x55695D))
    m = Mesh(p)
    m.lathe([(-12, 6.3), (12, 6.3)], M.skin, axis="y", at=(0, 0, 13.4), sides=18, caps=False)
    for side in ("front", "back"):
        with on(m, side, 0, up=13.4):
            turned(m, [(6.3, 12), (5.6, 12, M.cut), (5.6, 11.4, M.cut), (0, 11.4)], M.skin, sides=18)
            for i, (x, y) in enumerate(((0, 0), (-2.9, 1.5), (2.8, 1.9), (-2.1, -2.7), (2.5, -2.3), (0.2, 3.7))):
                turned(m, [(1.5, 11.3), (1.4, 11.8), (0, 11.8)], M.wire if i % 2 else M.core, at=(x, y, 0), sides=7)
    block(m, (-0.6, -0.6, 0), (0.6, 0.6, 7.4), M.post)
    done(m)


def pipe_post(p, foot):
    M = surfaces(p, post=("steel", 0x55695D), **({"foot": ("steel", 0x8A9AA2)} if foot else {}))
    m = Mesh(p)
    # Posts stack. The one with a foot starts on the floor slab and the others at
    # the bottom of their level, so each ends where the next begins.
    block(m, (-0.7, -0.7, 0), (0.7, 0.7, 29.38 if foot else LEVEL - 0.02), M.post)
    if foot:
        turned(m, [(2.8, 0), (2.8, 0.7), (0.9, 1.3)], M.foot, sides=10)
    done(m, size=256)


def seamed_lid():
    p = "seamed-lid"
    M = surfaces(p, lid=("enamel", 0x0C3C28), seam=("steel", 0xD7D7DB))
    m = Mesh(p)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    rows = [[m.v((x * r, y * r, z)) for x, y in corners] for r, z in ((6.4, 0), (6.2, 4.9), (0.4, 8.2))]
    m.grid(rows, M.lid, wrap=True, smooth=False)
    for x, y in corners:
        m.tube([(x * 6.4, y * 6.4, 0.3), (x * 6.2, y * 6.2, 5.1), (x * 0.3, y * 0.3, 8.3)], 0.35, M.seam, sides=5)
    m.tube([(0, 0, 7.8), (0, 0, 13.7)], 0.5, M.seam, sides=6)
    done(m, size=256)


MODELS = {
    "specimen-tank": (specimen_tank, prop(["03F160"], "back")),
    "specimen-jar": (specimen_jar, prop(["03F161"], "back and far side")),
    "lit-capsule": (partial(capsule, "lit-capsule", False), prop(["03F154", "03F155"], "back")),
    "lit-capsule-boxed": (partial(capsule, "lit-capsule-boxed", True), prop(["26F32"], "back and far side")),
    "gas-bottles": (gas_bottles, prop(["02F88", "02F89"], "none")),
    "loose-gas-bottle": (loose_bottle, prop(["02F90"], "none")),
    "loose-bottle-tip": (loose_tip, prop(["02F91"], "none")),
    "blue-ribbed-canister": (ribbed_canister, prop(["04F86"], "back")),
    "beaded-coil": (beaded_coil, prop(["05F46", "50F52"], "none")),
    "drum-pump": (partial(drum_pump, "drum-pump", 0x59829A, 0x2C828E), prop(["02F84", "18F236"], "underside")),
    "drum-pump-blue": (partial(drum_pump, "drum-pump-blue", 0x456FCF, 0x344171), prop(["02F82", "02F83", "02F85"], "underside")),
    "insulated-pipe-length": (pipe_length, prop(["20F188", "20F189"], "far end")),
    "pipe-post": (partial(pipe_post, "pipe-post", False), prop(["20F191"], "none")),
    "pipe-post-footed": (partial(pipe_post, "pipe-post-footed", True), prop(["20F190"], "none")),
    "seamed-lid": (seamed_lid, prop(["20F199"], "far side")),
}
