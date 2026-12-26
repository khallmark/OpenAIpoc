"""Build city-slums.glb with Blender in factory mode. No sprite data is needed."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def turn(x, y, k):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k % 4]


def elevation(k):
    # Flatten the wall against the intact exposure, clear of the demolition art.
    def project(x, y, z):
        u = min(15.5, max(-15.5, turn(x, y, -k)[0]))
        x, y = (16, u) if k % 2 else (-u, 16)
        return 32 + x - y, 32 + (x + y) / 2 - min(15.5, max(1, z))

    return "tile", project


def fortress(tile):
    part = Part(f"fortress-{tile}")
    walls = [elevation(k) for k in range(4)]

    def course(r, z, top, height, sides, x=0, y=0, cap=None):
        def ring(w, h):
            return [(x + a, y + b, h) for a, b in (turn(-w, -w, k) for k in range(4))]

        lower, upper = ring(r, z), ring(top, height)
        for i, light in enumerate((.86, .83, 1, .97)):
            j = (i + 1) % 4
            paint = sides[i] if isinstance(sides, list) else sides
            part.quad(lower[i], lower[j], upper[j], upper[i], paint, light)
        if cap is not None:
            part.quad(*upper, cap)

    if tile in (203, 208):
        # The gate has a walk between its corner piers in place of a centre support.
        gate = tile == 208
        base, beam = (10, 11) if gate else (9, 12)
        course(base, 0, base, beam, 244 if gate else 147)
        for k in range(4):
            course(3.5, 0, 3.5, beam, walls, *turn(12.5, -12.5, k))
            if not gate:
                course(3, 0, 3, beam, walls, *turn(0, -13, k))

            def at(u, r, h):
                return *turn(u, -r, k), h

            if gate:
                part.quad(at(-9, 10, 3), at(9, 10, 3), at(9, 16, 3), at(-9, 16, 3), 86)
            part.quad(at(-16, 16, beam), at(16, 16, beam), at(16, 16, 16), at(-16, 16, 16), walls[k])
            part.quad(at(-16, 16, beam), at(16, 16, beam), at(9, 9, beam), at(-9, 9, beam), 87)
    elif tile == 204:
        # The two courses have recessed glass behind the ribs and sloping sills.
        for z in (0, 8):
            course(16, z, 16, z + 1, 87)
            course(16, z + 1, 16, z + 3, walls)
            course(16, z + 3, 15, z + 4, [147, 146, 85, 147], cap=86)
            course(14, z + 4, 14, z + 8, 111)
            for k in range(4):
                def p(u, r, h):
                    return *turn(u, -r, k), z + h

                if not z:
                    part.quad(p(-16, 16, 8), p(16, 16, 8), p(14, 14, 8), p(-14, 14, 8), 87)
                for i in range(-12, 13, 4):
                    a, b = (-15 if i == -12 else i - 1), (15 if i == 12 else i + 1)
                    part.quad(p(a, 15, 4), p(b, 15, 4), p(b, 15, 8), p(a, 15, 8), 147 if k % 2 else 27)
                    for u in (a, b):
                        if abs(u) < 15:
                            part.quad(p(u, 14, 4), p(u, 15, 4), p(u, 15, 8), p(u, 14, 8), 87)
    else:
        for z in (0, 8):
            course(16, z, 15.35, z + .8, walls)
            course(15.35, z + .8, 15.35, z + 7.4, walls)
            course(15.35, z + 7.4, 16, z + 8, walls)
    part.quad((-16, -16, 16), (16, -16, 16), (16, 16, 16), (-16, 16, 16), 86)
    return part


if __name__ == "__main__":
    export("city-slums.glb", [fortress(t) for t in (197, 198, 199, 200, 203, 204, 208)])
