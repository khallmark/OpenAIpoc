"""Autotrans over the service pit of the robot factory (23ROBOTS). Its
windscreen is out: the cab is open at the chrome brow and shows two seats and
the wheel, as on the map sprites, which leave out the two glass tiles.

Without the storey above, the van is cut just over its side pods. The sprites
then show an empty cargo bed between two thick walls with machinery in them.

Everything else is the finished craft. autotrans.py builds it here under this
model's name, with the open cab in place of its glazed one. The build stops if
the brow of autotrans.py has moved away from BROW."""

from parked_vehicle_parts import *
import autotrans as full

USES = ["city_vehicle_parts.py", "parked_vehicle_parts.py", "autotrans.py"]
R = "autotrans-pit"
BROW = 3.3  # the cab roof ends here, at its chrome frame
BACK = 2.35  # the wall behind the seats
TAIL = 1.6  # the cab loft starts here, in the front wall of the cargo space
RIM = 2.50  # top of the cargo walls; the map cuts the van at 2.57
BED = 1.00  # the cargo floor
DARK, TRIM, PAINT_ = f"{R}.dark", f"{R}.trim", f"{R}.paint"
FRAME, COPPER = f"{R}.frame.plate", f"{R}.copper.trim"


def open_cab(m, top, stops, half, base, waist, pick, power=2.8, round_=1.0):
    """The greenhouse of cabin() from the cargo space to the brow, hollow from
    there back to the wall behind the seats. Its floor is the window sill."""
    for f, what in ((BROW, "BROW"), (TAIL, "TAIL")):
        assert any(abs(s - f) < 1e-6 for s in stops), f"autotrans.py has no cab station at {what} = {f}. Move it with the brow."
    mid, reach = (stops[0] + stops[-1]) / 2, (stops[-1] - stops[0]) / 2
    kept = [f for f in stops if TAIL - 1e-6 <= f <= BROW + 1e-6]
    rows = []
    for f in kept:
        z, = curve(top, f)
        w = half * max(0.02, 1 - abs((f - mid) / reach) ** power) ** (1 / power)
        sill = min(waist, z - 0.02)
        h = z - sill
        prof = [(1.0, 0.0), (0.965, 0.05), (0.90, 0.45), (0.80, 0.76), (0.76, 0.82), (0.58, 0.95), (0.30, 0.99)]
        prof = [(lerp(a, math.sqrt(max(0, 1 - b * b)), 1 - round_), b) for a, b in prof]
        rows.append(ring([(x, f, y) for x, y in [(0, base), (w, base)] + [(w * a, sill + h * b) for a, b in prof] + [(0, z)]]))
    floor = waist + 0.03
    rows += [[(x * 0.92, f, floor + max(0.0, z - floor) * 0.93) for x, _, z in rows[-1]] for f in (BROW, BACK)]
    n, outside = len(rows[0]), len(kept) - 1
    solid(m, rows, lambda i, j: pick((kept[i] + kept[i + 1]) / 2, min(j, n - 1 - j)) if i < outside else DARK)


def cargo(m):
    """The bed, and the walls round it with their frames and tanks. All of it
    stays under the cut and inside the skin of the van."""
    m.box((-2.02, -1.60, BED - 0.12), (2.02, 5.75, BED), f"{R}.bed.paint", 0.02)
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.94, s * 2.86))
        m.box((x0, -1.60, 0.10), (x1, 5.98, RIM - 0.10), PAINT_, 0.03)
        x0, x1 = sorted((s * 2.02, s * 2.84))
        m.box((x0, -2.62, RIM - 0.14), (x1, 5.94, RIM - 0.07), DARK, 0)
        # Beside the cab, between its side and the skin.
        x0, x1 = sorted((s * 2.30, s * 2.84))
        m.box((x0, -2.62, 1.0), (x1, -1.55, RIM - 0.10), DARK, 0.02)
        # A rail along each edge, ribs across, and tanks and pipes between.
        for x in (1.98, 2.80):
            m.tube([(s * x, -1.55, RIM - 0.06), (s * x, 5.90, RIM - 0.06)], 0.05, PAINT_ if x < 2 else FRAME, 6)
        for k in range(9):
            y = lerp(-1.45, 5.75, k / 8)
            x0, x1 = sorted((s * 2.00, s * 2.82))
            m.box((x0, y - 0.05, RIM - 0.10), (x1, y + 0.05, RIM + 0.01), FRAME, 0.02)
        for k in range(8):
            y = lerp(-1.0, 5.3, k / 7)
            if k % 2:
                x0, x1 = sorted((s * 2.16, s * 2.62))
                m.box((x0, y - 0.26, RIM - 0.10), (x1, y + 0.22, RIM + 0.02), FRAME, 0.04)
            else:
                m.lathe([(y - 0.30, 0.14), (y + 0.26, 0.14)], COPPER, at=(s * 2.36, 0, RIM - 0.10), sides=10)
        m.tube([(s * 2.64, -1.5, RIM - 0.05), (s * 2.64, 5.8, RIM - 0.05)], 0.035, COPPER, 5)
    # Front wall behind the cab, and the sill of the rear doors.
    m.box((-2.10, -2.33, 1.0), (2.10, -1.50, RIM - 0.02), PAINT_, 0.03)
    m.box((-2.10, 5.62, 0.6), (2.10, 5.98, RIM - 0.04), PAINT_, 0.03)


def build():
    upholstery(R)
    material(FRAME, 0x666A70, 0.48, 0.65, vary=(0x3E4147, 2, 0.7), wear=(0xA4AAB2, 0.5), grime=(STYLE["grime"], 0.5), bevel=0.03)
    material(COPPER, 0x8C4C28, 0.36, 0.8, vary=(0x5C3018, 4, 0.6), wear=(0xC88A5A, 0.4), bevel=0.03)
    material(f"{R}.bed.paint", 0x3CD24A, 0.5, 0.0, vary=(0x2FB03C, 2, 0.6), grime=(STYLE["grime"], 0.3), bevel=0)
    made = rebuild(full, R, cabin=open_cab)

    m = Mesh("cab")
    floor, red = 1.93, f"{R}.seat.suit"
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.28, s * 1.58))
        m.box((x0, -3.22, floor - 0.06), (x1, -2.62, floor + 0.26), red, 0.09)
        m.box((x0, -2.78, floor + 0.12), (x1, -2.46, 2.72), red, 0.09, taper=lambda p: (p.x, p.y + 0.10 * (p.z - floor), p.z))
        m.box((s * 0.93 - 0.30, -2.66, 2.66), (s * 0.93 + 0.30, -2.42, 2.94), red, 0.08)
    # Wheel on its column, and the lever between the seats.
    m.tube([(0.93, -3.34, floor - 0.04), (0.93, -3.16, 2.30)], 0.05, DARK, 6)
    m.lathe([(-3.18, 0.30), (-3.12, 0.30)], DARK, at=(0.93, 0, 2.32), sides=14)
    m.tube([(0, -3.05, floor - 0.04), (0, -3.12, 2.30)], 0.04, TRIM, 6)
    m.ball((0, -3.12, 2.34), 0.08, DARK, 8, 6)
    bay = Mesh("cargo")
    cargo(bay)
    bake([*made, m.object(), bay.object()], 1024, occlusion=2)


MODELS = {R: (build, {
    "kind": "prop", "space": "city", "status": "pilot", "covers": [f"23F{k}" for k in range(3, 44)],
    "inferred": ["underside", "rear doors and bumper", "the cab behind its seats", "what the cargo walls hold"]})}
