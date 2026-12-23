"""Desk phones: an arched body on a flared foot, with a white handset hung under
the arch. Two of them carry a framed screen on an arm behind."""

from appliance_parts import *

USES = SHARED


def phone(name, body, frame=None):
    def build():
        look = Goods(name)
        shell = look.paint("body", body, 0.3)
        white = look.paint("handset", 0xEFEFEF, 0.24)
        m = start("phone")
        foot = lambda w, y, Y, z: [(-w * 0.6, y, z), (w * 0.6, y, z), (w, y + 1, z), (w, Y - 1, z), (w * 0.6, Y, z), (-w * 0.6, Y, z), (-w, Y - 1, z), (-w, y + 1, z)]
        loft(m, shell, [foot(4.3, -3.9, 4.6, 0), foot(4.3, -3.9, 4.6, 0.65), foot(3, -3.6, 3.4, h(0.95)), foot(2.1, -3.5, 0.6, h(1.7))])
        path = [Vector((0, y, h(z))) for y, z in ((-2.3, 1.1), (-2.8, 3), (-2.3, 4.7), (-0.8, 5.7), (1.2, 5.9), (2.9, 5.5), (3.8, 4.8))]
        rows = []
        for k, p in enumerate(path):
            d = (path[min(k + 1, 6)] - path[max(k - 1, 0)]).normalized()
            out, t, w = Vector((0, -d.z, d.y)), 1.25 - 0.09 * k, 2.15 - 0.05 * k
            rows.append([p + Vector((x, 0, 0)) + out * (s * t) for x, s in ((-w, 0.5), (0.6 - w, 1), (w - 0.6, 1), (w, 0.5), (w, -1), (-w, -1))])
        loft(m, shell, rows)
        m.lathe([(h(1.5), 1), (h(2), 1.25), (h(2.5), 0.8), (h(3.9), 0.8), (h(4.4), 1.25), (h(4.9), 1)], white, axis="z", at=(0, 1.5, 0), sides=10)
        block(m, (-1.3, -1.6, h(1.2)), (1.3, 0.6, h(1.6)), look.matte("cradle", 0x282020))
        if frame:
            m.tube([(1.8, -3, 1.3), (2.4, -4.8, 2), (2.4, -5.8, h(2.6)), (1.4, -5.8, h(4.2)), (0, -5.5, h(5))], 0.42, look.metal("arm", 0x8C8C8C), sides=6)
            with moved(m, (0, -5, h(6.5)), (9, "X")):
                rim = look.paint("frame", frame, 0.3)
                m.box((-4.1, -0.5, -4.4), (4.1, 0.5, 4.4), rim, 0.25)
                block(m, (-3.4, 0.4, -3.7), (3.4, 0.62, 3.7), look.lens("screen", 0x2C2C2C))
        finish(m, 512 if frame else 256)
    return build


HIDDEN = ("rear", "what the object is")
MODELS = {
    "arch-phone-brown": prop(phone("arch-phone-brown", 0x4A2A16), "21F216", *HIDDEN),
    "arch-phone-cream": prop(phone("arch-phone-cream", 0xBEBA9A), "21F217", *HIDDEN),
    "arch-phone-gray": prop(phone("arch-phone-gray", 0x8E8E8E, 0xBEBEBE), "21F218", *HIDDEN),
    "arch-phone-tan": prop(phone("arch-phone-tan", 0xBA9669, 0xF3AA55), "21F219", *HIDDEN),
}
