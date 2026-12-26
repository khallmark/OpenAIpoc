# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.24", "pycdlib>=1.14"]
# ///
"""Build private, per-tileset render packs from the original Apocalypse CD."""

import argparse
import base64
import gzip
import io
import json
import math
import random
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from struct import unpack_from

import numpy as np
import pycdlib

HERE = Path(__file__).resolve().parent
PARTS = [('GROUN', 'GROUND'), ('LEFT', 'LEFT'), ('RIGHT', 'RIGHT'), ('FEAT', 'FEATURE')]


def read(cd, path):
    out = io.BytesIO()
    cd.get_file_from_iso_fp(out, iso_path=f'/XCOM3/{path};1')
    return out.getvalue()


def encode(array):
    return base64.b64encode(array.tobytes()).decode('ascii')


def sprites(cd, path, used):
    # City explorer's RLE1 decoder, with PCKLoader's TAB unit detection.
    data = read(cd, path + '.PCK')
    offsets = np.frombuffer(read(cd, path + '.TAB'), '<u4')
    if not len(offsets):
        return
    unit = 1 if offsets[-1] * 4 >= len(data) else 4
    for index in used:
        pos = int(offsets[index]) * unit
        mode, _, _, w, _, h = unpack_from('<6H', data, pos)
        if mode != 1 or w > 49 or h > 65:
            raise ValueError(f'{path}:{index} unsupported PCK header')
        image = np.zeros((65, 49), np.uint8)
        pos += 12
        while True:
            skip, = unpack_from('<I', data, pos)
            if skip == 0xffffffff:
                break
            col, count = unpack_from('<BH', data, pos + 4)
            pos += 8
            y, x = divmod(skip, 640)
            if x != col or x + count > 640:
                raise ValueError(f'{path}:{index} bad pixel run at {pos}')
            if y < h and x < w:
                n = min(count, w - x)
                image[y, x:x+n] = np.frombuffer(data, np.uint8, n, pos)
            pos += count
        yield int(index), image


def loftemps(cd):
    data = read(cd, 'TACDATA/LOFTEMPS.DAT')
    slices = []
    for start in np.frombuffer(read(cd, 'TACDATA/LOFTEMPS.TAB'), '<u4'):
        pos = int(start) * 4
        if unpack_from('<II', data, pos) != (24, 24):
            raise ValueError('Expected tactical LOFTEMPS')
        words = np.frombuffer(data, '<u4', 24, pos + 8)
        slices.append((words[:, None] >> np.arange(31, 7, -1)) & 1)
    slices[0].fill(0)
    return np.packbits(slices, axis=-1, bitorder='little')


def tiles(cd, name, sectors, masks, originals):
    prefix = f'MAPS/{name}/MAPUNITS/'
    arts, shapes, parts = [], {}, {}
    frames = len(read(cd, prefix + 'ANIMATE.TAB')) // 4
    animation = dict(sprites(cd, prefix + 'ANIMATE', range(frames)))
    for layer, (table, sheet) in enumerate(PARTS):
        records = np.frombuffer(read(cd, prefix + table + 'MAP.DAT'), np.uint8).reshape(-1, 86)
        used = np.unique(np.concatenate([s[..., layer].ravel() for s in sectors.values()]))
        for index, image in sprites(cd, prefix + sheet, used[used != 0]):
            row = records[index]
            # BattleMapPart::getAnimationFrame starts non-door loops at frame 0.
            start, length, _, transparent, _, door, closed = unpack_from('<H6B', row, 62)
            if not (door and closed) and length > 1 and start + length <= frames:
                image = animation[start]
            # Prefer physical occupancy, then visibility for non-solid scenery.
            shape = masks[row[15:35]]
            if not shape.any():
                shape = masks[row[35:55]]
            key = encode(shape)
            # The same object has different part numbers in different buildings.
            # Name identical art after its first CD occurrence, within its layer.
            tag = originals.setdefault((layer, image.tobytes()), f'{name[:2]}{sheet[0]}{index}')
            parts[layer * 256 + index] = [len(arts), shapes.setdefault(key, len(shapes)), transparent == 1, tag, door == 1]
            arts.append(image)
    return dict(parts=parts, shapes=list(shapes), art=encode(np.stack(arts)))


def fit(shape, image):
    """How much of a shape's outline and its sprite overlap, from 0 to 1."""
    z, y, x = np.nonzero(np.unpackbits(np.frombuffer(shape, np.uint8), bitorder='little').reshape(20, 24, 24))
    outline = np.zeros((65, 49), bool)
    for i, j, k in np.ndindex(2, 2, 2):
        # The far corners stay just inside, or the outline grows by a pixel.
        a, b, c = x + .99*i, y + .99*j, z + .99*k
        outline[np.clip(40 + (a+b)/2 - 2*c, 0, 64).astype(int), np.clip(24 + a - b, 0, 48).astype(int)] = True
    painted = image > 0
    return (outline & painted).sum() / (outline | painted).sum()


def lend(packs):
    """Give parts without a shape the one that another set has for the same art, as a sixth field.

    Only the picture uses it, so the empty shape stays in its place. Unrelated parts can share one
    placeholder sprite, and a card already shows the art, so a borrowed shape must fit the sprite."""
    found = {}
    for pack in packs:
        for _, shape, _, tag, *_ in pack['parts'].values():
            key = pack['shapes'][shape]
            if any(base64.b64decode(key)):
                found.setdefault(tag, {})[key] = None
    for pack in packs:
        shapes = {key: i for i, key in enumerate(pack['shapes'])}
        art = np.frombuffer(base64.b64decode(pack['art']), np.uint8).reshape(-1, 65, 49)
        for part in pack['parts'].values():
            sprite, shape, _, tag, *_ = part
            if tag not in found or any(base64.b64decode(pack['shapes'][shape])):
                continue
            share, key = max((fit(base64.b64decode(key), art[sprite]), key) for key in found[tag])
            if share > .55:
                part.append(shapes.setdefault(key, len(shapes)))
        pack['shapes'] = list(shapes)


def read_sectors(cd, name, files, chunk):
    sectors, rules = {}, {}
    for file in sorted(f[:-6] for f in files if f.endswith('.SDT;1')):
        path = f'MAPS/{name}/{file}'
        x, y, z, low, high = unpack_from('<5I', read(cd, path + '.SDT'))
        key = file[-2:]
        rules[key] = ((x, y, z), low, high)
        # SmpData: four independent part indices per cell, x fastest.
        data = np.frombuffer(read(cd, path + '.SMP'), np.uint8)
        cells = data.reshape(z * chunk[2], y * chunk[1], x * chunk[0], 4).copy()
        patch = ROOT / 'data/resource_patch/maps' / f'{name.lower()}_{key}/mapsector.xml'
        if patch.exists():
            for entry in ET.parse(patch).findall('initial_grounds/entry'):
                a, b, c = (int(entry.findtext('key/' + axis)) for axis in 'xyz')
                cells[c, b, a, 0] = int(entry.findtext('value').split('_')[-1])
        sectors[key] = cells
    return sectors, rules


def assemble(size, rules):
    """One deterministic exact cover, not a replay of BattleMap's RNG."""
    order = sorted(rules, key=lambda k: (-math.prod(rules[k][0]), k))
    mandatory = [k for k in order for _ in range(rules[k][1])]
    # BattleMap::generateMap relaxes conflicting mandatory sets to the largest.
    if sum(math.prod(rules[k][0]) for k in mandatory) > math.prod(size):
        mandatory = mandatory[:1]
    board = np.zeros(size[::-1], bool)
    placed = []

    def fill():
        empty = np.argwhere(~board)
        if not len(empty):
            return [] if all(placed.count(k) >= mandatory.count(k) for k in mandatory) else None
        z, y, x = map(int, empty[0])
        for k in order:
            (w, h, d), _, high = rules[k]
            if placed.count(k) >= high:
                continue
            block = board[z:z+d, y:y+h, x:x+w]
            if block.size != w*h*d or block.any():
                continue
            block[:] = True
            placed.append(k)
            rest = fill()
            if rest is not None:
                return [(k, x, y, z)] + rest
            placed.pop()
            block[:] = False
        return None

    # Prefer required sectors when their footprint ties another sector.
    order.sort(key=lambda k: k not in mandatory)
    return fill()


def base_plans(exe, sectors, facilities):
    # ISO non-4 UFO2P.EXE, common/baselayout.h. SEC00 is expanded to 16
    # earth caps in extractMapSectors. SEC01..15 are corridor connections.
    plans = np.frombuffer(exe, np.uint8, 16*64, 0x14258C).reshape(16, 8, 8)
    for bits in range(16):
        cells = sectors['00'].copy()
        for bit, edge in enumerate((cells[:, :2], cells[:, :, -1:], cells[:, -1:], cells[:, :, :2])):
            if not bits & (1 << bit):
                edge[2:, ..., :3] = 0
                edge[2:, ..., 3] = edge[0, ..., 3]
        sectors[f'cap{bits}'] = cells
    # As in Base::startingBase, put facilities on free corridor cells. Place
    # large rooms first and fix the seed to keep comparison views repeatable.
    initial = ET.parse(ROOT / 'data/common_patch/gamestate.xml').findall('initial_facilities/entry')
    keys = ['FACILITYTYPE_' + name.upper().replace(' ', '_') for name in facilities]
    rooms = []
    for entry in initial:
        key = str(keys.index(entry.findtext('key')) + 14)
        rooms.extend([key] * int(entry.findtext('value')))
    rooms.sort(key=lambda key: -sectors[key].size)
    rng = random.Random(37)
    for plan in plans:
        if plan.max() > 2 or (plan == 2).sum() != 1:
            raise ValueError('Expected ISO non-4 base layouts')
        occupied = plan.copy()
        layout = []
        for key in rooms:
            _, h, w, _ = sectors[key].shape
            h, w = h // 16, w // 16
            choices = [(x, y) for y, x in np.ndindex(9-h, 9-w)
                       if (occupied[y:y+h, x:x+w] == 1).all()]
            x, y = rng.choice(choices)
            occupied[y:y+h, x:x+w] = 3
            layout.append((key, x, y, 0))
        grid = np.pad(occupied, 1)
        for y, x in np.ndindex(8, 8):
            cell = occupied[y, x]
            if cell == 3:
                continue
            neighbors = grid[[y, y+1, y+2, y+1], [x+1, x+2, x+1, x]]
            bits = int((neighbors >= (1 if cell else 2)) @ [1, 2, 4, 8])
            key = '16' if cell == 2 else f'{bits:02}' if cell else f'cap{bits}'
            layout.append((key, x, y, 0))
        yield layout


def pack_sector(cells):
    # Remap the four channels to a single part namespace; omit empty slots.
    flat = cells.ravel()
    slots = np.flatnonzero(flat)
    records = (slots // 4) * 1024 + (slots % 4) * 256 + flat[slots]
    return dict(size=cells.shape[2::-1], records=encode(records.astype('<u4')))


def build(cd, out):
    out.mkdir(exist_ok=True, parents=True)
    masks = loftemps(cd)
    rgb = np.frombuffer(read(cd, 'TACDATA/TACTICAL.PAL'), np.uint8)
    palette = ((rgb << 2) | (rgb >> 4)).tolist()
    # BattleTileView replaces the last five magenta placeholders every tick.
    glow = (8 * 16 * 5 + 255 * 3) // 8
    palette[251*3:] = [0, glow, (255*5 - 8*16)//8, glow, glow, 0, glow, 0, 0,
                       glow, 0, glow, 0, glow, glow]
    exe = read(cd, 'UFOEXE/UFO2P.EXE')

    def strings(start, end):
        return [s.decode('cp437') for s in exe[start:end].split(b'\0') if s]

    buildings = strings(0x14AB46, 0x14ADCB)
    vehicles = strings(0x1495A2, 0x14976E)
    facilities = strings(0x14A66C, 0x14A7A7)
    source = (ROOT / 'tools/extractors/extractors.cpp').read_text()
    paths = re.findall(r'"(\w*)"', source.split('battleMapPaths = {')[1].split('};')[0])
    sets, packs, originals = [], {}, {}
    for name in sorted(next(cd.walk(iso_path='/XCOM3/MAPS'))[1]):
        path = f'MAPS/{name}'
        _, dirs, files = next(cd.walk(iso_path='/XCOM3/' + path))
        if 'MAPUNITS' not in dirs or 'BUILDING.DAT;1' not in files:
            print(name, 'no tileset:', sum(f.endswith('.SDT;1') for f in files), 'orphan sectors')
            continue
        index = paths.index(name.lower()) + 1
        group = 'Human buildings'
        if index >= 51:
            group = 'UFO recovery'
        elif index >= 39:
            group = 'Alien buildings'
        elif index == 37:
            group = 'Base defense'
        title = vehicles[index - 49] if index >= 51 else buildings[index]
        dimensions = unpack_from('<6I', read(cd, path + '/BUILDING.DAT'))
        chunk, size = dimensions[:3], dimensions[3:]
        sectors, rules = read_sectors(cd, name, files, chunk)
        if index == 37:
            layouts = list(base_plans(exe, sectors, facilities))
            size = (8, 8, 1)
        else:
            layout = assemble(size, rules)
            if not layout:
                raise ValueError(f'{name} cannot cover {size}')
            layouts = [layout]
        pack = tiles(cd, name, sectors, masks, originals)
        # People Tubes indexes a different, already 8-bit palette. For
        # example, index 184 is smoked glass here, pink in TACTICAL.PAL.
        if name == '35TUBES':
            pack['palette'] = list(read(cd, path + '/MAPUNITS/PALETTE.PAL'))
        pack.update(chunk=chunk, size=size, layouts=layouts,
                    sectors={k: pack_sector(v) for k, v in sectors.items()})
        if index == 37:
            pack['facilities'] = facilities
        packs[name] = pack
        sets.append(dict(id=name, title=title, group=group, count=len(rules)))
        print(name, title, len(rules), 'sectors,', len(pack['parts']), 'parts,', len(layouts[0]), 'placed')
    if {s['id'].lower() for s in sets} != set(paths) - {''}:
        raise ValueError('CD does not match battleMapPaths')
    lend(packs.values())
    for name, pack in packs.items():
        data = json.dumps(pack, separators=(',', ':')).encode()
        (out / f'{name}.gz').write_bytes(gzip.compress(data, compresslevel=5, mtime=0))
    print(len(sets), 'tilesets,', sum(s['count'] for s in sets), 'sectors')
    (out / 'catalog.json').write_text(json.dumps(dict(sets=sets, palette=palette)))
    for pattern in ('*.js', '*.html', '*.css'):
        for source in HERE.glob(pattern):
            shutil.copyfile(source, out / source.name)
    shutil.copytree(HERE / 'props', out / 'props', dirs_exist_ok=True)
    for name in ('scene-light.js', 'fields.js'):
        shutil.copyfile(HERE.parent / name, out / name)
    renderer = out / 'renderer.js'
    renderer.write_text(renderer.read_text().replace('../scene-light.js', './scene-light.js'))
    for name in ('effects.js', 'looks.js'):
        (out / name).write_text((out / name).read_text().replace('../fields.js', './fields.js'))
    (out / 'playground').mkdir(exist_ok=True)
    for name in ('controls.js', 'shot.js', 'ground.js'):
        source = (HERE.parent / 'playground' / name).read_text()
        (out / 'playground' / name).write_text(source.replace('../ground/', '../'))
    viewer = out / 'viewer.js'
    viewer.write_text(viewer.read_text().replace('../playground/', './playground/'))
    for name in ('nav.js', 'study.js'):
        shutil.copyfile(HERE.parent / name, out / name)
    page = out / 'index.html'
    page.write_text(page.read_text().replace('../nav.js', 'nav.js').replace('../study.js', 'study.js'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('iso')
    parser.add_argument('openapoc', type=Path, help='OpenApoc source checkout with data patches')
    args = parser.parse_args()
    ROOT = args.openapoc
    cd = pycdlib.PyCdlib()
    cd.open(args.iso)
    build(cd, HERE.parent / 'build/ground-explorer')
