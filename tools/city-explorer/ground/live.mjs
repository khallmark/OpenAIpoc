// One tileset of the live 3D battle: every part's mesh and picture, the facts that scene() in
// model.js uses to join neighbouring parts, and the library's models for its props.
// tools/bake_battle3d.py runs this.
import {readFileSync, writeFileSync} from 'node:fs';
import {tilesetStamp} from './stamps.mjs';
import {bake} from './livepack.js';

const [, , source, out] = process.argv;
const pack = JSON.parse(readFileSync(source));
const chunks = await bake(pack, tilesetStamp(pack.id), async id => {
    const file = readFileSync(new URL(`../models/glb/${id}.glb`, import.meta.url));
    return file.buffer.slice(file.byteOffset, file.byteOffset + file.length);
});
writeFileSync(out, Buffer.concat(chunks.map(a => Buffer.from(a.buffer, a.byteOffset, a.byteLength))));
console.log(pack.id, chunks[0][1] / 24, 'triangles');
