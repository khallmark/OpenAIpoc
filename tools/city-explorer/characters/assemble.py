"""Run from a private folder containing cd.iso and data/{animationpacks,imagepacks}."""

import io
import xml.etree.ElementTree as ET
import zipfile
from functools import cache
from pathlib import Path
from struct import unpack_from

import numpy as np
import pycdlib

cd = pycdlib.PyCdlib()
cd.open("cd.iso")
out = Path("site")
out.mkdir(exist_ok=True)


def read(path, folder="TACDATA"):
    buf = io.BytesIO()
    cd.get_file_from_iso_fp(buf, iso_path=f"/XCOM3/{folder}/{path.upper()};1")
    return buf.getvalue()


blk = read("xcom.blk")


def colors(key):
    raw = read("pal_01.dat", "UFODATA") if key == "over" else read("tactical.pal")
    rgb = np.frombuffer(raw, "u1").reshape(-1, 3)
    palette = np.column_stack([(rgb << 2) | (rgb >> 4), np.full(256, 255, "u1")])
    palette[0] = 0
    return palette


@cache
def pack(name):
    if name.startswith("over-"):
        return (
            read(name + ".pck", "UFODATA"),
            np.frombuffer(read(name + ".tab", "UFODATA"), "<u4"),
            np.array([80, 80]),
        )
    z = zipfile.ZipFile("data/imagepacks/" + name)
    root = ET.fromstring(z.read(z.namelist()[0]))
    path = root.findtext("images/entry").split(":")[1].split("tacdata/")[1][:-4]
    data = read(path + ".pck")
    tab = np.frombuffer(read(path + ".tab"), "<u4")
    return (
        data,
        tab * (1 if int(tab[-1]) * 4 >= len(data) else 4),
        xy(root, "image_offset"),
    )


def xy(node, path):
    return np.array([int(node.findtext(path + "/" + k, "0")) for k in "xy"])


@cache
def sprite(name, index):
    # framework/apocresources/pck.cpp: inline runs or shared XCOM.BLK rows.
    data, tab, offset = pack(name)
    p = int(tab[index])
    if data[p : p + 2] == b"\0\0":
        return np.zeros((0, 0), "u1"), offset
    mode, _, _, w, _, h = unpack_from("<6H", data, p)
    p += 12
    im = np.zeros((h, w), "u1")
    if mode == 1:
        while True:
            (skip,) = unpack_from("<I", data, p)
            if skip == 0xFFFFFFFF:
                break
            y, x = divmod(skip, 640)
            col, n = unpack_from("<BH", data, p + 4)
            assert col == x
            if y < h and x < w:
                im[y, x : x + n] = np.frombuffer(data, "u1", min(n, w - x), p + 8)
            p += 8 + n
    elif mode == 3:
        while data[p] != 255:
            count, y = data[p], data[p + 3]
            p += 4
            x = 0
            for _ in range(count):
                x += data[p]
                n = data[p + 1]
                im[y, x : x + n] = np.frombuffer(
                    blk, "u1", n, int.from_bytes(data[p + 2 : p + 5], "little")
                )
                x += n
                p += 5
    else:
        assert mode == 0
    return im, offset


@cache
def animations(name):
    z = zipfile.ZipFile("data/animationpacks/" + name)
    return ET.fromstring(z.read("animationpack/standart_animations.xml")).findall(
        "entry"
    )


def roster():
    groups = [
        (
            "X-COM",
            "xcom1 xcom2 xcom3 xcom4",
            "Unarmoured|Megapol|Marsec|X-COM Disruptor",
        ),
        (
            "Alien",
            "antrp skel mega psi spitr popper bsk multi hypr micro queen mwegg1 mwegg2 chrys1 chrys2 gun",
            "Anthropod|Skeletoid|Megaspawn|Psimorph|Spitter|Popper|Brainsucker|Multiworm|Hyperworm|Micronoid|Queenspawn|Multiworm egg 1|Multiworm egg 2|Chrysalis 1|Chrysalis 2|Alien gun",
        ),
        (
            "Faction",
            "polic sec cult cultl gang gang2 gangl",
            "Police|Security|Cultist|Cult leader|Gang 1|Gang 2|Gang leader",
        ),
        (
            "Civilian",
            "scntst grey robo1 robo2 robo3 robo4",
            "Scientist|Grey|Android 1|Android 2|Android 3|Android 4",
        ),
    ]
    for c, kind in zip("nrs", ["Civilian", "Upper class", "Lower class"]):
        for sex in "mw":
            for i in "123":
                yield (
                    "Civilian",
                    c + sex + i,
                    f"{kind} {sex.upper()}{i}",
                    "civ",
                    {"Body": c + sex + i},
                )
    for group, keys, names in groups:
        for key, name in zip(keys.split(), names.split("|"), strict=True):
            anim, parts = key, {"Body": key}
            if group in ("X-COM", "Faction") or key in ("skel", "antrp", "mega"):
                anim = "mega" if key == "mega" else "unit"
                parts = dict(
                    zip(
                        ["Body", "Legs", "Helmet", "LeftArm", "RightArm"],
                        [key + s for s in "abcde"],
                    )
                )
                if key == "mega":
                    del parts["Helmet"]
            elif group == "Civilian":
                anim = "civ"
                if key.startswith("robo"):
                    parts = {"Body": "robot", "Helmet": key}
            elif key.startswith(("mwegg", "chrys")):
                parts = {"Body": key[:-1] + "a", "Helmet": key[:-1] + "b"}
            elif key == "queen":
                parts = {"Body": "queena", "Legs": "queenb"}
            yield group, key, name, anim, parts
    yield "City", "over", "Overspawn", "over", {"Body": "over-a", "Legs": "over-b"}


def collision_heights():
    # ISO UFO2P.EXE, AgentTypeData +60 and VehicleData +38. The city
    # creature follows the 33 named vehicles and uses a different grid.
    exe = read("ufo2p.exe", "UFOEXE")

    def agent(i):
        return unpack_from("<H", exe, 0x155574 + 106 * i + 60)[0]

    heights = dict.fromkeys(["xcom1", "xcom2", "xcom3", "xcom4"], agent(0))
    keys = "mwegg bsk multi hypr chrys antrp skel spitr popper mega psi queen micro"
    for i, key in enumerate(keys.split(), 34):
        for suffix in ("1", "2") if key in ("mwegg", "chrys") else ("",):
            heights[key + suffix] = agent(i)
    assert unpack_from("<H", exe, 0x18ACCA + 2)[0] == 2
    heights["over"] = unpack_from("<H", exe, 0x18ACCA + 38)[0]
    return heights


def overspawn(step):
    # AnimationDataAD / UA / UF: slot 0 is the ground shadow, 2 and 1
    # are the legs and torso. Sequence 23 faces the viewer.
    ad, ua, uf = [read("over-." + ext, "UFODATA") for ext in ("ad", "ua", "uf")]
    views = {}
    masks = {"Body": {}, "Legs": {}}
    for i in range(8):
        sequence = unpack_from("<H", ad, 2 * ((3 + i) % 8))[0]
        start, count = unpack_from("<HB", ua, 4 * sequence)
        assert count == 8
        p = 36 * (start + step)
        canvas = np.zeros((160, 160), "u1")
        for slot, name, packname in [(2, "Legs", "over-b"), (1, "Body", "over-a")]:
            index, dx, dy = unpack_from("<hbb", uf, p + 4 * slot)
            assert dx == dy == 0
            # The first six UF runs start one TAB slot early: A31 is
            # the fallen body, A32..79 are six complete eight-frame runs.
            if slot == 1 and index < 80:
                index += 1
            im, _ = sprite(packname, index)
            h, w = im.shape
            np.copyto(canvas[:h, :w], im, where=im != 0)
            mask = np.zeros_like(canvas, dtype=bool)
            mask[:h, :w] = im != 0
            masks[name][i] = mask
        views[i] = canvas
    return views, masks


directions = [(1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0)]


def compose(entry, parts, step):
    if entry == "over":
        return overspawn(step)
    views = {}
    masks = {part: {} for part in parts}
    for facing in entry.findall("value/entry"):
        direction = directions.index(tuple(xy(facing, "key")))
        frames = facing.findall("value/frames/entry")
        if step >= len(frames):
            continue  # Some directions finish before the final atlas row.
        frame = frames[step]
        layers = {
            p.findtext("key"): p.find("value")
            for p in frame.findall("unit_image_parts/entry")
        }
        canvas = np.zeros((256, 256), "u1")
        for layer in frame.findall("unit_image_draw_order/entry"):
            if layer.text not in parts:
                continue
            v = layers[layer.text]
            index = int(v.findtext("index", "0"))
            if index < 0:
                continue
            im, origin = sprite(parts[layer.text], index)
            x, y = 128 - origin - xy(v, "offset")
            h, w = im.shape
            np.copyto(canvas[y : y + h, x : x + w], im, where=im != 0)
            if im.any():
                mask = np.zeros_like(canvas, bool)
                mask[y : y + h, x : x + w] = im != 0
                masks[layer.text][direction] = mask
        assert canvas.any(), parts
        views[direction] = canvas
    return views, masks


def poses(anim):
    if anim == "over":
        yield "Idle", anim, 0
        return
    entries = animations(anim)
    yield "Idle", entries[0], 0
    for e in entries[1:]:
        states = [n.text for n in e[0]]
        if states in (["Kneeling"], ["Prone"], ["Jumping"]):
            yield states[0], e, 0
        if states == ["Normal"] or (
            anim in ("multi", "psi") and states[0:1] == ["Normal"]
        ):
            yield "Stride", e, 1
