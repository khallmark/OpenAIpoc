// node --test ground/live.test.mjs
// What tools/bake_battle3d.py writes for the game, from small invented tilesets: the real ones
// come from the CD.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {test} from 'node:test';
import {fileURLToPath} from 'node:url';
import {bindings, fences, objects} from './props.js';

const spec = JSON.parse(readFileSync(new URL('../models/spec.json', import.meta.url)));

// Every part is a solid block, 24 by 24 by 20 steps with one bit for each.
const block = Buffer.alloc(24 * 24 * 20 / 8, 255).toString('base64');

function bake(id, tags = []) {
    const folder = mkdtempSync(join(tmpdir(), 'openapoc-live-')), source = join(folder, 'pack.json'), made = join(folder, 'pack.bin');
    try {
        const parts = Object.fromEntries(tags.map((tag, i) => [256 + i, [i, i, false, tag, false]]));
        writeFileSync(source, JSON.stringify({id, colors: Array(768).fill(90), parts, shapes: tags.map(() => block),
            art: Buffer.alloc(49 * 65 * tags.length, 1).toString('base64')}));
        execFileSync(process.execPath, [fileURLToPath(new URL('live.mjs', import.meta.url)), source, made], {stdio: 'pipe'});
        const data = readFileSync(made);
        // The named surfaces follow the description.
        const start = data.indexOf('{"set":');
        return JSON.parse(data.subarray(start, start + data.readUInt32LE(16)));
    } finally {
        rmSync(folder, {recursive: true});
    }
}

// A tileset without any part of its own still gets every prop of its number.
test('the fan on a desk keeps its turn', () => {
    const {whole, single} = bake('04TEST').props;
    // A tile of a whole prop is its place, whether it may be missing, its tags, its levels and
    // what moves. A single prop is its tag, its levels and what moves.
    const moving = tag => [...whole.flat().filter(tile => tile[4].includes(tag)).map(tile => tile[6]),
        ...single.filter(prop => prop[0] === tag).map(prop => prop[2])].flat();
    for (const tag of ['04F193', '04F199']) {
        const spins = moving(tag).filter(([kind]) => kind === 'spin');
        assert.ok(spins.length, `${tag} has no part that spins`);
        for (const [, start, count, alpha, ...turn] of spins) {
            assert.ok(Number.isInteger(start) && count > 0 && alpha === 1, `${tag} spins nothing`);
            // Where it turns, about which way, and how many turns a second.
            assert.equal(turn.length, 7);
            assert.ok(turn.every(Number.isFinite));
            assert.ok(Math.abs(Math.hypot(...turn.slice(3, 6)) - 1) < 1e-3, `${tag} turns about ${turn.slice(3, 6)}`);
            assert.ok(turn[6] > 0, `${tag} turns ${turn[6]} times a second`);
        }
    }
    // Every other motion keeps its four numbers.
    for (const row of [...whole.flat().map(tile => tile[6]), ...single.map(prop => prop[2])].flat())
        if (row[0] !== 'spin') assert.equal(row.length, 4);
});

// The game bakes every part of a tileset, also those that no map uses.
test('a railing that no map of its tileset uses keeps its own shape', () => {
    const used = new Set(bindings('08', 'enhanced').map(([, tag]) => tag)), tags = [...fences.keys()];
    const {meshes, parts} = bake('08PORT', tags);
    assert(tags.some(tag => used.has(tag)) && tags.some(tag => !used.has(tag)));
    // The shapes of the models come after those made by code.
    const first = meshes.length - tags.filter(tag => used.has(tag)).length;
    for (const [, , mesh, , , tag] of parts) {
        assert.equal(mesh >= first, used.has(tag), `${tag}: ${used.has(tag) ? 'its model' : 'its own shape'}`);
        assert(meshes[mesh][1] > 0, `${tag} draws nothing`);
        // Only a model has simpler levels, each as start, count and error, from fine to coarse.
        const [, count, ...row] = meshes[mesh], simpler = row[10];
        if (!used.has(tag)) { assert.equal(simpler, undefined, `${tag} has no model`); continue; }
        // A small one may need all its triangles, as spec.json says.
        assert(simpler.length || spec.fullOnly[fences.get(tag).model], `${tag} has no simpler level`);
        let last = [0, count, 0];
        for (const level of simpler) {
            assert(level[1] > 0 && level[1] <= last[1] && level[2] > last[2], `${tag}: ${level} after ${last}`);
            last = level;
        }
    }
});

// The game puts down the damaged forms of a tileset as parts of their own.
test('what falls at a wall is drawn as its heap', () => {
    const tags = ['01L82', '01L83', '01L84', '01L85', '01L86', '01R67', '01R68', '01R69', '01R70', '01R71'];
    // The Space Port shares the pictures of the Senate. The first wall is no heap.
    const {standIns, pictures} = bake('08PORT', ['01L1', ...tags]).props;
    assert.deepEqual(standIns.map(([tag]) => tag), tags);
    // The heaps at right walls mirror those at left walls.
    const sizes = standIns.map(([, [[, count]]]) => count);
    assert(sizes.every(count => count > 0));
    assert.deepEqual(sizes.slice(0, 5), sizes.slice(5));
    assert.equal(new Set(sizes).size, 5);
    for (const name of ['crumbs', 'ridge', 'leaning', 'bank', 'boulders'])
        assert(pictures.some(([model]) => model === `wall-rubble-${name}`), name);
});

// The spare walls of a tileset can come from another one, where the sprite is a railing.
// This tileset's own list of props doesn't have it, so the wall keeps its painted shape.
test('a railing that this tileset does not list keeps its painted shape', async () => {
    const railing = '99L1', wall = '99L2';
    fences.set(railing, objects.find(o => o.model));
    const folder = mkdtempSync(join(tmpdir(), 'openapoc-live-'));
    try {
        const [source, out] = ['pack.json', 'pack.bin'].map(name => join(folder, name));
        writeFileSync(source, JSON.stringify({id: '48GATE', colors: Array(768).fill(0), shapes: [block], sectors: {},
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
});
