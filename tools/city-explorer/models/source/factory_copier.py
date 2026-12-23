"""The office photocopier, straight from the assembly line. The operator stands
at +X; originals wait on one side and copies come out on the other."""

from appliance_parts import *

USES = SHARED
HIGH = 0.93


def build():
    look = Goods("factory-copier")
    shell = look.paint("shell", 0xE4E4EA, 0.32)
    panel = look.paint("panel", 0xCCCED4, 0.36)
    dark = look.matte("recess", 0x3A3838)
    tray = look.matte("tray", 0x5C686A, 0.5)
    chrome = look.metal("roller", 0x9AA6AC, 0.22)
    sheet = look.paint("paper", 0xF2F2EE, 0.8)
    m = start("copier")
    # Shallower than drawn: it stands cornerwise, and walls take 3 units of its tile.
    m.xf = m.xf @ Matrix.Diagonal((0.87, 0.72, HIGH, 1))
    for x in (-7.1, 7.1):
        for y in (-6.4, 6.4):
            m.lathe([(BELT / HIGH, 1.05), (h(4.8), 1.05)], panel, axis="z", at=(x, y, 0), sides=8, caps=False)
    shape = lambda z, Z, i, mat, e=0.35: stack(m, mat, [(h(z), 10 - i, 9.4 - i, 2.2), (h(Z) - e, 10 - i, 9.4 - i, 2.2), (h(Z), 10 - i - e, 9.4 - i - e, 2)], n=3)
    ring = lambda z, Z, i: stack(m, dark, [(h(z), 10 - i, 9.4 - i, 2), (h(Z), 10 - i, 9.4 - i, 2)], n=2, caps=(False, False))
    shape(4.6, 7.8, 0, shell)
    ring(7.7, 8.2, 0.6)
    shape(8.1, 9.9, 0.4, shell)
    ring(9.8, 10.2, 0.9)
    shape(10.1, 11.1, 0.5, shell, 0.5)
    # Two hinges at the back of the lid and a grip at the front.
    for y in (-5, 5):
        m.lathe([(y - 1.2, 0.6), (y + 1.2, 0.6)], chrome, axis="y", at=(-9.5, 0, h(10.05)), sides=8)
    block(m, (9.2, -2.6, h(10.35)), (9.95, 2.6, h(10.75)), panel)
    # The console leans out over the paper drawers.
    m.prism([(8.6, h(7.7)), (10.7, h(7.7)), (10.9, h(7.9)), (10.9, h(8.2)), (9, h(9.75)), (8.6, h(9.75))], -7, 7, panel, axis="y", bevel=0.15)
    a, b = Vector((10.9, 0, h(8.2))), Vector((9, 0, h(9.75)))
    with moved(m, (a + b) / 2, (math.degrees(math.atan2(b.z - a.z, a.x - b.x)), "Y")):
        block(m, (-1.35, -6.4, -0.1), (1.3, 6.4, 0.12), tray)
        block(m, (-1, -5.9, 0), (1, -1.6, 0.28), look.lens("screen", 0x1E5C54))
        for k in range(6):
            key(m, (-0.6, 0.6)[k // 3], 1 + k % 3 * 1.9, 0.1, 0.42, 0.6, 0.4, look.paint("start", 0x0C9E38, 0.3) if k == 2 else look.paint("stop", 0xCB1C0C, 0.3) if k == 5 else sheet)
    # Two paper drawers with a grip pocket under a lip.
    block(m, (9.7, -7.3, h(4.95)), (10.1, 7.3, h(7.3)), dark)
    for z in (5.05, 6.2):
        block(m, (9.9, -7.1, h(z)), (10.4, 7.1, h(z + 0.98)), panel)
        block(m, (10.3, -2.2, h(z + 0.15)), (10.46, 2.2, h(z + 0.5)), dark)
        block(m, (10.3, -2.4, h(z + 0.5)), (10.8, 2.4, h(z + 0.7)), panel)
    # Louvres at the back.
    block(m, (-10.15, -5.2, h(5.2)), (-9.8, 5.2, h(7.2)), dark)
    for k in range(4):
        block(m, (-10.45, -5, h(5.3 + k * 0.48)), (-10, 5, h(5.5 + k * 0.48)), shell)
    # Copies slide out of a dark mouth past two rollers onto a sloping tray.
    block(m, (-5.6, 9.1, h(6)), (5.6, 9.62, h(9.3)), panel)
    block(m, (-5, 9.5, h(6.3)), (5, 9.72, h(8.9)), dark)
    for z in (7.3, 8.3):
        m.lathe([(-4.8, 0.42), (4.8, 0.42)], chrome, axis="x", at=(0, 9.75, h(z)), sides=8)
    with moved(m, (0, 10.6, h(6.75)), (36, "X")):
        block(m, (-5, -1.7, -0.5), (5, 1.7, 0), tray)
        for x in (-5, 4.6):
            block(m, (x, -1.7, 0), (x + 0.4, 1.7, 0.8), tray)
        block(m, (-4.2, -1.5, 0), (4.2, 1.3, 0.45), sheet)
    # Originals wait in the raised tray between two guides.
    with moved(m, (0, -9.7, h(12)), (-55, "X")):
        block(m, (-5, -2.9, -0.2), (5, 2.9, 0.2), tray)
        block(m, (-4.2, -2.5, 0.2), (4.2, 2.6, 0.55), sheet)
        for x in (-4.9, 4.3):
            block(m, (x, -1.6, 0.2), (x + 0.6, 1, 1), chrome)
    finish(m)


MODELS = {"factory-copier": prop(build, "21F164", "rear louvres", "paper drawers' interior")}
