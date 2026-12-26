"""Cut sections of the Gate towers. The three storeys share an axis at the
back corner of this tile. Turn the tile about its centre for the other quarters.
48F4 serves as the rear of both the gun ring and the bulb."""

from alien_growth_parts import *
from alien_organs import BULB

USES = [*USES, "alien_organs.py"]
AXIS = Vector((-12, 12, 0))


def height(z):
    return (z - 2) * TALL


def quarter(name, band):
    m = Mesh(name)
    cut = hide(f"{name}.cut.gill", 0x953967, dark=0x712948, light=0xD35B91, size=.22, folds=(.65, .8))
    shadow = hide(f"{name}.marrow.dark", 0x452D40, light=0x76384F, size=.22, folds=(.65, .8))
    shell = hide(f"{name}.shell.hide", 0x444B24, dark=0x262813, light=0x72763C, size=.32)
    top = hide(f"{name}.core.gill", 0xC44A80, dark=0x79284A, light=0xE56799, size=.2)
    if band == 'guns':
        rows = [(4, 9), (5, 14), (8.4, 18.4), (11, 19.2), (20, 19)]
    elif band == 'bulb':
        rows = [(0, 19), *BULB[1:-1], (20, 19)]
    else:
        rows = [(0, 19), (4, 17.6), (8, 15), (11, 12), (13, 10), (14, 8), (14.5, 5)]
        shell = hide(f"{name}.hood.hide", 0x205866, light=0x428995, size=.32)

    # Separate radial faces keep the raw pink and shaded purple cuts sharp.
    # The outside runs from the left seam round to the right seam.
    arc = [j * pi / 32 for j in range(-16, 1)]
    rings = [[m.v(AXIS + Vector((r*cos(a), r*sin(a), height(z)))) for a in arc] for z, r in rows]
    m.grid(rings, shell)
    for k, paint in ((0, cut), (-1, shadow)):
        face = [AXIS + Vector((0, 0, height(rows[0][0]))), *(m.verts[row[k]] for row in rings),
                AXIS + Vector((0, 0, height(rows[-1][0])))]
        m.f([m.v(p) for p in (face if k == 0 else face[::-1])], paint, False)
    for k, paint in ((0, shadow), (-1, shell if band == 'crown' else top)):
        center = m.v(AXIS + Vector((0, 0, height(rows[k][0]))))
        rim = [m.v(m.verts[i]) for i in rings[k]]
        for a, b in zip(rim, rim[1:]):
            m.f((center, a, b) if k else (center, b, a), paint, False)

    def radial(degrees):
        m.xf = Matrix.Translation(AXIS) @ Matrix.Rotation(math.radians(degrees), 4, 'Z')

    if band == 'guns':
        brass = hide(f"{name}.rim.trim", 0x645537, .42, dark=0x462F1C, light=0x977A53)
        bore = hide(f"{name}.mouth.dark", 0x100B0B, .7)
        for angle in (-90, -45, 0):
            radial(angle)
            # The two seam guns are split down the bore. Close each half
            # separately so even a single remaining tile has a solid section.
            sweep = {-90: range(-3, 4), -45: range(12), 0: range(3, 10)}[angle]
            for z in (11.2, 16.6):
                profile = [(17, 4.1), (20, 4.1), (20.7, 3.2), (22.7, 3.7), (23.4, 3.3), (23.4, 2.35), (20.8, 2.1)]
                tube = [[m.v((x, r*cos(j*pi/6), height(z) + r*sin(j*pi/6))) for j in sweep] for x, r in profile]
                for a, b, paint in zip(tube, tube[1:], (shell, brass, shell, brass, brass, bore)):
                    m.grid([a, b], paint, wrap=angle == -45)
                m.cap(tube[0], shell, flip=True)
                m.cap(tube[-1], bore)
                if angle != -45:
                    m.cap([row[0] for row in tube] + [row[-1] for row in reversed(tube)], cut if angle == -90 else shadow)
            # Flatten the outer toes along their seam.
            offset = {-90: 1.8, -45: 0, 0: -1.8}[angle]
            far = 22 if not offset else 23.3
            m.tube([(15, offset*2, height(8)), (18, offset*1.6, height(6)),
                    (far-2, offset, height(3)), (far, offset, height(1.8))],
                   lambda t: (3.3, 2.7, 1.6, .5)[round(3*t)], brass, sides=12)
    else:
        duct = hide(f"{name}.duct.vein", 0x216974, .32, light=0x60B9C8)
        fang = hide(f"{name}.fang.hide", 0x10933C, .35, light=0x43D665)
        crown = band == 'crown'
        gold = hide(f"{name}.stripe.trim", 0x607825 if crown else 0xAEC646, .32)
        for angle in (-85, -45, -5):
            radial(angle)
            m.tube([(r+1, 0, height(z)) for z, r in rows], lambda t: 1.65-1.25*t, duct, sides=9)
        for angle in (-67.5, -22.5):
            radial(angle)
            if crown:
                # Wide yellow-green lobes between the ribs, flush with the lower rim.
                oval = [(1.25*cos(j*TAU/12), sin(j*TAU/12)) for j in range(12)]
                panel = [[m.v((r + .35 + x, width*y, height(z))) for x, y in oval]
                         for (z, r), width in zip(rows, (2.35, 2.5, 2.3, .65, .1))]
                m.grid(panel, gold, wrap=True)
                m.cap(panel[0], gold, flip=True)
                m.cap(panel[-1], gold)
                continue
            for paint, width, lift in ((fang, 2.8, .1), (gold, 1.4, .65)):
                m.tube([(r+lift, 0, height(z)) for z, r in rows[1:5]],
                       lambda t: width*(.1 + .9*sin(pi*t)), paint, sides=8,
                       shape=lambda t, a: 1/(1+5*sin(a)**2)**.5)
        if crown:
            # Keep the fork near the shared axis, clear of the lower, splayed horns.
            radial(-45)
            for y in (-1.35, 1.35):
                m.tube([(4, y, height(14)), (4.3, y, height(16)), (4.7, y, height(18)), (5.4, y*1.3, height(20))],
                       lambda t: (1.4, 1.65, .8, .24)[round(3*t)], duct, sides=9)
            for angle in (-76, -14):
                radial(angle)
                m.tube([(9, 0, height(11)), (12, 0, height(12.5)), (13, 0, height(14))],
                       lambda t: (2.1, 1.7, .2)[round(2*t)], fang, sides=8)
    # Flush ends where the ducts cross a storey boundary.
    for p in m.verts:
        p.z = clamp(p.z, height(0), height(20))
    finish(m)


MODELS = {name: (lambda name=name, band=band: quarter(name, band),
                 prop(tags, ["rear surfaces and the inside of the cut barrels"]))
          for band, tags in (("guns", "48F1 48F2 48F3"), ("bulb", "48F4 48F5 48F6 48F7"),
                             ("crown", "48F9 48F10 48F11 48F12"))
          for name in [f"gate-quarter-{band}"]}
