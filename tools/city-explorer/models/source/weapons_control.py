"""Light, Medium and Heavy Weapons Control: one box used once, twice in line
or three times round a hub (plates V06, V07 and V08; VEHEQUIP icons 35-37).
The icons show the front, so they set width and height.

The origin is the middle of the underside."""

from equipment_parts import *

USES = ["equipment_parts.py"]
TALL = 0.925  # brings the box to the icon's 16 pixels
SNUG = 0.79  # size of the three boxes of the Heavy control


def box(M, lean):
    """Silver shell wrapped over the front and top of a dark octagonal core.
    lean leaves out chamfers and small fittings, for three boxes in one budget."""
    m = Mesh("module")
    edge = lambda b: 0 if lean else b
    m.xf = Matrix.Diagonal((1, 1, TALL, 1))
    # Side profile, (forward, up). The front face leans back.
    core = [(-0.62, 0.28), (-0.62, 1.0), (-0.36, 1.52), (0.42, 1.52), (0.72, 1.1), (0.80, 0.52), (0.50, 0.0), (-0.30, 0.0)]
    m.prism([(-f, z) for f, z in core], -0.56, 0.56, M.graphite, bevel=edge(0.05))
    m.prism([(-f, z) for f, z in ((-0.64, 0.30), (-0.52, 0.10), (-0.30, -0.02), (0.50, -0.02), (0.84, 0.42), (0.70, 0.46), (-0.60, 0.34))], -0.60, 0.60, M.black, bevel=0)
    shell = [(-0.36, 1.50), (-0.36, 1.58), (0.45, 1.58), (0.78, 1.12), (0.87, 0.52), (0.80, 0.40), (0.76, 0.50), (0.69, 1.08), (0.41, 1.50)]
    m.prism([(-f, z) for f, z in shell], -0.64, 0.64, M.steel, bevel=edge(0.03))
    for s in (-1, 1):
        # Rolled edges that frame the cheeks.
        lo, hi = sorted((s * 0.55, s * 0.64))
        m.prism([(-f, z) for f, z in ((-0.36, 1.58), (0.45, 1.58), (0.78, 1.12), (0.87, 0.52), (0.80, 0.40), (0.66, 0.52), (0.60, 1.04), (0.36, 1.42), (-0.36, 1.42))], lo, hi, M.steel, bevel=0)
    # Bowed grille with dark slots between bright bars, and the name plate below.
    m.xf = m.xf @ Matrix.Translation((0, -0.83, 0.82)) @ Matrix.Rotation(math.radians(-8), 4, "X")
    bow = lambda z: -0.045 - 0.075 * sin(pi * (z + 0.02) / 0.60)
    m.box((-0.47, -0.045, 0.0), (0.47, 0.03, 0.56), M.black, 0)
    for lo, hi in ((-0.02, 0.06), (0.51, 0.59)):
        m.box((-0.52, -0.10, lo), (0.52, 0.05, hi), M.chrome, edge(0.025))
    n = 9
    for i in range(n):
        x, w = -0.47 + i * 0.94 / (n - 1), 0.05 if i in (0, n - 1) else 0.038
        zs = [0.04 + 0.49 * k / 4 for k in range(5)]
        outline = [(bow(z), z) for z in zs] + [(0.02, z) for z in (zs[-1], zs[0])]
        m.prism(outline, x - w, x + w, M.chrome, bevel=0)
    m.box((-0.38, -0.050, -0.33), (0.38, 0.04, -0.08), M.steel, edge(0.015))
    m.box((-0.335, -0.066, -0.30), (0.335, 0.0, -0.11), M.label, 0)
    for x in () if lean else (-0.36, 0.36):
        for z in (-0.31, -0.10):
            m.ball((x, -0.055, z), 0.018, M.chrome, sides=6, rings=3)
    m.xf = Matrix.Diagonal((1, 1, TALL, 1))
    # Round cable connector on each cheek.
    for s in (-1, 1):
        m.lathe([(s * 0.50, 0.17), (s * 0.61, 0.17), (s * 0.61, 0.135), (s * 0.58, 0.13, M.black), (s * 0.58, 0.0)], M.steel, axis="x", at=(0, -0.10, 1.02), sides=12, caps=False, flow=s)
        for k in range(6):
            a, r = k * TAU / 6, 0.085
            m.lathe([(s * 0.575, 0.028), (s * 0.605, 0.0)], M.white, axis="x", at=(0, -0.10 + r * cos(a), 1.02 + r * sin(a)), sides=4, caps=False, flow=s)
    return m.object()


def strap(m, M, a, b, z, up=1):
    """Drilled plate bolted from one box to the next."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = b - a
    keep = m.xf.copy()
    m.xf = keep @ Matrix.Translation(a) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
    n = d.length
    m.box((0, -0.27, z), (n, 0.27, z + 0.045), M.steel, 0.015)
    top = z + 0.045 if up > 0 else z
    for x in (0.10, 0.42) + ((n - 0.42, n - 0.10) if up else ()):
        for y in (-0.18, 0.18):
            m.lathe([(top - up * 0.01, 0.05), (top + up * 0.08, 0.05), (top + up * 0.08, 0.0)], M.black, axis="z", at=(x, y, 0), sides=6, caps=False, flow=up)
    for i in range(3):
        for y in (-0.13, 0.0, 0.13):
            m.lathe([(top + up * 0.002, 0.045), (top + up * 0.004, 0.0)], M.black, axis="z", at=(n / 2 + (i - 1) * 0.14 + (0.07 if y == 0 else 0), y, 0), sides=8, caps=False, flow=up)
    m.xf = keep


def coupling(m, M, a, b):
    """Cable between two connectors, with its knurled collar in the middle."""
    a, b = Vector(a), Vector(b)
    m.tube([a, a.lerp(b, 0.5), b], 0.12, M.black, sides=10, caps=False)
    mid, d = a.lerp(b, 0.5), (b - a).normalized() * min(0.12, (b - a).length * 0.35)
    m.tube([mid - d, mid + d], 0.165, M.chrome, sides=16)


def control(p, count):
    def make():
        M = coat(p, "steel", "graphite", "black", "chrome", "white", "label")
        # Plain metal, with the joint between the shell's front and top and a hatch on each cheek.
        M.steel = worked(p, "shell", "steel", seam(-0.36, 0.010), custom=None, grime=(0x3A3B40, 0.45))
        M.graphite = worked(p, "cheek", "graphite", hatch((-0.34, 0.42), (0.42, 1.28), (1, 2)), custom=None)
        module, parts, homes = box(M, count == 3), [], [Matrix()]
        parts.append(module)
        top, low, line = 1.575 * TALL, -0.055, 1.02 * TALL
        if count > 1:
            m = Mesh("bracket")
            if count == 2:
                homes = [Matrix.Translation((s * 0.82, 0, 0)) for s in (1, -1)]
                strap(m, M, (-1.02, -0.02), (1.02, -0.02), top)
                strap(m, M, (-0.90, -0.02), (0.90, -0.02), low, -1)
                coupling(m, M, (-0.24, -0.10, line), (0.24, -0.10, line))
            else:
                # The boxes meet cheek to cheek, as in the Medium control.
                for k in range(3):
                    a = math.radians(120 * k - 90)
                    homes.append(Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((1.07, 0, 0)))
                    strap(m, M, (1.42 * cos(a), 1.42 * sin(a)), (0.0, 0.0), top + 0.004 * k)
                    coupling(m, M, (0.46 * cos(a) - 0.10 * -sin(a), 0.46 * sin(a) - 0.10 * cos(a), line), (0, 0, line))
                homes = homes[1:]
                m.lathe([(0.10, 0.20), (top, 0.20)], M.black, axis="z", sides=14)
            parts.append(m.object())
            if count == 3:
                # The icon fits all three into two cells, so they are smaller.
                for ob in parts:
                    ob.data.transform(Matrix.Scale(SNUG, 4))
                homes = [Matrix.Translation(h.to_translation() * SNUG) @ h.to_3x3().to_4x4() for h in homes]
            # All boxes share one map, so the bracket may not shade the first.
            module.location.z = 50
        finish_box(parts)
        module.matrix_world = homes[0]
        for k, home in enumerate(homes[1:]):
            place(module, f"module_{k + 2}").matrix_world = home
    return make


def finish_box(parts):
    bake(parts, 512, occlusion=0.6)
    socket("mount", (0, 0, 0), None, aim=(0, -1, 0))


MODELS = {
    f"{n}-weapons-control": (control(f"{n}-weapons-control", k), pod(cells, "general", f"{n.upper()}_WEAPONS_CONTROL", inferred=["back"]))
    for n, k, cells in (("light", 1, [1, 1]), ("medium", 2, [2, 1]), ("heavy", 3, [2, 2]))
}
