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
import {bindings, fences} from './props.js';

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
        return JSON.parse(data.subarray(data.length - data.readUInt32LE(16)));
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
    }
});
