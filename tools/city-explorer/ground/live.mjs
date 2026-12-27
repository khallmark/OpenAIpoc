// One tileset of the live 3D battle: every part's mesh and picture, the facts that scene() in
// model.js uses to join neighbouring parts, and the library's models for its props.
// tools/bake_battle3d.py runs this.
import {readFileSync, writeFileSync} from 'node:fs';
import {loadModels, modelOf} from './library.js';
import {prepare} from './model.js';
import {bindings, fences, fittedModel, fixtures, inks, modelsOf, objects, propModels, wholes, wrecked, wreckModels} from './props.js';
import {tilesetStamp} from './stamps.mjs';
import {surfaceMap, surfaces} from './surfaces.js';

const [, , source, out] = process.argv;
const pack = JSON.parse(readFileSync(source));
const stamp = tilesetStamp(pack.id);
pack.sectors = {};
const {vertices, atlas, rotor, finishes, tops} = prepare(pack, pack.colors);
const index = n => n ?? -1;
// The fourth is 1 for the field of a lift, 3 if it has a rim too, and 2 for a shape cut out by its sprite.
const meshes = pack.meshes.map(m => [m.start, m.count, +!!m.glass, m.cut ? 2 : m.rim ? 3 : +!!m.field, index(m.texture?.sprite),
    index(m.group), index(m.loose), index(m.underColumn), index(m.onPad), m.effect ?? '', index(m.square), index(m.collar)]);
// A wall whose fixture names another wall in `behind` is drawn with the mesh of that one.
const meshOf = new Map(Object.values(pack.parts).map(([, mesh, , tag]) => [tag, mesh]));
// One whose fixture names another in `paint` wears the picture of that one.
const spriteOf = new Map(Object.values(pack.parts).map(([sprite, , , tag]) => [tag, sprite]));
// Layer * 256 + number, sprite, mesh, cutout, door, tag.
const parts = Object.entries(pack.parts).map(([part, [sprite, mesh, cutout, tag, door]]) =>
    [+part, spriteOf.get(fixtures.get(tag)?.paint) ?? sprite, meshOf.get(fixtures.get(tag)?.behind) ?? mesh, +cutout, +!!door, tag]);

// The game decodes the pictures itself. Placing them only takes their size, so stand in for the
// browser's decoder with blank ones.
globalThis.createImageBitmap = async blob => {
    const data = new DataView(await blob.arrayBuffer());
    for (let at = 2; at < data.byteLength; at += 2 + data.getUint16(at + 2)) {
        const marker = data.getUint8(at + 1);
        if (marker >= 0xc0 && marker <= 0xc2) return {height: data.getUint16(at + 5), width: data.getUint16(at + 7), close() {}};
    }
    throw Error('A prop picture is not a JPEG');
};
globalThis.OffscreenCanvas = class {
    constructor(width, height) { Object.assign(this, {width, height}); }
    getContext() {
        return {canvas: this, drawImage() {}, getImageData: (x, y, width, height) =>
            ({width, height, data: new Uint8ClampedArray(4 * width * height)})};
    }
};
const wrecks = wrecked(pack);
const {failed} = await loadModels([...new Set([...modelsOf(pack.id), ...wreckModels(wrecks)])], inks, {get: async id => {
    const file = readFileSync(new URL(`../models/glb/${id}.glb`, import.meta.url));
    return file.buffer.slice(file.byteOffset, file.byteOffset + file.length);
}});
if (failed.length) throw Error(`${pack.id}: unusable models ${failed}`);
const list = [...bindings(pack.id.slice(0, 2), 'enhanced'), ...wrecks], tags = new Map(list), cells = new Map(list.map(([cell, tag]) => [tag, cell]));
const props = propModels({set: pack, vertices, atlas}, 'enhanced');

// What scene() draws for these cells: for each its meshes from fine to coarse, as start, count
// and error, and its moving parts: kind, start, count and how clear a pane is. What spins adds
// the point it turns about, the way of its axle and its turns a second. The game draws no
// beam in the air before a lamp.
function drawn(size, placed) {
    const map = {size, instances: new Uint16Array(placed.flat()), batches: placed.map((_, i) => ({offset: 8 * i, copies: 1}))};
    const {batches, empty, moving} = props.scene(map);
    return {map, meshes: placed.map((_, i) => {
        const still = [...batches, ...empty].find(b => b.offset === 8 * i && b.start !== undefined);
        return still && [(still.levels ?? [still]).map(({start, count}, k) => [start, count, still.errors?.[k] ?? 0]),
            moving.filter(b => b.offset === 8 * i && b.motion.kind !== 'beam').map(({start, count, motion}) => [motion.kind, start, count, motion.alpha ?? 1,
                ...(motion.kind === 'spin' ? [...motion.pivot, ...motion.axis, motion.rate] : [])])];
    })};
}
// In the order in which wholes() lets them claim a slot. A tile is its place, whether it may be
// missing, its tags and what it draws.
const whole = [];
for (const object of objects) {
    if (object.family.wall || object.family.fence) continue;
    const here = object.tiles.map(t => t.tags.filter(tag => cells.has(tag)));
    if (object.tiles.some((t, i) => !t.optional && !here[i].length)) continue;
    const used = object.tiles.map((_, i) => i).filter(i => here[i].length);
    const {map, meshes: found} = drawn(object.span, used.map(i => [...object.tiles[i].origin, cells.get(here[i][0]) << 3 | 3]));
    const claimed = wholes(map, tags);
    if (used.some((tile, i) => claimed.get(i)?.object !== object || claimed.get(i).tile !== tile || !found[i]))
        throw Error(`${pack.id}: no mesh for ${object.model ?? object.family.name}`);
    whole.push(used.map((tile, i) => [...object.tiles[tile].origin, +object.tiles[tile].optional, here[tile], ...found[i]]));
}
const single = [], hung = [], standIns = [], old = [];
for (const [cell, tag] of list) {
    if (fixtures.has(tag)) {
        // It shares the slot of its wall, and which side that is on doesn't matter.
        const [mesh] = drawn([1, 1, 1], [[0, 0, 0, cell << 3 | 1]]).meshes;
        if (!mesh?.[0][0][1]) throw Error(`${pack.id}: no mesh for the fixture on ${tag}`);
        (fixtures.get(tag).family.replaces ? standIns : hung).push([tag, ...mesh]);
    } else if (fittedModel(tag)) single.push([tag, ...drawn([1, 1, 1], [[0, 0, 0, cell << 3 | 3]]).meshes[0]]);
    else if (!objects.some(o => o.tiles.some(t => t.tags.includes(tag)))) old.push(tag);
}
// A railing's model is the shape of its wall, so the game draws it like any other wall. Standing, it
// draws a simpler level of the model as any prop does; falling, it keeps the full shape. A tileset
// also has railings that none of its maps use. They have no binding, and keep the shape made by code.
for (const part of parts) {
    const [, , , , , tag] = part, cell = cells.get(tag);
    if (!fences.has(tag) || cell === undefined) continue;
    const [[[start, count], ...simpler]] = drawn([1, 1, 1], [[0, 0, 0, cell << 3 | 1]]).meshes[0];
    if (!count) throw Error(`${pack.id}: no mesh for the railing ${tag}`);
    // The last is each simpler level of the model as start, count and error.
    part[2] = meshes.push([start, count, 0, 0, -1, -1, -1, -1, -1, '', -1, -1, simpler]) - 1;
}
// A battle also shows damaged parts, which the list that the web viewer uses leaves out.
const {numbers = [], panes = [], speckled = []} = surfaceMap({set: pack, atlas},
    parts.filter(part => surfaces.has(part[5])).map(part => [part[1], part[5]])) ?? {};
const pictures = [...props.coats.spots].map(([model, {layer, x, y, size}]) => [model, layer, x, y, size]);
const metadata = Buffer.from(JSON.stringify({set: pack.id, stamp, meshes, parts, rotor, finishes, tops, tube: index(pack.tube), mouth: index(pack.mouth),
    surfaces: {speckled, panes: panes.map(({x, y, width, height}) => [x, y, width, height])},
    joined: index(pack.joined), faces: ['x+', 'y+', 'y-'].map(way => index(pack.faces?.[way])),
    props: {whole, single, fixtures: hung, standIns, old, layers: props.coats.layers, pictures}}));
// Two numbers a vertex: its place on a picture, see propModels().
const coat = props.coat ?? new Uint16Array(props.vertices.length / 4);
const header = new Uint32Array([0x324c4e47, props.vertices.length, atlas.width, atlas.height, metadata.length]);
writeFileSync(out, Buffer.concat([header, props.vertices, coat, atlas.pixels, metadata,
    Uint8Array.from(numbers), ...panes.map(p => p.pixels)].map(a => Buffer.from(a.buffer, a.byteOffset, a.byteLength))));
console.log(pack.id, parts.length, 'parts', meshes.length, 'meshes', props.vertices.length / 24, 'triangles', atlas.width, 'x', atlas.height,
    whole.length, 'whole props', single.length, 'single', hung.length, 'on walls', old.length, 'without a model', props.coats.layers, 'layers');
