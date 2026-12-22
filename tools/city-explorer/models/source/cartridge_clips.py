"""Clips that show their rounds: Lawpistol Clip (W07) and Plasma Pod (W17).

Side views, in plate pixels: rounds point forward along -Y."""

from item_parts import *

USES = ["item_parts.py"]


def cartridge(m, case, tip, at, size, back, front, point, sides=8):
    """One round along Y: rimmed case from back to front, then a pointed bullet."""
    m.lathe([(back, size * 0.6), (back, size), (back - 5, size), (back - 7, size * 0.86), (back - 10, size * 0.94), (front, size * 0.94)], case, at=at, sides=sides, caps=False)
    m.lathe([(back, size * 0.6), (back, 0)], case, at=at, sides=sides, caps=False, flow=1)
    m.lathe([(front, size * 0.94), (front, size * 0.8), (front, size * 0.8), (point, 0)], tip, at=at, sides=sides, caps=False)


def frame(m, mat, outer, inner, half, round_):
    """Plate with a window. Outlines are (y, z) lists of equal length, both
    anticlockwise seen from +X."""
    rows = []
    for (y, z), (v, w) in zip(outer, inner):
        d = math.hypot(v - y, w - z)
        ey, ez = lerp(y, v, round_ / d), lerp(z, w, round_ / d)
        rows.append([m.v(p) for p in ((half, v, w), (half, ey, ez), (half - round_, y, z), (-half + round_, y, z), (-half, ey, ez), (-half, v, w))])
    rows.append(rows[0])
    m.grid(rows, mat, wrap=True)


def lawpistol():
    look = Look("megapol-lawpistol-clip")
    m = begin("clip", 0.0104, (0, 0, 140))
    # The top slopes down to the front, so the first rounds stand free.
    outer = [(58, 0), (63, 10), (63, 150), (63, 282), (52, 292), (38, 288), (-52, 212), (-61, 198), (-61, 100), (-61, 10), (-54, 0), (0, 0)]
    inner = [(32, 32), (34, 36), (34, 130), (34, 226), (32, 228), (28, 226), (-26, 180), (-30, 174), (-30, 100), (-30, 36), (-28, 32), (0, 32)]
    frame(m, look.new("casing.dark", 0x47484A, 0.42, 0.55, vary=(0x36373A, 1.8, 0.6), grime=(0x101012, 0.7), wear=(0x8A8C90, 0.6)), outer, inner, 25, 9)
    for k in range(8):
        z = 46 + 27.5 * k
        cartridge(m, look.brass, look.copper, (5 if k % 2 else -5, 0, z), 14.5, 50, -26, -52 if k < 5 else -58)
    cartridge(m, look.brass, look.copper, (0, 0, 262), 14.5, 46, -40, -74)
    done(m.object())


def plasma():
    look = Look("megapol-plasma-pod")
    m = begin("clip", 0.0072, (0, 0, 0))
    # A curved green shell; the rounds point at the centre of the curve.
    mid, step, low, high = 375, 8.6, -25.5, 25.5
    spot = lambda a, r: (r * cos(a) - mid, r * sin(a))
    shell = look.glass("shell", 0x6EB83E, 0.28, 0.2, vary=(0x98C850, 1.2, 0.6))
    section = [(34, 292), (43, 303), (43, 375), (43, 447), (34, 458), (-34, 458), (-43, 447), (-43, 375), (-43, 303), (-34, 292)]
    rings = []
    for i in range(11):
        a = math.radians(lerp(low, high, i / 10))
        tuck = 0.93 if i in (0, 10) else 1
        rings.append([(x * tuck, *spot(a, mid + (r - mid) * tuck)) for x, r in section])
    loft(m, shell, rings)
    slug = look.new("slug.trim", 0x5C1E0C, 0.3, 0.6, vary=(0x3A1006, 2, 0.6))
    for k in range(5):
        a = math.radians(step * (k - 2))
        with moved(m, (0, -mid, 0), (math.degrees(a), "X")):
            cartridge(m, look.brass, slug, (0, 0, 0), 28, 453, 352, 300, sides=10)
    done(m.object())


MODELS = {
    "megapol-lawpistol-clip": entry(lawpistol, "MEGAPOL_LAWPISTOL_CLIP", "inside behind the rounds"),
    "megapol-plasma-pod": entry(plasma, "MEGAPOL_PLASMA_POD", "far side"),
}
