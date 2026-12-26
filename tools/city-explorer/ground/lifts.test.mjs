// node --test ground/lifts.test.mjs
// Lifts and gratings on made-up tilesets, so it needs no game data.
import assert from 'node:assert/strict';
import test from 'node:test';
import {stageFalls, world} from './battle.js';
import {prepare, scene} from './model.js';

const encode = data => Buffer.from(data.buffer, data.byteOffset, data.byteLength).toString('base64');

// One sprite and an empty collision shape for each tag. `cells` lists x, y, z and a tag.
function build(id, size, cells) {
    const tags = [...new Set(cells.map(c => c[3]))], numbers = {}, parts = {};
    tags.forEach((tag, i) => {
        numbers[tag] = 'GLRF'.indexOf(tag[2])*256+i+1;
        parts[numbers[tag]] = [i, 0, false, tag, false];
    });
    const [w, h] = size;
    const records = Uint32Array.from(cells, ([x, y, z, tag]) => ((z*h+y)*w+x)*1024+numbers[tag]);
    const pack = {set: {id}, parts, shapes: [encode(new Uint8Array(1440))], art: encode(new Uint8Array(3185*tags.length).fill(1)),
        chunk: size, size: [1, 1, 1], layouts: [], sectors: {'01': {size, records: encode(records)}}};
    const {vertices, rotor} = prepare(pack, new Array(768).fill(0));
    return {pack, vertices, rotor, map: scene(pack, '01')};
}

// A pad with its rim and field, then a landing, then a storey with only the field.
const shaft = ([se, sw, ne, nw], [cap, rimNW, rimSW, rimNE]) => [
    [1, 1, 0, nw], [2, 1, 0, ne], [1, 2, 0, sw], [2, 2, 0, se],
    ...[0, 1].flatMap(z => [[1, 1, z, rimNW], [2, 1, z, rimNE], [1, 2, z, rimSW], [2, 2, z, cap]]),
    ...[[1, 1], [2, 1], [1, 2], [2, 2]].map(([x, y]) => [x, y, 2, cap])];
const senate = shaft(['01G128', '01G129', '01G130', '01G131'], ['01F126', '01F127', '01F128', '01F129']);
const tubes = shaft(['35G67', '35G68', '35G69', '35G70'], ['35F190', '35F191', '35F192', '35F193']);

const outline = ({map}) => map.batches.map(({z, count, copies, glass, field, effect}) => ({z, count, copies, glass, field, effect}));

test('People Tubes has the lift of the other tilesets', () => {
    const [a, b] = [build('01SENATE', [4, 4, 3], senate), build('35TUBES', [4, 4, 3], tubes)];
    assert(b.rotor, 'no fan');
    assert(b.map.batches.every(b => b.count || b.effect === 'joined'), 'a part of the lift is a flat sprite');
    assert.deepEqual(outline(b), outline(a));
    // Same shapes, in other inks.
    const place = ({map, vertices}) => map.batches.flatMap(({start, count}) =>
        Array.from({length: count}, (_, i) => [...vertices.subarray((start+i)*8, (start+i)*8+6)]));
    assert.deepEqual(place(b), place(a));
});

test('a landing keeps its rim round the beam', () => {
    const {map, vertices} = build('01SENATE', [4, 4, 3], senate);
    const lip = map.batches.filter(b => b.effect === 'rim').map(({z, start, count}) => {
        const corners = new Set();
        for (let i = start*8; i < (start+count)*8; i += 8) if (vertices[i+2] === 4)
            corners.add([vertices[i] > 24, vertices[i+1] > 24].join());
        return [z, corners.size];
    });
    assert.deepEqual(lip, [[1, 4]]);
});

test('the rim of a lift is solid, and only its light is glass', () => {
    // A landing, a one-tile lift and the corner of an open shaft.
    for (const [cells, rims] of [[senate, 1], [tubes, 1], [[[0, 0, 0, '01F130']], 1], [[[0, 0, 0, '35F194']], 1], [[[0, 0, 0, '01F127']], 1]]) {
        const {map, vertices} = build('01SENATE', [4, 4, 3], cells);
        const inks = ({start, count}) => new Set(Array.from({length: count}, (_, i) => vertices[(start+i)*8+2]));
        for (const b of map.batches) if (b.glass) assert(!inks(b).has(4), 'a rim in the glass pass');
        const solid = map.batches.filter(b => !b.glass && b.effect === 'rim');
        assert.equal(solid.length, rims);
        for (const rim of solid) {
            assert(inks(rim).has(4));
            // It has the slots of its light, so damage takes both and no other slot moves.
            const light = map.batches[map.batches.indexOf(rim)-1];
            assert(light.field);
            assert.deepEqual([rim.z, rim.offset, rim.copies], [light.z, light.offset, light.copies]);
        }
        assert.equal(map.batches.reduce((n, b) => n+(b.effect === 'rim' ? 0 : b.copies), 0), cells.length);
    }
});

test('nobody stands on the light of a lift', () => {
    const lift = [['01G128', 1, 1], ['01G129', 0, 1], ['01G130', 1, 0], ['01G131', 0, 0]].map(([tag, x, y]) => [x, y, 0, tag]);
    const cases = {
        'one-tile lift': [[[0, 0, 0, '01F130']], 0], 'one-tile lift of the tubes': [[[0, 0, 0, '35F194']], 0],
        'cap of a tall lift': [[[0, 0, 0, '01F126']], 0],
        // Two units up is the floor under the pad.
        'cone over a pad': [[...lift, [0, 0, 0, '01F126']], 2]
    };
    for (const [name, [cells, to]] of Object.entries(cases)) {
        const {map, vertices} = build('01SENATE', [2, 2, 2], [...cells, [0, 0, 1, '01G1']]), w = world(map);
        const floor = w.parts.find(p => p.z === 1).i;
        const falls = stageFalls({at: [12, 12, 31]}, w, map.batches, vertices, new Map([[floor, 1]]));
        assert.deepEqual(falls.map(f => f.to), [to], name);
    }
});

test('every spelling of a lift field is a field', () => {
    const tags = ['01F130', '04F205', '15F60', '15F61', '15F62', '15F63', '15F64', '35F190', '35F194', '01L52', '02L98', '04L65', '05L72',
        '12L97', '12L98', '12L99', '15L16', '20L54', '22L53', '23L61', '26L69', '33L46', '35L47', '35L48', '35L49', '35L50', '35R39',
        '35R40', '35R41', '35R42', '37R92'];
    const {map} = build('35TUBES', [tags.length, 1, 1], tags.map((tag, i) => [i, 0, 0, tag]));
    for (const {offset, copies, glass, field, count, effect} of map.batches) if (effect !== 'rim') for (let i = 0; i < copies; i++) {
        const tag = tags[map.instances[offset/2+4*i]];
        assert(glass && field && count && map.instances[offset/2+4*i+3]&4, tag);
    }
});

test('the rails of a base grating are cut out by their sprite', () => {
    const {map, vertices} = build('37BASE', [3, 1, 1], [[0, 0, 0, '37G35'], [1, 0, 0, '37G43'], [2, 0, 0, '37G34']]);
    for (const {offset, start, count} of map.batches) {
        const x = map.instances[offset/2];
        assert.equal(Boolean(map.instances[offset/2+3]&4), x < 2);
        if (x === 2) continue;
        // Whole on top: a hole in the shape would break a rail.
        let area = 0;
        for (let i = start*8; i < (start+count)*8; i += 24) if (vertices[i+5] === 1) {
            const [a, b, c] = [0, 8, 16].map(n => vertices.subarray(i+n, i+n+3));
            area += Math.abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))/2;
        }
        assert.equal(area, 576);
    }
});
