"""A flat printer: a wide lid over a slim body, with a dark paper tray on one
side and a pale one on the other."""

from appliance_parts import *

USES = SHARED


def build():
    look = Goods("sheet-printer")
    body = look.paint("body", 0xDDE0DC, 0.36)
    seam = look.matte("seam", 0x4A4444)
    well = look.matte("well", 0x4D4646, 0.6)
    paper = look.paint("paper", 0xA2AEAE, 0.6)
    m = start("printer")
    for x in (-6, 6):
        for y in (-5.2, 5.2):
            m.lathe([(BELT, 0.8), (0.7, 0.8)], seam, axis="z", at=(x, y, 0), sides=6)
    stack(m, body, [(0.5, 7.3, 6.7, 0.9), (0.9, 7.5, 6.9, 0.9), (3.2, 7.5, 6.9, 0.9)], caps=(True, True))
    stack(m, seam, [(3.1, 7.1, 6.5, 0.8), (3.8, 7.1, 6.5, 0.8)], caps=(False, False))
    stack(m, body, [(3.7, 7.5, 6.9, 1), (4.1, 7.8, 7.2, 1), (5.5, 7.8, 7.2, 1), (6.1, 7.1, 6.5, 0.9)])
    for s, mat in ((1, well), (-1, paper)):
        part = lambda x, a, z, X, b, Z, c: block(m, (x, min(s * a, s * b), z), (X, max(s * a, s * b), Z), c)
        part(-4.8, 6.5, 1.4, 4.8, 7, 3, seam)
        # The trays stop short of the railing that shares some tiles.
        part(-4.8, 6.8, 0.8, 4.8, 9.2, 1.3, mat)
        for x in (-5.2, 4.7):
            part(x, 6.8, 0.6, x + 0.5, 9.5, 2.1, body)
        part(-4.8, 9, 0.6, 4.8, 9.5, 2.1, body)
    # Two feed slots in the side and a status strip along the lid.
    for z in (1.3, 2.3):
        block(m, (7.3, -5.4, z), (7.56, 5.4, z + 0.45), paper)
    block(m, (-4.6, 7, 4.3), (4.6, 7.28, 5.1), paper)
    finish(m)


MODELS = {"sheet-printer": prop(build, "21F169 21F170", "underside", "rear side")}
