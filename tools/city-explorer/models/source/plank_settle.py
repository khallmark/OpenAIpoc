"""A high-backed settle built from planks. Rows of them stand end to end."""

from seat_parts import *

USES = ["seat_parts.py"]


def settle():
    k, name = Seat(), "plank-settle"

    def boards(n, c, r):
        """Upright boards on the back, boards along the seat."""
        x, y, z = spot(n)
        seat = n.math("MULTIPLY", n.ramp(y, -5.95, -5.85), n.math("LESS_THAN", z, 7))
        line = n.mix(seat, n.math("DIVIDE", n.math("ADD", x, 9.9), 3.96), n.math("DIVIDE", n.math("ADD", y, 5.9), 3.2))
        gap = groove(n, line, 0.045)
        up, along = (n.ramp(n.noise(1.3, 4, n.scaled(v), 0.6), 0.36, 0.66) for v in ((1.5, 1.5, 0.12), (0.12, 1.5, 1.5)))
        grain = n.mix(seat, up, along)
        tone = n.math("MULTIPLY", n.math("FLOORED_MODULO", n.math("FLOOR", line), 2.0), 0.35)
        c = n.mix(tone, c, rgb(0xAE8858))
        c = n.mix(n.math("MULTIPLY", grain, 0.45), c, n.mix(1.0, c, (0.5, 0.46, 0.42), "MULTIPLY"))
        return n.mix(n.math("MULTIPLY", gap, 0.8), c, rgb(0x2A1810)), r, (n.math("MULTIPLY", gap, -1.0), 0.12)
    plank = named(f"{name}.plank.paint", 0x9A6C3C, 0.5, bevel=0.12, custom=boards)
    end = wood(f"{name}.end", 0x8E6638, "z")
    for s in SIDES:
        x, X = sorted((s * 11.95, s * 9.9))
        k.slab([(-8, 0), (-4.4, 0), (-4.4, 12.6), (-5.1, 13.2), (-7.3, 13.2), (-8, 12.6)], x, X, end, 0.4)
        k.slab([(-4.4, 0), (6.6, 0), (7.9, 5), (7.4, 6.8), (-4.4, 7)], x, X, end, 0.4)
    k.push([(-7.1, 0.6), (-5.9, 0.6), (-6.3, 12.2), (-7.4, 12.2)], -9.9, 9.9, plank, (False, False))
    k.push([(-8, 11.9), (-5.6, 11.9), (-5.6, 12.7), (-8, 12.7)], -9.9, 9.9, end, (False, False))
    k.push([(-5.95, 3.5), (6.65, 3.5), (6.65, 4.4), (-5.95, 4.4)], -9.9, 9.9, plank, (False, False))
    k.finish()


MODELS = {"plank-settle": entry(settle, "03F207", "03F208", guessed=["back"])}
