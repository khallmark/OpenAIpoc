"""Gun pods: one silver body with a laser, a plasma or a 40mm barrel, single or
in pairs (plates V01 to V04 and the defence arrays; VEHEQUIP icons 0 to 3, 8,
16 and 17). The origin is the mount on top; the pod hangs below it."""

from equipment_parts import *

USES = ["equipment_parts.py"]


def body(m, M, front, back, r, c, sides=22):
    """The barrel-shaped housing. front and back are forward distances."""
    L = front - back
    at = lambda t: -(front - t * L)
    m.lathe([(at(0), r * 0.70), (at(0.005), r * 0.78), (at(0.03), r * 0.84), (at(0.18), r * 0.94), (at(0.45), r), (at(0.78), r * 0.98), (at(0.925), r * 0.92),
             (at(0.935), r * 0.80), (at(0.94), r * 0.80), (at(0.945), r * 0.86), (at(0.99), r * 0.85), (at(1.0), r * 0.78)], M.shell, at=c, sides=sides, flow=1)
    # Stepped tail with a black plug, as on the plates.
    m.lathe([(at(0.995), r * 0.70), (at(1.012), r * 0.66), (at(1.012), r * 0.46), (at(1.0), r * 0.44), (at(1.0), r * 0.40, M.black), (at(1.02), r * 0.36, M.black), (at(1.02), 0.0, M.black)], M.steel, at=c, sides=sides, caps=False, flow=1)
    for s in (-1, 1):
        for t, turn, k in ((0.19, -10, 0.93), (0.77, 34, 0.97), (0.77, -32, 0.97)):
            bolt(m, M.black, (r * k, front - t * L, c[2]), r * 0.145, turn, r * 0.02, 12, s)
            bolt(m, M.steel, (r * k, front - t * L, c[2]), r * 0.11, turn, r * 0.08, 10, s)
        keep = m.xf.copy()
        base = Matrix.Translation((0, 0, c[2]))
        # Name plate, and the comb of cooling fins above it.
        m.xf = base @ Matrix.Rotation(s * math.radians(24), 4, "Y")
        lo, hi = sorted((s * r * 0.90, s * r * 1.012))
        m.box((lo, at(0.29), -r * 0.15), (hi, at(0.55), r * 0.15), M.nameplate, 0)
        m.xf = base @ Matrix.Rotation(-s * math.radians(10), 4, "Y")
        lo, hi = sorted((s * r * 0.92, s * r * 1.04))
        m.box((lo, at(0.41), -r * 0.03), (hi, at(0.66), r * 0.03), M.steel, 0)
        for k in range(5):
            t = 0.43 + k * 0.05
            m.box((lo, at(t), -r * 0.16), (hi, at(t + 0.014), r * 0.13), M.steel, 0)
        m.xf = keep


def laser(m, M, tip, front, r, c):
    """Thin silver barrel guided by a bracket in front of three rods."""
    L = tip - front
    y = lambda t: -(front + t * L)
    m.lathe([(y(-0.08), r * 0.62), (y(0.07), r * 0.62), (y(0.075), r * 0.45)], M.black, at=c, sides=14)
    # Two rods above end early; the pair below carries the guide plate.
    for x, z, t in ((0.34, 0.42, 0.40), (-0.34, 0.42, 0.33), (0.34, -0.42, 0.47), (-0.34, -0.42, 0.47)):
        m.lathe([(y(0.0), r * 0.10), (y(t), r * 0.10)], M.black, at=(c[0] + x * r, 0, c[2] + z * r), sides=6)
    m.box((c[0] - r * 0.44, y(0.50), c[2] - r * 0.54), (c[0] + r * 0.44, y(0.46), c[2] + r * 0.30), M.black, r * 0.06)
    m.lathe([(y(0.05), r * 0.10), (y(0.09), r * 0.26), (y(0.15), r * 0.26), (y(0.18), r * 0.12)], M.black, at=c, sides=10, caps=False)
    m.lathe([(y(0.05), r * 0.125), (y(0.80), r * 0.125)], M.chrome, at=c, sides=10)
    m.lathe([(y(0.78), r * 0.13), (y(0.785), r * 0.21), (y(0.99), r * 0.21), (y(1.0), r * 0.18), (y(1.0), r * 0.12), (y(0.97), r * 0.115)], M.black, at=c, sides=12, caps=False)
    m.lathe([(y(0.975), r * 0.12), (y(0.97), 0.0)], M.beam, at=c, sides=10, caps=False, flow=-1)


def plasma(m, M, tip, front, r, c):
    """Ribbed black tube out of a cone clasped by four bright strips."""
    L = tip - front
    y = lambda t: -(front + t * L)
    m.lathe([(y(-0.05), r * 0.66), (y(0.03), r * 0.70), (y(0.10), r * 0.78), (y(0.15), r * 0.70), (y(0.34), r * 0.34), (y(0.40), r * 0.27)], M.black, at=c, sides=16)
    for i in range(4):
        keep = m.xf.copy()
        m.xf = Matrix.Translation(c) @ Matrix.Rotation(TAU / 8 + i * TAU / 4, 4, "Y")
        m.prism([(y(0.04), r * 0.60), (y(0.08), r * 0.90), (y(0.17), r * 0.84), (y(0.36), r * 0.40), (y(0.36), r * 0.20)], -r * 0.05, r * 0.05, M.black, bevel=0)
        m.xf = Matrix.Translation(c) @ Matrix.Rotation(i * TAU / 4, 4, "Y")
        m.prism([(y(0.17), r * 0.58), (y(0.17), r * 0.72), (y(0.37), r * 0.37), (y(0.37), r * 0.25)], -r * 0.07, r * 0.07, M.chrome, bevel=0)
        m.xf = keep
    ribs = [(y(0.38), r * 0.21)]
    for k in range(6):
        t = 0.45 + k * 0.055
        ribs += [(y(t), r * 0.21), (y(t + 0.008), r * 0.29), (y(t + 0.022), r * 0.29), (y(t + 0.03), r * 0.21)]
    m.lathe(ribs + [(y(0.99), r * 0.21), (y(1.0), r * 0.18), (y(1.0), r * 0.11), (y(0.96), r * 0.10)], M.black, at=c, sides=12, caps=False)
    m.lathe([(y(0.965), r * 0.11), (y(0.96), 0.0)], M.plasma, at=c, sides=10, caps=False, flow=-1)


def cannon(m, M, tip, front, r, c):
    """Six bright barrels in a vented black sleeve, bound near the muzzle."""
    L = tip - front
    y = lambda t: -(front + t * L)
    m.lathe([(y(-0.05), r * 0.70), (y(0.30), r * 0.70), (y(0.31), r * 0.60), (y(0.50), r * 0.60), (y(0.52), r * 0.50)], M.black, at=c, sides=16)
    # Vents round the sleeve and the feed that wraps the barrels.
    for i in range(8):
        a = i * TAU / 8
        for t in (0.05, 0.17):
            m.lathe([(y(t), r * 0.12), (y(t + 0.085), r * 0.12)], M.graphite, at=(c[0] + r * 0.64 * cos(a), 0, c[2] + r * 0.64 * sin(a)), sides=5)
    rotor = Mesh("rotor")
    for i in range(6):
        a = i * TAU / 6
        rotor.lathe([(y(0.45), r * 0.17), (y(1.0), r * 0.17), (y(1.0), r * 0.10), (y(0.93), r * 0.09), (y(0.93), 0.0)], M.chrome, at=(r * 0.34 * cos(a), 0, r * 0.34 * sin(a)), sides=8, caps=False, flow=-1)
    m.lathe([(y(0.50), r * 0.18), (y(0.94), r * 0.18)], M.black, at=c, sides=6)
    m.lathe([(y(0.84), r * 0.50), (y(0.84), r * 0.62), (y(0.95), r * 0.62), (y(0.95), r * 0.50), (y(0.84), r * 0.50)], M.black, at=c, sides=16, caps=False, flow=-1)
    # A band lies on the barrels and widens from the sleeve to the ring.
    rows = []
    for t, half in ((0.49, 38), (0.58, 42), (0.68, 55), (0.78, 82), (0.86, 118)):
        turn = [math.radians(90 + half * (1 - k / 4)) for k in range(9)]
        rows.append([m.v((c[0] + d * r * cos(a), y(t), c[2] + d * r * sin(a))) for d, arc in ((0.585, turn), (0.49, reversed(turn))) for a in arc])
    m.grid(rows, M.black, wrap=True, flip=True)
    m.cap(rows[0], M.black, flip=False)
    m.cap(rows[-1], M.black, flip=True)
    cluster = rotor.object()
    cluster.location = c
    return cluster


def gun(p, barrel, light, tip, front, back, r, pitch=0.0):
    def make():
        M = coat(p, "steel", "black", "chrome", "graphite", *([light] if light else []))
        c = (0, 0, -r - 0.33)
        at = lambda t: -(front - t * (front - back))
        # The long hatch over the cooling comb and the ring behind it.
        M.shell = worked(p, "shell", "steel", panel(at(0.05), at(0.74), 13, 52, r, c[2], 0.010), seam(at(0.88), 0.008), rivets(at(0.905), 18, r * 0.93, r * 0.03, c[2]), custom=None, wear=None)
        material(f"{p}.nameplate.paint", 0xF2F3F6, 0.5, 0.0, bevel=0)
        M.nameplate = f"{p}.nameplate.paint"
        m = Mesh(p)
        m.name = "gun_l" if pitch else p
        body(m, M, front, back, r, c, 28 if pitch else 36)
        rotor = barrel(m, M, tip, front, r, c)
        ob = m.object()
        parts = [ob]
        if rotor:
            parts.append(rotor)
        k = Mesh("saddle")
        mid = (front + back) / 2
        if pitch:
            k.box((-pitch / 2 - 0.12, -mid - 0.30, c[2] + r * 0.55), (pitch / 2 + 0.12, -mid + 0.30, -0.16), M.graphite, 0.05)
            k.box((-0.22, -mid - 0.42, -0.24), (0.22, -mid + 0.42, 0.0), M.black, 0.05)
        else:
            saddle(k, M.black, mid + 0.30 * (front - back), mid - 0.30 * (front - back), deep=0.33 + r * 0.25)
        parts.append(k.object())
        if pitch:
            # Both guns share one map, so the bridge may not shade the first.
            ob.location.z = 50
        finish(parts, (r * 0.34 if rotor else 0, -tip, c[2]))
        if pitch:
            ob.location = pitch / 2, 0, 0
            place(ob, "gun_r", (-pitch / 2, 0, 0))
    return make


MODELS = {
    "lancer-7000": (gun("lancer-7000", laser, "beam", 2.92, 1.12, -2.85, 0.62), pod([1, 4], "weapon", "LANCER_7000_LASER_GUN")),
    "bolter-4000": (gun("bolter-4000", laser, "beam", 2.19, 0.73, -2.19, 0.52), pod([1, 3], "weapon", "BOLTER_4000_LASER_GUN")),
    "40mm-auto-cannon": (gun("40mm-auto-cannon", cannon, None, 1.46, 0.18, -1.46, 0.43), pod([1, 2], "weapon", "40MM_AUTO_CANNON")),
    "rendor-plasma-gun": (gun("rendor-plasma-gun", plasma, "plasma", 1.46, 0.18, -1.46, 0.43), pod([1, 2], "weapon", "RENDOR_PLASMA_GUN")),
    "lineage-plasma-cannon": (gun("lineage-plasma-cannon", plasma, "plasma", 2.19, 0.36, -2.19, 0.62), pod([1, 3], "weapon", "LINEAGE_PLASMA_CANNON")),
    "laser-defense-array": (gun("laser-defense-array", laser, "beam", 1.46, 0.10, -1.46, 0.41, 0.96), pod([2, 2], "weapon", "LASER_DEFENSE_ARRAY", inferred=["bridge between the guns"])),
    "plasma-defense-array": (gun("plasma-defense-array", plasma, "plasma", 1.46, 0.10, -1.46, 0.41, 0.96), pod([2, 2], "weapon", "PLASMA_DEFENSE_ARRAY", inferred=["bridge between the guns"])),
}
