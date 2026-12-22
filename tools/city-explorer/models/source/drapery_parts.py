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


def cobbled(color, shade, laces=0xD8C8A0, value=0.9):
    """The entry in kinds() for polished leather shoes with laces, a toe cap
    and a heel piece."""
    def sewn(n, c):
        d = Tailor(n, c)
        low, middle = n.ramp(d.z, 2.3, 2.1), n.math("ABSOLUTE", n.math("SUBTRACT", d.out, 1.67))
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
