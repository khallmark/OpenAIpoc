"""Painted folds, stitching and combed hair for people's clothes. The light on
every fold is painted into the colour, so cloth keeps its depth at game size."""

from civilian_parts import *


class Tailor(Draw):
    """Draw with seams that catch the light on both edges."""

    def seam_at(self, d, where=1.0, wide=0.05, k=0.9):
        n = self.n
        groove = n.math("MULTIPLY", n.ramp(d, wide * 1.6, wide * 0.5), where)
        edge = n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(d, wide * 3.6, wide * 2.2), n.ramp(d, wide * 1.2, wide * 1.9)), where)
        self.dark(groove, k)
        self.c = n.mix(n.math("MULTIPLY", edge, 0.40), self.c, n.mix(0.45, self.c, (1.0, 0.93, 0.82)))
        self.high = n.math("ADD", self.high, n.math("SUBTRACT", n.math("MULTIPLY", edge, 0.9), n.math("MULTIPLY", groove, 1.0)))


def creases(n, size, seed, shift, hang):
    """Height of the folds, 0 to 1, at a point moved by shift. hang is 0 for
    cloth that wrinkles every way, 1 for long folds that fall straight."""
    x, y, z = (n.new("SeparateXYZ", {0: n.new("VectorMath", {0: n.pos, 1: shift}, operation="ADD").outputs[0]}).outputs[i] for i in range(3))

    def crest(sx, sy, sz, slant, start, sharp, wobble):
        up = n.math("ADD", z, n.math("MULTIPLY", n.math("ADD", x, y), slant))
        v = n.new("CombineXYZ", {0: n.math("MULTIPLY", x, sx / size), 1: n.math("MULTIPLY", y, sy / size), 2: n.math("ADD", n.math("MULTIPLY", up, sz / size), seed + start)}).outputs[0]
        away = n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(1.0, 1, v, 0.35, wobble), 0.5))
        return n.math("POWER", n.math("SUBTRACT", 1.0, n.math("MULTIPLY", away, 5.0), clamp=True), sharp)
    long = crest(1.05, 0.95, 0.16, 0.12, 0.0, 1.3, 0.35)
    one = n.math("MULTIPLY", crest(0.62, 0.62, 0.95, 0.75, 13.7, 1.5, 0.7), 1.0 - 0.75 * hang)
    two = n.math("MULTIPLY", crest(0.70, 0.62, 1.10, -0.60, 29.1, 1.5, 0.7), 0.85 * (1.0 - 0.75 * hang))
    fine = n.math("MULTIPLY", crest(1.9, 1.9, 1.5, 0.9, 47.3, 1.2, 0.5), 0.16)
    big = n.math("MAXIMUM", n.math("MULTIPLY", long, 0.55 + 0.45 * hang), n.math("MAXIMUM", one, two))
    return n.math("MULTIPLY", n.math("ADD", big, fine), 0.77)


def relief(paint=None, depth=0.88, gloss=0.62, size=1.9, seed=0.0, hang=0.3, high=0.9):
    """A pattern for fabric(): paint, then folds lit from above. depth darkens
    their valleys, gloss brightens their crests, as on satin or leather."""
    def pattern(n, c):
        raised = 0.0
        if paint:
            c = paint(n, c)
            if isinstance(c, tuple):
                c, raised = c
        h = creases(n, size, seed, (0, 0, 0), hang)
        slope = n.math("SUBTRACT", h, creases(n, size, seed, (0.05 * size, 0.0, 0.11 * size), hang))
        shadow = n.math("MAXIMUM", n.ramp(slope, -0.02, -0.26), n.math("MULTIPLY", n.ramp(h, 0.22, 0.02), 0.55))
        c = n.mix(n.math("MULTIPLY", shadow, depth), c, n.mix(1.0, c, (0.16, 0.13, 0.17), "MULTIPLY"))
        lit = n.math("MULTIPLY", n.ramp(slope, 0.03, 0.30), gloss)
        c = n.mix(lit, c, n.mix(1.0, n.mix(1.0, c, (2.3, 2.3, 2.3), "MULTIPLY"), (0.07, 0.065, 0.06), "ADD"))
        return c, n.math("ADD", raised, n.math("MULTIPLY", n.math("SUBTRACT", h, 0.4), high))
    return pattern


def stains(*layers, much=0.5, **look):
    """marble() at part of its strength, so that the folds stay readable."""
    full = marble(*layers, **look)
    return lambda n, c: n.mix(much, c, full(n, c))


def combed(light, dark=0.7, shine=0.75):
    """Strands and locks that run down the hair, for a fabric()."""
    def pattern(n, c):
        lock = n.noise(1.0, 2, n.scaled((3.4, 3.4, 0.40)), 0.5, 0.6)
        thread = n.noise(1.0, 2, n.scaled((13, 13, 0.8)), 0.6, 0.3)
        c = n.mix(n.math("MULTIPLY", n.ramp(lock, 0.50, 0.38), dark), c, n.mix(1.0, c, (0.12, 0.10, 0.10), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", n.ramp(thread, 0.49, 0.36), dark * 0.7), c, n.mix(1.0, c, (0.16, 0.13, 0.13), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(thread, 0.52, 0.66), n.ramp(lock, 0.42, 0.60)), shine), c, rgb(light))
        return c, n.math("ADD", n.math("MULTIPLY", lock, 3.0), thread)
    return pattern


def locks(tone):
    """The entry in kinds() for hair of a tone in HAIR."""
    base, light = HAIR[tone]
    return ("suit", fabric, base, 0x0A0807, {"pattern": combed(light), "weave": 0.0, "fold": 0.05, "sheen": 0.45, "value": 1.0, "crinkle": 0.0})


def ripped(pattern, tone, value, where=None, size=0.75, much=0.57):
    """A pattern for fabric() with holes that show the skin. value is the value
    of the cloth, so that the skin keeps its own brightness; where(d) is the
    mask of the torn places."""
    light, deep = (tuple(q / value for q in rgb(h)) for h in SKIN[tone])

    def torn(n, c):
        d = Tailor(n, c)
        d.c, d.high = pattern(n, c)
        q = n.noise(1.0, 3, n.scaled((size * 1.4, size * 1.4, size * 0.85)), 0.55, 0.9)
        if where:
            q = n.math("SUBTRACT", q, n.math("MULTIPLY", n.math("SUBTRACT", 1.0, where(d)), 0.5))
        rim = d.both(n.ramp(q, much - 0.045, much - 0.012), n.ramp(q, much + 0.004, much - 0.004))
        flesh = n.mix(n.ramp(q, much + 0.06, much + 0.004), tuple(q * 0.85 for q in light), tuple(q * 0.22 for q in deep))
        d.fill(rim, n.mix(0.5, d.c, (1.0, 0.90, 0.74)), 2.2, 0.7)
        d.fill(n.ramp(q, much - 0.004, much + 0.004), flesh, -2.5)
        return d.done()
    return torn


def dirty(d, clean, foul, k=0.65):
    """Dirt that thickens from height clean down to height foul."""
    n = d.n
    d.dark(n.ramp(n.math("ADD", d.z, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.1, 3), 0.5), 4.0)), clean, foul), k)


def muscles(d, light, deep):
    """Chest and stomach of a man, for bare()."""
    n, front = d.n, d.facing("front")
    d.fill(n.math("MULTIPLY", n.ramp(d.oval(1.0, 18.5, 1.05, 0.80, d.out), 1.0, 0.2), front), tuple(min(1, q * 1.15) for q in light), 0.0, 0.5)
    deep = tuple(q * 0.55 for q in deep)
    for pts, wide, k in (([(0.1, 17.75), (0.9, 17.55), (1.7, 17.9), (2.15, 18.6)], 0.42, 0.85), ([(0.0, 20.2), (0.0, 14.6)], 0.26, 0.65), ([(1.0, 17.2), (1.15, 15.8), (0.7, 14.4)], 0.34, 0.60),
                         ([(0.1, 16.9), (0.85, 17.0)], 0.20, 0.6), ([(0.1, 16.2), (0.85, 16.25)], 0.20, 0.6), ([(0.1, 15.5), (0.80, 15.5)], 0.18, 0.5), ([(0.25, 20.35), (1.6, 20.6)], 0.24, 0.5)):
        d.fill(n.math("MULTIPLY", n.math("POWER", n.ramp(d.path(pts, d.out), wide, 0.0), 1.5), front), deep, 0.0, k)
    d.fill(n.math("MULTIPLY", n.ramp(d.oval(0.0, 15.35, 0.10, 0.13, d.x), 1.0, 0.5), front), tuple(q * 0.5 for q in deep))


def bare(name, tone, paint=None):
    """Skin of bare limbs: skin() without the dark hollows, which would mark the
    crease where an arm leaves the shoulder. paint(d, light, deep) draws on it."""
    base, deep = SKIN[tone]

    def custom(n, c, r):
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.3, 4), 0.42, 0.72), 0.25), c, rgb(deep))
        d = Draw(n, c)
        if paint:
            paint(d, rgb(base), rgb(deep))
        return d.c, r, (n.math("ADD", n.math("MULTIPLY", n.noise(16, 3), 0.12), d.high), 0.05)
    return material(name, base, 0.50, 0.0, custom=custom, bevel=0.02)


def boots(m, s, mat, sole, top=0.66, k=1.0, wide=0.74, long=2.7, rows=5, **look):
    """Ankle boot with a soft shaft that starts at top along the shin."""
    shoe(m, s, mat, sole, long, wide, 1.12, ankle=False, **look)
    m.on(s)
    shaft = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: k * (curve([(0, 1.14), (0.35, 1.08), (0.7, 0.88), (1.0, 0.78), (1.25, 0.62)], v)[0] + 0.03 * sin(v * 34 + math.radians(u))))
    drape(m, shaft, lambda u: top - 0.04 * cos(math.radians(u)), 1.20, mat, weight=lambda p: mix(f"shin_{s}", f"foot_{s}", (2.3 - p.z) / 1.2), sides=14, rows=rows, thick=0.12)


def pouch(m, fn, u, z, wide, high, mat, metal, weight="hips"):
    """Leather pouch with a flap, on the surface fn. wide is in degrees."""
    out = lambda lift: lambda a, h, d=0.0: fn(a, h, d + lift)
    drape(m, out(0.42), z + high, z - high, mat, weight=weight, arc=(u - wide, u + wide), sides=4, rows=3, thick=0.40)
    drape(m, out(0.50), z + high * 1.08, lambda a: z - 0.25 * high * cos((a - u) / wide * pi / 2), mat, weight=weight, arc=(u - wide * 1.1, u + wide * 1.1), sides=4, rows=2, thick=0.12)
    m.rigid(weight).ball(fn(u, z - 0.05 * high, 0.56), 0.09, metal, sides=6, rings=4)
    m.on("l")


def knee_pad(m, s, mat, k=1.0, arc=82):
    m.on(s)
    drape(m, around((1.60, -0.10, 9.2), (1.66, 0.0, 6.6), lambda u, v: k * (1.0 - 0.10 * v + 0.14 * sin(pi * min(1, v * 1.5)))), lambda u: 0.02 + 0.10 * (u / arc) ** 2, lambda u: 0.68 - 0.12 * (u / arc) ** 2, mat, weight=lambda p: mix(f"shin_{s}", f"thigh_{s}", (p.z - 6.9) / 1.4), arc=(-arc, arc), sides=8, rows=5, thick=0.14)


def cobbled(color, shade, laces=0xD8C8A0, value=0.9, wound=False):
    """The entry in kinds() for polished leather shoes with laces, a toe cap
    and a heel piece. wound ties strips of cloth round the shaft of boots()."""
    def sewn(n, c):
        d = Tailor(n, c)
        low, middle = n.ramp(d.z, 2.3, 2.1), n.math("ABSOLUTE", n.math("SUBTRACT", d.out, 1.67))
        if wound:
            d.ribs(n.ramp(d.z, 1.7, 1.9), n.math("ADD", d.z, n.math("ADD", n.math("MULTIPLY", d.y, 0.35), n.math("MULTIPLY", n.noise(0.8, 2), 0.7))), 1.55, 1.4, 0.8)
            dirty(d, 1.9, -0.6, 0.5)
        else:
            for z in (2.7, 3.7):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, z)), 1.0)
        for y in (-1.55, 0.45):
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ADD", d.y, n.math("MULTIPLY", n.math("MULTIPLY", middle, middle), 0.5)), y)), low)
        instep = d.both(low, n.ramp(d.y, -1.45, -1.35), n.ramp(d.y, -0.15, -0.25), n.ramp(d.z, 0.55, 0.65))
        d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", middle, 0.36)), instep)
        bar = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", d.y, 3.6)), 0.5))
        across = n.math("MULTIPLY", instep, n.ramp(middle, 0.34, 0.30))
        d.dark(n.math("MULTIPLY", n.ramp(bar, 0.40, 0.25), across), 0.8)
        d.fill(n.math("MULTIPLY", n.ramp(bar, 0.22, 0.14), across), laces, 1.5)
        return d.done()
    return ("paint", fabric, color, shade, {"pattern": relief(sewn, 0.8, 0.85, 1.0, seed=4.4), "weave": 0.0, "fold": 0.04, "sheen": 0.8, "rough": 0.55, "value": value, "crinkle": 0.0})
