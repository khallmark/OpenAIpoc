"""A white marble man two floors tall, hands on his hips, who looks over his
right shoulder. He is the library's man, posed. The sprites face the camera, so
the back and the far side of the head are inferred."""

from statue_people_parts import *


def statue():
    R = "park-statue"
    look = lambda key: coat(f"{R}.{key}.plate", 0xEFEFF2, 0.26, vary=(0xDCD8EA, 0.12, 0.5), grime=(0x8E88B8, 0.7), bevel=0.05, grime_size=2.4)
    marble = look("marble")
    c = {k: marble for k in ("skin", "hair", "eye", "iris", "pupil")}
    skeleton()
    m = Suit("figure").on("l")
    skin_ = figure(MAN)
    trunk(m, skin_, marble, bare=True)
    hips(m, marble, 0.98, slim=0.92)
    h = Head(m, c, MAN, 3.35, 1.0, 0.1, 22.0, bare=True)
    h.hair(m, marble, lambda u, t: lerp(-0.12, 0.20 + 0.07 * strands(u, t), hairline(u, t, 0.80, 0.46, 0.17)), 13, 28)
    for s in "lr":
        arm(m, s, marble, 0.98, 0.97, rows=16, wrist=0.42, onto=skin_, hollow=False)
        hand(m, s, marble, 0.94)
        leg(m, s, marble, 1.02, rows=18)
        foot(m, s, marble, 1.0)
    body = posed(m, {
        "spine": (0, -3, 0), "chest": (-3, 4, -4), "neck": (0, 0, -16), "head": (2, 0, -26),
        "upperarm_l": (30, -25, -2), "forearm_l": (-93, 54, -75), "hand_l": (-43, -24, 10), "upperarm_r": (20, 23, 1), "forearm_r": (-92, -61, 79), "hand_r": (-41, 24, -9),
        "thigh_l": (-3, -6, 4), "shin_l": (4, 0, 0), "foot_l": (-1, 6, 8), "thigh_r": (-2, 7, -6), "shin_r": (3, 0, 0), "foot_r": (-1, -7, -34)}, 2.33, (1.35, 0.68, 0), 9000, 45, True, marble)
    finish(body, size=1024, angle=60, floors=2, occlusion=4)


USES = ["statue_parts.py", "statue_people_parts.py", "civilian_parts.py", "humanoid_parts.py"]
MODELS = {"park-statue": prop(statue, ["35F148", "35F149"], ["back", "face"])}
