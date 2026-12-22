"""Who the people are: body, face, skin, hair and makeup of each person."""

SKIN = {
    # base, shadowed tone, blood, freckles
    "pale": {"base": 0xF0C9B0, "deep": 0xC08066, "flush": 0xD8796E, "freckle": 0xB57A5A},
    "rosy": {"base": 0xF2C6A8, "deep": 0xC47C5C, "flush": 0xDB7463, "freckle": 0xAD6A45},
    "tan": {"base": 0xD9A47E, "deep": 0x9C6040, "flush": 0xC4664C, "freckle": 0x8A5636},
    "brown": {"base": 0x9A6343, "deep": 0x5A3220, "flush": 0xA04A34, "freckle": 0x4A2A1A, "rough": 0.52},
    "dark": {"base": 0x6E4330, "deep": 0x3A2016, "flush": 0x7E3628, "freckle": 0x2E1810, "rough": 0.54},
    "ruddy": {"base": 0xE8B498, "deep": 0xB06A50, "flush": 0xCF5F4C, "freckle": 0xA8623F},
    "aged": {"base": 0xE3BCA2, "deep": 0xA87058, "flush": 0xC87262, "freckle": 0x9C6A4C},
    "gold": {"base": 0xDDB083, "deep": 0x9A643E, "flush": 0xC56A50, "freckle": 0x8A5636},
}



def tone(k, *more):
    """Muscle on single body parts, on top of the overall build."""
    parts = "arms/~-upperarm-muscle arms/~-upperarm-shoulder-muscle arms/~-lowerarm-muscle legs/~-upperleg-muscle legs/~-lowerleg-muscle stomach/stomach-tone torso/torso-muscle-dorsi".split()
    return {f"{p}-incr": k for p in parts} | dict(more)


PEOPLE = {
    # Cropped pale hair, slim and long-limbed.
    "civilian-female": {
        "sex": "female", "skin": "pale", "sprite": "nw1",
        "body": {"age": 0.02, "muscle": 0.62, "weight": 0.36, "height": 0.555, "cup": 0.46, "firm": 0.75, "ideal": 0.75, "race": (0.05, 0.10, 1)},
        "parts": {
            **tone(0.30), "torso/measure-shoulder-dist-decr": 0.5, "arms/~-upperarm-fat-decr": 0.4, "arms/measure-upperarm-circ-decr": 0.45, "arms/~-upperarm-shoulder-muscle-incr": 0, "legs/upperlegs-height-incr": 0.25, "legs/lowerlegs-height-incr": 0.25, "torso/measure-waist-circ-decr": 0.25,
            "expression/units/caucasian/mouth-corner-puller": 0.22, "head/head-fat-decr": 0.25, "neck/measure-neck-circ-decr": 0.35,
            "ears/~-ear-wing-decr": 0.5, "ears/~-ear-scale-decr": 0.3,
            "head/head-oval": 0.55, "head/head-scale-horiz-decr": 0.40, "chin/chin-width-decr": 0.50, "chin/chin-triangle": 0.2, "cheek/~-cheek-bones-incr": 0.50, "cheek/~-cheek-inner-decr": 0.25,
            "eyes/~-eye-scale-incr": 0.34, "eyes/~-eye-trans-in": 0.35, "eyes/~-eye-corner2-up": 0.25,
            "nose/nose-scale-horiz-decr": 0.55, "nose/nose-volume-decr": 0.35, "nose/nose-scale-vert-decr": 0.30, "nose/nose-point-up": 0.25, "nose/nose-width3-decr": 0.35, "nose/nose-hump-decr": 0.35, "nose/nose-point-width-decr": 0.3,
            "mouth/mouth-upperlip-volume-incr": 0.35, "mouth/mouth-lowerlip-volume-incr": 0.40, "mouth/mouth-upperlip-height-incr": 0.25, "mouth/mouth-angles-up": 0.30, "mouth/mouth-cupidsbow-incr": 0.3,
            "neck/neck-scale-horiz-decr": 0.25, "neck/measure-neck-height-incr": 0.2,
        },
        "look": {"seed": 11, "lips": 0xC4626A, "lip_strength": 0.72, "brow_color": 0x7A5A3A, "brow_strength": 0.9, "blush": 0.30, "shadow": 0xA88478, "shadow_strength": 0.4, "liner": 0.013, "ink": 0x2A1C18,
                 "brow": {"y": (7.472, 7.514, 7.476), "wide": 0.036, "full": 0.9}},
        "base": (0x6E7F8E, 0xE8ECEE),
        "cut": 0.30,
        "iris": (0x4E6A74, 0x8FA9AC),
        "hair": {"style": "pixie", "color": (0xD0BB92, 0xFFF6E2), "count": 5000, "width": 0.034, "seed": 4},
    },
    # Long black hair with a fringe, gold skin and dark eyes.
    "civilian-female-1": {
        "sex": "female", "skin": "gold", "sprite": "nw2",
        "body": {"age": 0.03, "muscle": 0.74, "weight": 0.46, "height": 0.57, "cup": 0.50, "firm": 0.72, "ideal": 0.7, "race": (0.12, 1, 0.35)},
        "parts": {
            **tone(0.50), "torso/measure-shoulder-dist-decr": 0.35, "arms/measure-upperarm-circ-decr": 0.25, "legs/upperlegs-height-incr": 0.25, "legs/lowerlegs-height-incr": 0.25, "torso/measure-waist-circ-decr": 0.25,
            "expression/units/caucasian/mouth-corner-puller": 0.22, "head/head-fat-decr": 0.25, "neck/measure-neck-circ-decr": 0.35,
            "ears/~-ear-wing-decr": 0.5, "ears/~-ear-scale-decr": 0.3,
            "head/head-oval": 0.45, "head/head-scale-horiz-decr": 0.20, "chin/chin-width-decr": 0.30, "chin/chin-height-decr": 0.15, "chin/chin-triangle": 0.25, "cheek/~-cheek-bones-incr": 0.40, "cheek/~-cheek-volume-incr": 0.15,
            "eyes/~-eye-scale-incr": 0.32, "eyes/~-eye-corner2-up": 0.50, "eyes/~-eye-trans-in": 0.30,
            "nose/nose-scale-horiz-decr": 0.30, "nose/nose-width3-decr": 0.30, "nose/nose-point-width-decr": 0.25, "nose/nose-volume-decr": 0.2, "nose/nose-hump-decr": 0.2,
            "mouth/mouth-upperlip-volume-incr": 0.50, "mouth/mouth-lowerlip-volume-incr": 0.55, "mouth/mouth-scale-horiz-decr": 0.10, "mouth/mouth-angles-up": 0.28, "mouth/mouth-upperlip-height-incr": 0.35,
            "neck/neck-scale-horiz-decr": 0.25,
        },
        "look": {"seed": 23, "lips": 0x9E2F3A, "lip_strength": 0.88, "lip_rough": 0.24, "brow_color": 0x1C1310, "blush": 0.26, "shadow": 0x7A3E30, "shadow_strength": 0.5, "liner": 0.015, "wing": 0.07, "ink": 0x0E0A0A,
                 "brow": {"y": (7.462, 7.514, 7.486), "wide": 0.040, "peak": 0.70}},
        "base": (0x2B2D35, 0xA9803E),
        "cut": 0.44,
        "iris": (0x2A150C, 0x6B3C1E),
        "hair": {"style": "long", "over_ears": True, "color": (0x0C090B, 0x2E2628), "count": 5200, "width": 0.042, "seed": 6},
    },
    # Copper waves and freckles, fuller figure.
    "civilian-female-2": {
        "sex": "female", "skin": "rosy", "sprite": "nw3",
        "body": {"age": 0.05, "muscle": 0.54, "weight": 0.80, "height": 0.525, "cup": 0.86, "firm": 0.62, "ideal": 0.7, "race": (0.05, 0.05, 1)},
        "parts": {
            **tone(0.12), "torso/measure-shoulder-dist-decr": 0.45, "arms/~-upperarm-fat-decr": 0.25, "arms/measure-upperarm-circ-decr": 0.35, "arms/~-upperarm-shoulder-muscle-incr": 0, "legs/upperlegs-height-incr": 0.25, "legs/lowerlegs-height-incr": 0.25, "torso/measure-waist-circ-decr": 0.45, "torso/measure-hips-circ-incr": 0.55, "legs/~-upperleg-fat-incr": 0.35, "buttocks/buttocks-volume-incr": 0.3,
            "expression/units/caucasian/mouth-corner-puller": 0.22, "head/head-fat-decr": 0.25, "neck/measure-neck-circ-decr": 0.35,
            "ears/~-ear-wing-decr": 0.5, "ears/~-ear-scale-decr": 0.3,
            "head/head-oval": 0.25, "head/head-scale-horiz-decr": 0.25, "chin/chin-width-decr": 0.25, "chin/chin-height-decr": 0.30, "cheek/~-cheek-volume-incr": 0.12, "cheek/~-cheek-bones-incr": 0.35, "chin/chin-cleft-decr": 0.3,
            "eyes/~-eye-scale-incr": 0.42, "eyes/~-eye-height2-incr": 0.10, "eyes/~-eye-trans-in": 0.35,
            "nose/nose-scale-horiz-decr": 0.50, "nose/nose-scale-vert-decr": 0.35, "nose/nose-point-up": 0.45, "nose/nose-volume-decr": 0.4, "nose/nose-point-width-decr": 0.3, "nose/nose-curve-concave": 0.35, "nose/nose-width3-decr": 0.25,
            "mouth/mouth-upperlip-volume-incr": 0.35, "mouth/mouth-lowerlip-volume-incr": 0.45, "mouth/mouth-angles-up": 0.45, "mouth/mouth-dimples-in": 0.4, "mouth/mouth-scale-horiz-incr": 0.12,
        },
        "look": {"seed": 37, "lips": 0xCC4B3C, "lip_strength": 0.78, "brow_color": 0x6C3216, "blush": 0.42, "freckles": 0.8, "shadow": 0xB0694A, "shadow_strength": 0.35, "liner": 0.013, "ink": 0x2C1710,
                 "brow": {"y": (7.476, 7.520, 7.466), "wide": 0.040, "peak": 0.58}},
        "base": (0x2F5B52, 0xE9D9B8),
        "cut": 0.14,
        "iris": (0x36492A, 0x83874A),
        "hair": {"style": "waves", "over_ears": True, "color": (0x5A1E0C, 0xC4622C), "count": 5200, "width": 0.040, "seed": 8},
    },
    # The seven other builds.
    "strong-woman": {
        "sex": "female", "skin": "brown", "sprite": "xcom1",
        "body": {"age": 0.08, "muscle": 0.95, "weight": 0.46, "height": 0.545, "cup": 0.42, "firm": 0.80, "ideal": 0.6, "race": (1, 0.05, 0.25)},
        "parts": {
            **tone(0.70), "legs/upperlegs-height-incr": 0.25, "legs/lowerlegs-height-incr": 0.25, "torso/measure-waist-circ-decr": 0.15,
            "expression/units/african/mouth-corner-puller": 0.15, "head/head-oval": 0.4, "ears/~-ear-wing-decr": 0.5, "ears/~-ear-scale-decr": 0.3,
            "chin/chin-width-decr": 0.15, "cheek/~-cheek-bones-incr": 0.6, "eyes/~-eye-scale-incr": 0.30, "eyes/~-eye-corner2-up": 0.35, "eyes/~-eye-trans-in": 0.2,
            "nose/nose-scale-horiz-decr": 0.30, "nose/nose-volume-decr": 0.2, "mouth/mouth-lowerlip-volume-incr": 0.35, "mouth/mouth-upperlip-volume-incr": 0.35, "neck/neck-scale-horiz-decr": 0.1,
        },
        "look": {"seed": 41, "lips": 0x8A3F38, "lip_strength": 0.75, "brow_color": 0x120C0A, "blush": 0.18, "shadow": 0x4A2418, "shadow_strength": 0.35, "liner": 0.012, "ink": 0x0A0706,
                 "brow": {"y": (7.462, 7.520, 7.480), "wide": 0.042}},
        "base": (0x59606A, 0xD9A441), "cut": 0.62, "iris": (0x1E100A, 0x54301A),
        "hair": {"style": "coils", "color": (0x0B0807, 0x2C211C), "count": 6500, "width": 0.026, "seed": 12},
    },
    "older-woman": {
        "sex": "female", "skin": "aged", "sprite": "rw3",
        "body": {"age": 0.66, "muscle": 0.40, "weight": 0.52, "height": 0.52, "cup": 0.55, "firm": 0.35, "ideal": 0.35, "race": (0.05, 0.05, 1)},
        "parts": {
            "legs/upperlegs-height-incr": 0.2, "legs/lowerlegs-height-incr": 0.2, "arms/measure-upperarm-circ-decr": 0.2, "torso/measure-shoulder-dist-decr": 0.3,
            "expression/units/caucasian/mouth-corner-puller": 0.25, "cheek/~-cheek-bones-incr": 0.5, "eyes/~-eye-scale-incr": 0.30, "eyes/~-eye-trans-in": 0.25, "ears/~-ear-wing-decr": 0.4,
            "mouth/mouth-lowerlip-volume-incr": 0.25, "mouth/mouth-upperlip-volume-incr": 0.30, "nose/nose-scale-horiz-decr": 0.3,
        },
        "look": {"seed": 53, "lips": 0xB0525A, "lip_strength": 0.7, "brow_color": 0x7C6E66, "brow_strength": 0.75, "blush": 0.30, "lines": 0.45, "shadow": 0x9A7C78, "shadow_strength": 0.3, "liner": 0.010, "ink": 0x2C2422,
                 "brow": {"y": (7.468, 7.512, 7.466), "wide": 0.034, "full": 0.8}},
        "base": (0x7A4358, 0xE8D5D8), "cut": 0.10, "iris": (0x4A5A66, 0x8FA0A8),
        "hair": {"style": "waves", "over_ears": True, "color": (0x8E8A88, 0xF0EEEA), "count": 5200, "width": 0.040, "seed": 14},
    },
    "lean-man": {
        "sex": "male", "skin": "tan", "sprite": "nm1",
        "body": {"age": 0.03, "muscle": 0.64, "weight": 0.22, "height": 0.52, "ideal": 0.6, "race": (0.1, 0.15, 1)},
        "parts": {**tone(0.30), "head/head-oval": 0.4, "chin/chin-prominent-incr": 0.2, "chin/chin-width-decr": 0.15, "ears/~-ear-wing-decr": 0.5, "eyes/~-eye-scale-incr": 0.15, "nose/nose-scale-horiz-decr": 0.25, "mouth/mouth-lowerlip-volume-incr": 0.2, "expression/units/caucasian/mouth-corner-puller": 0.12},
        "look": {"seed": 61, "lips": 0xB06A58, "lip_strength": 0.40, "lip_rough": 0.42, "brow_color": 0x2A1A10, "blush": 0.14, "liner": 0.005, "stubble": 0.16, "brow": {"y": (7.450, 7.490, 7.462), "wide": 0.052, "full": 1.2}},
        "lash": 0.55, "base": (0x5A6470, 0xD8DDE0), "cut": 0.48, "iris": (0x2E1D12, 0x7A5230),
        "hair": {"style": "crop", "color": (0x23160E, 0x6A4628), "count": 6000, "width": 0.032, "seed": 16},
    },
    "average-man": {
        "sex": "male", "skin": "dark", "sprite": "nm2",
        "body": {"age": 0.10, "muscle": 0.62, "weight": 0.50, "height": 0.472, "ideal": 0.5, "race": (1, 0.02, 0.12)},
        "parts": {**tone(0.25), "head/head-square": 0.15, "ears/~-ear-wing-decr": 0.4, "eyes/~-eye-scale-incr": 0.18, "nose/nose-scale-horiz-decr": 0.15, "expression/units/caucasian/mouth-corner-puller": 0.15, "mouth/mouth-lowerlip-middle-up": 0.35},
        "look": {"seed": 67, "lips": 0x7A4038, "lip_strength": 0.45, "lip_rough": 0.40, "brow_color": 0x0C0706, "blush": 0.08, "liner": 0.005, "stubble": 0.30, "brow": {"y": (7.448, 7.488, 7.458), "wide": 0.052, "full": 1.2}},
        "lash": 0.55, "base": (0x2F4E7A, 0xCBD5E4), "cut": 0.26, "iris": (0x1C0F0A, 0x4A2A18),
        "hair": {"style": "buzz", "color": (0x0A0706, 0x241A16), "count": 14000, "width": 0.026, "seed": 18},
    },
    "muscular-man": {
        "sex": "male", "skin": "gold", "sprite": "xcom1",
        "body": {"age": 0.08, "muscle": 1.0, "weight": 0.52, "height": 0.56, "ideal": 0.7, "race": (0.15, 0.6, 0.8)},
        "parts": {**tone(0.75, ("torso/torso-muscle-pectoral-incr", 0.8), ("torso/torso-vshape-incr", 0.5)), "chin/chin-width-incr": 0.2, "chin/chin-prominent-incr": 0.25, "ears/~-ear-wing-decr": 0.5, "eyes/~-eye-scale-incr": 0.12, "nose/nose-scale-horiz-decr": 0.2},
        "look": {"seed": 71, "lips": 0xA0604A, "lip_strength": 0.38, "lip_rough": 0.42, "brow_color": 0x130D0A, "blush": 0.10, "liner": 0.005, "stubble": 0.42, "brow": {"y": (7.440, 7.482, 7.460), "wide": 0.056, "full": 1.3}},
        "lash": 0.5, "base": (0x2B2D35, 0xB43A2C), "cut": 0.95, "iris": (0x22140C, 0x5A381E),
        "hair": {"style": "crop", "color": (0x0B0908, 0x302722), "count": 6000, "width": 0.032, "seed": 20},
    },
    "heavy-man": {
        "sex": "male", "skin": "ruddy", "sprite": "sm3",
        "body": {"age": 0.32, "muscle": 0.50, "weight": 0.98, "height": 0.49, "ideal": 0.2, "race": (0.05, 0.05, 1)},
        "parts": {"torso/measure-waist-circ-incr": 1.0, "stomach/stomach-tone-decr": 0.8, "stomach/stomach-pregnant-incr": 0.35, "torso/measure-hips-circ-incr": 0.6, "legs/~-upperleg-fat-incr": 0.8, "legs/~-lowerleg-fat-incr": 0.5, "arms/~-upperarm-fat-incr": 0.5, "head/head-round": 0.4, "head/head-fat-incr": 0.6, "neck/neck-double-incr": 0.35, "ears/~-ear-wing-decr": 0.4, "eyes/~-eye-scale-incr": 0.15, "expression/units/caucasian/mouth-corner-puller": 0.30},
        "look": {"seed": 73, "lips": 0xB8685A, "lip_strength": 0.4, "lip_rough": 0.42, "brow_color": 0x6A3C1C, "blush": 0.34, "liner": 0.005, "lines": 0.22, "stubble": 0.25, "brow": {"y": (7.448, 7.488, 7.455), "wide": 0.056, "full": 1.2}},
        "lash": 0.5, "base": (0x5B4B3A, 0xD9C7A2), "cut": 0.06, "iris": (0x3A5566, 0x7F9AA6),
        "hair": {"style": "crop", "color": (0x5A3014, 0xB87636), "count": 6000, "width": 0.032, "seed": 22, "recede": 0.22},
        "beard": {"style": "beard", "color": (0x5E2F14, 0xB8702F), "count": 5500, "width": 0.022, "seed": 23},
    },
    "older-man": {
        "sex": "male", "skin": "aged", "sprite": "scntst",
        "body": {"age": 0.72, "muscle": 0.48, "weight": 0.40, "height": 0.52, "ideal": 0.3, "race": (0.05, 0.05, 1)},
        "parts": {**tone(0.15), "eyes/~-eye-scale-incr": 0.12, "ears/~-ear-wing-decr": 0.3, "expression/units/caucasian/mouth-corner-puller": 0.20, "chin/chin-prominent-incr": 0.2},
        "look": {"seed": 79, "lips": 0xB0705E, "lip_strength": 0.35, "lip_rough": 0.45, "brow_color": 0x8A8078, "blush": 0.20, "liner": 0.004, "lines": 0.65, "stubble": 0.14, "brow": {"y": (7.445, 7.485, 7.448), "wide": 0.060, "full": 1.2}},
        "lash": 0.45, "base": (0x46545A, 0xC9D2D4), "cut": 0.13, "iris": (0x4C6470, 0x93A8B0),
        "hair": {"style": "combed", "color": (0x9A9692, 0xF2F0EC), "count": 5200, "width": 0.030, "seed": 24, "recede": 0.42},
    },
}


if __name__ == "__main__":
    import sys

    import paint
    import relief

    relief.save(f"{sys.argv[1]}/relief")
    for name in sys.argv[2:] or PEOPLE:
        paint.save(SKIN[PEOPLE[name]["skin"]], PEOPLE[name]["look"], f"{sys.argv[1]}/{name}")
