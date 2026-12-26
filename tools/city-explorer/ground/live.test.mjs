// node ground/live.test.mjs
// Bakes a made-up tileset for the game. No game data is needed.
import assert from 'node:assert/strict';
import {mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fences, objects} from './props.js';

// The spare walls of a tileset can come from another one, where the sprite is a railing.
// This tileset's own list of props doesn't have it, so the wall keeps its painted shape.
const railing = '99L1', wall = '99L2';
fences.set(railing, objects.find(o => o.model));
const box = Buffer.alloc(24 * 24 * 20 / 8, 255).toString('base64');
const folder = mkdtempSync(join(tmpdir(), 'live-'));
try {
    const [source, out] = ['pack.json', 'pack.bin'].map(name => join(folder, name));
    writeFileSync(source, JSON.stringify({id: '48GATE', colors: Array(768).fill(0), shapes: [box], sectors: {},
        art: Buffer.alloc(2 * 49 * 65, 1).toString('base64'),
        parts: {257: [0, 0, false, railing, false], 258: [1, 0, false, wall, false]}}));
    process.argv.splice(2, 2, source, out);
    await import('./live.mjs');
    // The header counts the numbers of the mesh, the sides of its picture and the bytes of the lists.
    const pack = readFileSync(out), [numbers, width, height, size] = [4, 8, 12, 16].map(at => pack.readUInt32LE(at));
    const start = 20 + 4.5 * numbers + 4 * width * height;
    const {parts, meshes} = JSON.parse(pack.subarray(start, start + size));
    const shape = tag => meshes[parts.find(part => part[5] === tag)[2]];
    assert(shape(wall)[1] > 0);
    assert.deepEqual(shape(railing), shape(wall), 'a railing this tileset does not list lost its painted shape');
} finally { rmSync(folder, {recursive: true}); }
