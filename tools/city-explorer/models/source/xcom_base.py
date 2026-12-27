"""The plain X-COM agent: peaked cap, pale vest over a black undershirt, red
sleeves, dark breeches, black gauntlets and boots. The title picture of the
UFOpaedia's staff pages shows his chest and sleeves, the Equip Unit screen the
rest of his front, and the unit sprites (packs xcom1a to xcom1e) give the back,
the sides and the proportions. The Equip Unit screen has red between the halves
of the vest; the UFOpaedia and the sprites have it on the sleeves only."""

import humanoid_parts as base
from civilian_parts import *
from suit_parts import Armour

R = "xcom-agent"
THIGH = [(-0.2, 1.30), (0.0, 1.30), (0.10, 1.42), (0.25, 1.36), (0.40, 1.12), (0.50, 0.98), (0.60, 1.00)]
SHIN = [(0.0, 0.98), (0.12, 1.06), (0.34, 1.14), (0.60, 0.98), (0.85, 0.80), (1.0, 0.80)]
CAP = [(24.05, 1.24, 1.56, 0.14), (24.35, 1.33, 1.68, 0.14), (25.0, 1.40, 1.74, 0.16), (25.6, 1.40, 1.72, 0.18), (25.95, 1.27, 1.56, 0.18), (26.13, 0.98, 1.22, 0.18), (26.22, 0.5, 0.6, 0.18), (26.24, 0.02, 0.02, 0.18)]


def satin(n, c):
    """Bright ridges and dark valleys of folds that hang down the vest."""
    fold = n.noise(1.0, 2, n.scaled((1.5, 1.3, 0.22)), 0.45, 0.5)
    c = n.mix(n.math("MULTIPLY", n.ramp(fold, 0.50, 0.34), 0.70), c, rgb(0x4A5153))
    return n.mix(n.math("MULTIPLY", n.ramp(fold, 0.55, 0.68), 0.75), c, rgb(0xD6DCDB))


def chaps(n, c):
    """Dark breeches, paler along the inner cut (the mask), with pale patches
    down the back."""
    y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in (1, 2))
    back = n.math("MULTIPLY", n.ramp(y, 0.35, 1.05), n.ramp(z, 7.6, 9.0))
    patch = n.ramp(n.noise(1.0, 2, n.scaled((0.8, 0.8, 0.35)), 0.4, 0.2), 0.42, 0.62)
    c = n.mix(n.math("MAXIMUM", n.attr(), 0.0), c, rgb(0x6E7576))
    return n.mix(n.math("MULTIPLY", n.math("MULTIPLY", back, patch), 0.75), c, rgb(0x858C8C))


def hide(name, color, light, rough=0.34):
    """Polished leather, with highlights that run down the limb."""
    def custom(n, c, r):
        streak = n.noise(1.0, 3, n.scaled((2.3, 2.3, 0.26)), 0.5, 0.3)
        c = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.52, 0.74), 0.42), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.48, 0.30), 0.55), c, rgb(0x0B0A0C))
        return c, n.math("SUBTRACT", r, n.math("MULTIPLY", n.math("SUBTRACT", streak, 0.5), 0.3)), (n.math("ADD", streak, n.math("MULTIPLY", n.cells(5.5), 0.25)), 0.025)
    return material(name, color, rough, 0.0, custom=custom, grime=(0x0A0808, 0.7), wear=(light, 0.75), bevel=0.035, grime_size=0.6)


def fur(name, color, light):
    """Short curled fur of the winter cap."""
    def custom(n, c, r):
        tuft = n.noise(1.0, 4, n.scaled((5.5, 5.5, 3.6)), 0.65, 1.1)
        c = n.mix(n.math("MULTIPLY", n.ramp(tuft, 0.50, 0.70), 0.75), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(tuft, 0.50, 0.34), 0.80), c, rgb(0x09080A))
        return c, r, (tuft, 0.16)
    return material(name, color, 0.85, 0.0, custom=custom, grime=(0x070608, 0.8), bevel=0.03, grime_size=0.7)


def lines(name):
    """The lined face of the Equip Unit screen, painted over the shared skin."""
    n = Existing(bpy.data.materials[name])
    x, y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in range(3))
    x, c = n.math("ABSOLUTE", x), PAINT[name]["color"]
    front = n.ramp(y, 0.10, -0.35)
    for cx, cz, turn, long, wide, amount, tone in (
            (0.62, 23.20, 0.3, 0.26, 0.17, 0.60, 0xD6B080), (0.0, 24.05, 0.0, 0.40, 0.14, 0.40, 0xD6B080),
            (0.47, 23.38, -0.25, 0.30, 0.09, 0.80, 0x4A2416), (0.42, 23.76, 0.1, 0.34, 0.11, 0.80, 0x4A2416),
            (0.36, 22.82, -1.05, 0.30, 0.085, 0.85, 0x4A2416), (0.78, 22.78, -1.1, 0.42, 0.17, 0.75, 0x5A2E1C),
            (0.0, 22.42, 0.0, 0.26, 0.07, 0.65, 0x5A2E1C), (0.10, 23.92, 1.4, 0.16, 0.06, 0.70, 0x4A2416)):
        dx, dz = n.math("SUBTRACT", x, cx), n.math("SUBTRACT", z, cz)
        a = n.math("DIVIDE", n.math("ADD", n.math("MULTIPLY", dx, cos(turn)), n.math("MULTIPLY", dz, sin(turn))), long)
        b = n.math("DIVIDE", n.math("SUBTRACT", n.math("MULTIPLY", dz, cos(turn)), n.math("MULTIPLY", dx, sin(turn))), wide)
        near = n.math("EXPONENT", n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b)), -1.0))
        c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", near, front), amount), c, rgb(tone))
    PAINT[name]["color"] = c


def paints():
    camo = marble((0x8C190D, 1.5, 0.54), (0x3C0A08, 1.9, 0.56), size=1.0)
    c = kinds(R, "tan", {
        "shirt": ("suit", fabric, 0x6C100A, 0x200504, {"pattern": camo, "fold": 0.06, "rough": 0.8}),
        "under": ("dark", fabric, 0x141315, 0x070607, {"fold": 0.03, "scale": 2.0}),
        "vest": ("plate", fabric, 0x949B9C, 0x434A4D, {"pattern": satin, "fold": 0.07, "sheen": 0.75, "scale": 0.8}),
        "sash": ("plate", fabric, 0x474D50, 0x202427, {"fold": 0.05, "sheen": 0.4}),
        "breeches": ("suit", fabric, 0x3B3D3E, 0x1A1C1D, {"pattern": chaps, "fold": 0.05, "sheen": 0.45, "scale": 0.8}),
        "cap": ("dark", fur, 0x2A282B, 0x5C5A5E),
        "web": ("dark", fabric, 0x242124, 0x0A090A, {"fold": 0.03, "scale": 2.5}),
        "leather": ("dark", hide, 0x232024, 0x5E5A60),
        "shoe": ("trim", hide, 0x3B3B3C, 0x8E9294),
        "board": ("trim", hide, 0x55585B, 0xA9ADB0),
        "rib": ("trim", hide, 0x888E90, 0xC9CDD0),
        "badge": ("paint", leather, 0x7C120E, 0xB02A1C, {"rough": 0.45}),
        "brass": ("trim", brass),
    }, eyes=0x2A1C12, brow="black")
    lines(c["skin"])
    return c


def brass(name):
    return material(name, 0xC98A3A, 0.26, 0.9, grime=(0x3A1C08, 0.7), wear=(0xFFE09A, 0.7), bevel=0.03, grime_size=0.4)


def flat(skin, back=False):
    """The front or the back of a trunk surface, addressed by x."""
    def fn(x, z, d=0.0):
        lo, hi = 0.0, 90.0
        for _ in range(16):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if skin(mid, z).x < abs(x) else (lo, mid)
        u = math.copysign(lo, x)
        return skin(180 - u if back else u, z, d)
    return fn


def bend(m, first, weight=lambda p: trunk_weight(p.z)):
    """A soft garment follows the trunk instead of one bone."""
    m.weights[first:] = [weight(p) for p in m.verts[first:]]


def sheet(m, fn, top, hem, mat, weight, arc=None, sides=18, rows=8, sink=0.25, mask=None):
    """Like drape(), for cloth that lies on a limb: its edges turn under and it
    has no lining, because nobody can look behind it."""
    top_ = top if callable(top) else lambda u: top
    arc_ = arc or (lambda t: (0, 360))
    ts = [(0, -sink), (0, -0.03), *((k / rows, 0) for k in range(1, rows)), (1, -0.03), (1, -sink)]
    us = [(i / sides, 0) for i in range(sides + 1)]
    if arc:
        us = [(0, -sink), (0, -0.03), *us[1:-1], (1, -0.03), (1, -sink)]
    grid = []
    for q, a in us:
        points = [fn(u, lerp(top_(u), hem, k), min(a, b)) for k, b in ts for u in (lerp(*arc_(k), q),)]
        grid.append([m.v(p, weight(p), mask(q, min(1, k)) if mask else None) for p, (k, _) in zip(points, ts)])
    if not arc:
        grid[-1] = grid[0]
    m.grid(grid, mat)


def stud(m, fn, u, v, mat, r=0.13, lift=0.3):
    p, q = fn(u, v, lift), fn(u, v, lift + 0.1)
    m.disc(p, q - p, r, mat, high=0.08, sides=8)


CROSS = [(-1.0, 1.0), (-0.52, 1.0), (0.0, 0.42), (0.52, 1.0), (1.0, 1.0), (0.44, 0.0), (1.0, -1.0), (0.52, -1.0), (0.0, -0.42), (-0.52, -1.0), (-1.0, -1.0), (-0.44, 0.0)]


def body(m, c):
    skin_ = figure(MAN)
    cloth_ = lambda u, z, d=0.0: skin_(u, z, d + 0.06)
    front, rear = flat(skin_), flat(skin_, True)
    loft(m, cloth_, [13.8, 14.7, 15.4, 16.9, 18.5, 19.2, 19.8, 20.3, 20.75, 21.1], c["under"], trunk_weight, 18)
    # Open collar with a brass pin on each point, and the zip.
    soft = lambda p: trunk_weight(min(21.4, p.z))
    neck = torso([(20.6, 1.75, 1.36, 0.15), (21.0, 1.28, 1.20, 0.14), (21.5, 1.10, 1.12, 0.10), (22.2, 1.16, 1.20, 0.08)])
    drape(m, neck, lambda u: 21.95 - 0.30 * cos(math.radians(u)), 20.75, c["under"], weight=soft, arc=lambda t: (lerp(24, 4, t), 360 - lerp(24, 4, t)), sides=18, rows=3, thick=0.13)
    strap(m, cloth_, [(0, 20.95), (0, 18.0), (0, 15.2)], 0.13, c["leather"], 0.05, 0.07, n=10)
    for s in "lr":
        m.on(s).rigid("chest")
        stud(m, neck, 34, 21.35, c["brass"], 0.09, 0.02)
        # Dark webbing under the arms.
        first = len(m.verts)
        m.shell(skin_, (38, 181, 14), lambda t: 15.0, lambda t: 17.9 - 0.9 * smoothstep(0, 0.6, t), c["web"], 0.16, 7)
        bend(m, first)
        # The vest goes over the shoulder to the back.
        rows = []
        for i in range(8):
            x = lerp(0.98, 2.28, max(0, min(5, i - 1)) / 5)
            lo, hi = 19.0, 21.4
            for _ in range(16):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if skin_(90, mid).x > x else (lo, mid)
            row = []
            for k in range(13):
                q = max(0, min(10, k - 1)) / 10
                p = (front if q < 0.5 else rear)(x, lerp(min(19.95, lo - 0.1), lo, sin(pi * q)))
                out = (p - Vector((x, 0.1, 19.2))).normalized()
                row.append(m.v(p + out * (-0.1 if i in (0, 7) or k in (0, 12) else 0.14 + 0.24 * sin(pi * q)), trunk_weight(20.0)))
            rows.append(row)
        m.grid(rows, c["vest"], flip=True)
    m.on("l").rigid("chest")
    # The vest: two broad halves that close to a point under the breastbone and
    # reach the belt, each with a flap at the side.
    half = [(0.98, 20.55), (0.74, 19.9), (0.62, 19.0), (0.36, 17.9), (0.03, 16.9), (0.03, 15.05), (1.95, 15.05), (2.30, 16.4), (2.50, 17.7), (2.50, 19.3), (2.30, 20.35)]
    flap = [(1.72, 19.0), (2.42, 18.75), (2.48, 17.45), (1.86, 17.2), (1.70, 17.6)]
    first = len(m.verts)
    for lift, outline, dome in ((0.25, half, 0.16), (0.40, flap, 0.03)):
        m.cut(front, [(-x, z) for x, z in outline], c["vest"], lift, step=0.8, edge=0.11, dome=dome)
        m.cut(front, outline[::-1], c["vest"], lift, step=0.8, edge=0.11, dome=dome)
    # A darker sash crosses from the left side to the buckle.
    m.cut(front, [(2.32, 16.9), (2.22, 15.2), (0.35, 15.05), (-0.35, 15.2), (0.95, 16.35), (1.6, 17.0)], c["sash"], 0.52, step=0.8, edge=0.08, dome=0.05)
    bend(m, first)
    # The sprites show a broad pale back, darker down the spine, that ends
    # above the waist.
    for s in "lr":
        m.on(s)
        first = len(m.verts)
        m.cut(rear, [(0.02, 20.75), (1.0, 20.75), (2.25, 20.35), (2.42, 18.8), (2.05, 17.0), (1.2, 16.35), (0.02, 16.2)], c["vest"], 0.26, step=0.8, edge=0.11, dome=0.16)
        bend(m, first)
    m.on("l")
    m.rigid("chest")
    for x, z in ((-2.16, 18.15), (2.16, 18.15)):
        stud(m, front, x, z, c["brass"], 0.14, 0.42)
    # Radio: brass speaker in a dark case, with its aerial.
    p = front(1.32, 19.35, 0.36)
    n = Vector((0.16, -1, 0.10)).normalized()
    m.can(p, n, [(-0.3, 0.0), (-0.3, 0.70), (0.12, 0.70), (0.18, 0.64), (0.18, 0.0)], c["leather"], 16)
    # The staff portrait has a semicircular grille above three separate keys.
    side = Vector((0, 0, 1)).cross(n).normalized()
    bar = side * 0.8 + n.cross(side) * 0.6
    up = n.cross(bar)
    face = lambda x, z, d: p + bar * x + up * z + n * d
    m.cut(face, [(0.54 * cos(i * pi / 10), 0.03 + 0.54 * sin(i * pi / 10)) for i in range(11)], c["brass"], 0.22, edge=0.025, under=0.14)
    for x in (-0.31, 0, 0.31):
        m.can(face(x, -0.24, 0.18), n, [(-0.05, 0.12), (0.06, 0.12), (0.09, 0.09)], c["brass"], 8)
    a, b = Vector((1.22, -1.78, 19.9)), Vector((2.28, -1.62, 22.9))
    m.tube([a, a.lerp(b, 0.12), a.lerp(b, 0.52), a.lerp(b, 0.56)], lambda t: 0.17 - 0.05 * t, c["leather"], sides=8)
    m.tube([a.lerp(b, 0.52), b], 0.045, c["brass"], sides=6)
    for t in (0.72, 0.86, 1.0):
        m.ball(a.lerp(b, t), (0.08, 0.08, 0.08), c["leather" if t < 1 else "brass"], sides=6, rings=3)
    # Belt, pouches and the X buckle.
    belt = lambda u, z, d=0.0: skin_(u, z, d + 0.18)
    band(m, belt, 14.35, 15.10, c["leather"], 0.02, thick=0.24)
    m.rigid("hips")
    for s in "lr":
        m.on(s).rigid("hips")
        for lo, hi in ((46, 82), (87, 146)):
            m.shell(belt, (lo, hi, 7), 13.45, 15.25, c["web"], 0.46, 7)
            m.shell(belt, (lo - 1, hi + 1, 7), 14.62, 15.32, c["leather"], 0.54, 5)
    m.on("l").rigid("hips")
    m.shell(belt, (150, 210, 7), 13.6, 15.2, c["web"], 0.50, 6)
    plate = flat(belt)
    box = lambda w, h: [(-w, 14.73 - h), (w, 14.73 - h), (w, 14.73 + h), (-w, 14.73 + h)]
    x_ = lambda w, h: [(x * w, 14.73 + z * h) for x, z in CROSS]
    for outline, mat, lift in ((box(1.50, 0.33), "brass", 0.12), (box(1.42, 0.25), "leather", 0.17), (x_(1.02, 0.72), "brass", 0.22), (x_(0.86, 0.60), "leather", 0.27)):
        m.cut(plate, outline, c[mat], lift, step=0.9, edge=0.03)
    m.ball(plate(0, 14.73, 0.28), (0.34, 0.07, 0.10), c["brass"], sides=10, rings=5)


def legs(m, c):
    at, red = chain("thigh", "shin"), round_leg(0.94)
    trousers(m, c["shirt"], lambda s, v, j: at(v).lerp(red(s, v, j), lerp(1, 0.72, smoothstep(0.34, 0.42, v))), end=0.50, rows=9, hollow=False)
    seat = torso(PELVIS)
    # Grey yoke below the belt, then the black pouch between the chaps.
    drape(m, lambda u, z, d=0.0: seat(u, z, d + 0.20), 14.7, lambda u: 13.65 - 0.75 * abs(sin(math.radians(u))) ** 2, c["breeches"], sides=20, rows=3, weight=hang)
    first = len(m.verts)
    m.cut(flat(seat), [(-0.62, 13.95), (0.62, 13.95), (0.42, 12.7), (0.20, 12.1), (-0.20, 12.1), (-0.42, 12.7)], c["leather"], 0.24, step=0.5, dome=0.10)
    bend(m, first, lambda p: "hips")
    m.on("l").rigid("hips")
    stud(m, flat(seat), 0, 14.05, c["brass"], 0.16, 0.26)
    for s in "lr":
        m.on(s)
        hip, knee, ankle = (Vector(LIMBS[k][1]) for k in ("thigh", "shin", "foot"))
        th, sh = around(hip, knee, lambda u, v: curve(THIGH, v / 2)[0]), around(knee, ankle, lambda u, v: curve(SHIN, v)[0])
        # Breeches: cut away inside the thigh, full at the hip, closed below.
        wide = lambda u, v, d=0.0: th(u, v, d + 0.55 * max(0, sin(math.radians(u))) * bell(v - 0.22, 0.24) - 0.75 * smoothstep(0.10, -0.06, v))
        front = [(0, -36), (0.12, -14), (0.26, -4), (0.40, -18), (0.52, -62), (0.62, -130), (0.70, -177), (1, -177)]
        rear = [(0, 200), (0.12, 212), (0.26, 218), (0.40, 212), (0.52, 198), (0.62, 187), (0.70, 184), (1, 184)]
        arc = lambda t: (curve(front, t)[0], curve(rear, t)[0])

        def weight(p, s=s):
            v = (13.2 - p.z) / 11.4
            return mix("hips", f"thigh_{s}", 0.62 + (v - 0.12) / 0.20) if v < 0.2 else mix(f"thigh_{s}", f"shin_{s}", (v - 0.435) / 0.13)
        joint = lambda p, s=s, z=knee.z: mix(f"thigh_{s}", f"shin_{s}", 0.5 + (z - p.z) / 2.8)
        rim = lambda q, k: 0.9 * smoothstep(0.24, 0.04, q) * smoothstep(0.62, 0.46, k)
        sheet(m, lambda u, v, d=0.0: wide(u, v, d + 0.10), -0.06, 1.05, c["breeches"], weight, arc, 20, 16, mask=rim)
        # Black point above the boot, then the boot with its brass bar.
        m.rigid("shin")
        up = around(knee + Vector((0, 0, 1.5)), knee, lambda u, v: 1.04)
        first = len(m.verts)
        m.shell(up, (-40, 40, 9), lambda q: 0.95, lambda q: 0.15 + 0.75 * abs(2 * q - 1) ** 1.3, c["web"], 0.24, 6)
        bend(m, first, joint)
        sheet(m, sh, 0.02, 1.08, c["leather"], joint, None, 18, 4)
        drape(m, lambda u, v, d=0.0: sh(u, v, d + 0.17), lambda u: 0.0 - 0.02 * cos(math.radians(u)), 0.20, c["leather"], weight=joint, sides=18, rows=2, thick=0.2)
        first = len(m.verts)
        m.shell(sh, (-36, 36, 9), 0.065, 0.135, c["brass"], 0.30, 5)
        bend(m, first, joint)
        m.shell(sh, (-24, 24, 7), lambda q: 0.88, lambda q: 0.24, c["leather"], 0.16, 8, bulge=0.08)
        # The bright ridge down the front of the boot.
        m.tube([sh(0, v, d) for v, d in ((0.26, 0.14), (0.32, 0.23), (0.56, 0.28), (0.80, 0.23), (0.87, 0.14))], lambda t: 0.03 + 0.05 * sin(pi * t), c["shoe"], sides=4)
        shoe(m, s, c["shoe"], c["leather"], 2.7, 0.80, 1.05, 0.55, heel=1, ankle=False)
        leg_end(m, s, c["leather"], 0.52)
        m.bone = f"foot_{s}"
        # Rust-coloured strap over the instep.
        ring = [Vector((1.764 + 0.70 * cos(q), -0.48 - 0.12 * sin(q), 0.24 + 1.04 * sin(q) ** 0.62)) for q in (pi * i / 10 for i in range(11))]
        m.tube(ring, 0.06, c["badge"], sides=5)
    # Cartridge strap on the right thigh.
    m.on("r").rigid("thigh")
    drape(m, lambda u, v, d=0.0: wide(u, v, d + 0.24), 0.57, 0.68, c["leather"], weight="thigh_r", sides=18, rows=2, thick=0.2)
    for u in range(-60, 121, 36):
        a, b = wide(u, 0.49, 0.32), wide(u, 0.75, 0.32)
        m.tube([a, a.lerp(b, 0.2), a.lerp(b, 0.8), b], lambda t: 0.11 if 0.1 < t < 0.95 else 0.07, c["brass"], sides=5)


def helmet(m, c):
    h = Head(m, c, MAN, wide=1.10)
    h.hair(m, c["hair"], lambda u, t: lerp(-0.14, 0.07, hairline(u, t, 0.80, 0.46, 0.20)), rows=5, sides=20)
    cap = base.torso(CAP)
    # Lower at the back than over the brow.
    slope = lambda u, z, d=0.0: cap(u, z, d) + Vector((0, 0, (0.20 * cos(math.radians(u)) - 0.05) * smoothstep(25.4, 24.05, z)))
    rows = loft(m, slope, [24.05, 24.35, 24.9, 25.4, 25.7, 25.9, 26.05, 26.15, 26.22], c["cap"], lambda z: "head", 24)
    m.cap(rows[0], c["cap"], flip=True)
    m.cap(rows[-1], c["cap"])
    # Folded flaps round the sides and back, higher at the temples.
    drape(m, lambda u, z, d=0.0: slope(u, z, d + 0.17), lambda u: 25.22 + 0.10 * cos(math.radians(2 * u)), 23.98, c["cap"], weight="head", arc=(38, 322), sides=20, rows=2, thick=0.2)
    cap_peak(m, h, c["leather"], 0.735, 0.85, 58, 0.20, 0.26)
    m.on("l").rigid("head")
    f = flat(slope)
    m.cut(f, [(-0.68, 24.56), (0.68, 24.56), (0.68, 25.82), (-0.68, 25.82)], c["board"], 0.08, step=0.55, edge=0.05)
    m.cut(f, [(x * 0.52, 25.22 + z * 0.50) for x, z in CROSS], c["badge"], 0.18, step=0.6, edge=0.05)
    stud(m, f, 0, 25.22, c["brass"], 0.25, 0.18)
    m.cut(f, [(-0.94, 24.44), (0.94, 24.44), (0.94, 24.62), (-0.94, 24.62)], c["board"], 0.12, step=0.4, edge=0.03)
    for u in (-23, 23):
        m.ball(slope(u, 24.55, 0.13), 0.09, c["rib"], sides=6, rings=3)
    # Seams between the front panel and the crown.
    for s in "lr":
        m.on(s).rigid("head")
        m.tube([slope(u, z, 0.01) for u, z in ((32, 24.5), (31, 25.1), (29, 25.7), (25, 26.0), (12, 26.18))], 0.035, c["leather"], sides=5)


def sleeve(m, c, s):
    arm(m, s, c["shirt"], 1.04, 0.70, shape=crumple(0.05, 0.6 if s == "l" else 2.0), hollow=False, rows=12)
    m.on(s)
    elbow, wrist = Vector(LIMBS["forearm"][1]), Vector(LIMBS["hand"][1])
    fo = around(elbow, wrist, lambda u, v: curve(ARMS, 0.5 + v / 2)[0] + 0.12)
    # Long gauntlet, pointed over the elbow, with a stud and a raised guard.
    sheet(m, fo, lambda u: 0.02 - 0.10 * max(0, sin(math.radians(u))), 1.02, c["leather"], lambda p: mix(f"upperarm_{s}", f"forearm_{s}", (16.75 - p.z) / 0.9), None, 18, 6)
    m.rigid("forearm")
    m.shell(fo, (25, 135, 11), lambda q: 0.80, lambda q: 0.10 + 0.10 * abs(2 * q - 1), c["leather"], 0.17, 8, bulge=0.06)
    stud(m, fo, 40, 0.62, c["brass"], 0.15, 0.20)
    hand(m, s, c["leather"], 1.02)
    # Shoulder board: a dark tray with two bright ribs, sloping outwards.
    m.rigid("clavicle")
    keep = m.xf
    m.xf = keep @ Matrix.Translation((2.62, 0.10, 21.02)) @ Matrix.Rotation(math.radians(17), 4, "Y")
    tray = lambda x, y, d=0.0: Vector((x, y, d - 0.13 * y * y - 0.05 * x * x))
    m.cut(tray, [(-1.25, -0.72), (-1.05, -0.95), (1.05, -1.18), (1.38, -0.85), (1.38, 0.85), (1.05, 1.18), (-1.05, 0.95), (-1.25, 0.72)], c["leather"], 0.12, step=0.6, edge=0.10, under=-0.26, closed=True)
    m.cut(tray, [(-1.05, -0.70), (1.10, -0.86), (1.10, 0.86), (-1.05, 0.70)], c["board"], 0.22, step=0.6, edge=0.08)
    for y in (-0.42, 0.0, 0.42):
        m.tube([tray(x, y, 0.25) for x in (-0.95, 0.1, 1.0)], 0.09, c["rib"], sides=5)
    m.xf = keep


def build():
    c = paints()
    rig_ = skeleton()
    parts = []
    for name, make in (("body", body), ("legs", legs), ("helmet", helmet), ("left_arm", lambda m, c: sleeve(m, c, "l")), ("right_arm", lambda m, c: sleeve(m, c, "r"))):
        m = Armour(name).on("l")
        make(m, c)
        parts.append(m.object(rig_))
    bake(parts, 1024, occlusion=1.6)
    sockets(rig_)


USES = ["humanoid_parts.py", "civilian_parts.py", "suit_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid", "inferred": ["pouches behind the hips", "seams of the vest on the back", "crown of the cap", "backs of the boots"],
                      "covers": [f"AGENTTYPE_X-COM_AGENT_{x}" for x in ("HUMAN", "HYBRID", "ANDROID")]})}
