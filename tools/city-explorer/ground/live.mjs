// One tileset of the live 3D battle: every part's mesh and picture, and the facts that
// scene() in model.js uses to join neighbouring parts. tools/bake_battle3d.py runs this.
import {readFileSync, writeFileSync} from 'node:fs';
import {prepare} from './model.js';

const [, , source, out] = process.argv;
const pack = JSON.parse(readFileSync(source));
pack.sectors = {};
const {vertices, atlas, rotor, finishes, tops} = prepare(pack, pack.colors);
const index = n => n ?? -1;
const meshes = pack.meshes.map(m => [m.start, m.count, +!!m.glass, +!!m.field, index(m.texture?.sprite),
    index(m.group), index(m.loose), index(m.underColumn), index(m.onPad), m.effect ?? '']);
// Layer * 256 + number, sprite, mesh, cutout, door, tag.
const parts = Object.entries(pack.parts).map(([part, [sprite, mesh, cutout, tag, door]]) =>
    [+part, sprite, mesh, +cutout, +!!door, tag]);
const metadata = Buffer.from(JSON.stringify({set: pack.id, meshes, parts, rotor, finishes, tops, tube: index(pack.tube),
    joined: index(pack.joined), faces: ['x+', 'y+', 'y-'].map(way => index(pack.faces?.[way]))}));
const header = new Uint32Array([0x4c444e47, vertices.length, atlas.width, atlas.height, metadata.length]);
writeFileSync(out, Buffer.concat([header, vertices, atlas.pixels, metadata].map(a => Buffer.from(a.buffer, a.byteOffset, a.byteLength))));
console.log(pack.id, parts.length, 'parts', meshes.length, 'meshes', vertices.length / 24, 'triangles', atlas.width, 'x', atlas.height);
