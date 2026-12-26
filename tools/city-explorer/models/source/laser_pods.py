"""Laser pods with housing lengths measured from the UFOpaedia side views."""

from equipment_parts import *
from gun_pods import body, laser, gun, MODELS as family

USES = ["gun_pods.py", "equipment_parts.py"]


def back(front, tail):
    # body() adds a plug extending 2% beyond the shell. Keep its end fixed.
    return (tail + 0.02 * front) / 1.02


def defense():
    p = "laser-defense-array"
    tip, front, r, pitch = 1.46, 0.52, 0.41, 0.96
    rear = back(front, -1.4912)
    M = coat(p, "steel", "black", "chrome", "graphite", "beam")
    c = (0, 0, -r - 0.33)
    at = lambda t: -(front - t * (front - rear))
    # The long hatch over the cooling comb and the ring behind it.
    M.shell = worked(p, "shell", "steel", panel(at(0.05), at(0.74), 13, 52, r, c[2], 0.010), seam(at(0.88), 0.008), rivets(at(0.905), 18, r * 0.93, r * 0.03, c[2]), custom=None, wear=None)
    material(f"{p}.nameplate.paint", 0xF2F3F6, 0.5, 0.0, bevel=0)
    M.nameplate = f"{p}.nameplate.paint"
    m = Mesh(p)
    m.name = "gun_l"
    body(m, M, front, rear, r, c, 28)
    laser(m, M, tip, front, r, c)
    ob = m.object()
    parts = [ob]
    k = Mesh("saddle")
    mid = -0.68  # Original bridge station, independent of the new shell length.
    k.box((-pitch / 2 - 0.12, -mid - 0.30, c[2] + r * 0.55), (pitch / 2 + 0.12, -mid + 0.30, -0.16), M.graphite, 0.05)
    k.box((-0.22, -mid - 0.42, -0.24), (0.22, -mid + 0.42, 0.0), M.black, 0.05)
    parts.append(k.object())
    # Both guns share one map, so the bridge may not shade the first.
    ob.location.z = 50
    finish(parts, (0, -tip, c[2]))
    ob.location = pitch / 2, 0, 0
    place(ob, "gun_r", (-pitch / 2, 0, 0))


MODELS = {
    "lancer-7000": (gun("lancer-7000", laser, "beam", 2.92, 0.27, back(0.27, -2.9294), 0.62), family["lancer-7000"][1]),
    "laser-defense-array": (defense, family["laser-defense-array"][1]),
}
