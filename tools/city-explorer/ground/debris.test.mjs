// node --test ground/debris.test.mjs
// Uses the checked-in reduced packs, without a browser or a rebake.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {RISE, fitReleases, sample, stage, world} from './battle.js';
import {check, parse} from '../models/validate.mjs';
import {breakage, loose, versions} from './debris.js';
import {decode} from './decode.js';
import {metalOf} from './props.js';

function open(id, view = 0) {
    const raw = gunzipSync(readFileSync(new URL(`../scenes/ground-${id}.bin`, import.meta.url)));
    const {set, views, atlas, vertices} = decode(raw.buffer.slice(raw.byteOffset, raw.byteOffset+raw.length));
    return {set: set.id, map: views[view], atlas, vertices};
}
const police = open('02');
const fights = [[1,42], [2,42], [2,7], [2,8], [3,42]].map(([level, seed]) =>
    ({level, seed, plain: stage(police.map, {...police, level, seed})}));
const all = [-Infinity, Infinity];

test('a staged burst leaves the fitted barrel and stays independent of later poses', () => {
    const fight = stage(police.map, {...police, level:2, seed:7});
    const rounds = fight.shots.filter(s => s.weapon==='autocannon');
    assert.equal(rounds.length, 3);
    const tip = u => [u.at[0]+12, u.at[1]-2, u.at[2]+3];
    fitReleases(fight, tip);
    for (const s of rounds) {
        const frame = sample(fight, s.fire, all, tip);
        const start = tip(frame.units[s.unit]);
        assert.ok(frame.beams.some(b => b.from.every((v,i) => v===start[i] && v===b.to[i])));
        const later = sample(fight, s.fire+.001, all, () => [1,2,3]);
        assert.deepEqual(later.sprites.find(p => p.shape==='star').at, [1,2,3]);
        assert.ok(later.beams.some(b => b.to.every((v,i) => Math.abs(v-start[i])<1e-6)));
    }
});

test('the look changes only what is drawn of the debris', () => {
    for (const {level, plain} of fights) {
        const before = structuredClone({...plain, acts: []});
        const versions = [breakage(police.map, plain, police), breakage(police.map, plain, {...police, limit: 0})];
        assert.deepEqual(structuredClone({...plain, acts: []}), before);
        assert(versions[0].pieces.length > 100);
        assert.equal(versions[1].pieces.length, 0);
        for (const broken of versions) for (let t = 0; t <= plain.duration; t += .37) {
            const {boxes, ...now} = sample(broken, t, [-Infinity, level*20]);
            const {boxes: old, ...then} = sample(plain, t, [-Infinity, level*20]);
            assert.deepEqual(now, then);
            assert(boxes.length <= old.length);
        }
    }
});

test('pieces replace boxes without adding to them', () => {
    for (const {plain} of fights) {
        const {pieces, debris} = breakage(police.map, plain, police);
        assert(pieces.length <= 1024 && pieces.length+debris.length <= plain.debris.length);
        assert.equal(breakage(police.map, plain, {...police, limit: 50}).pieces.length <= 50, true);
        // Every part gives way to its own pieces at the moment it goes. A heap builds up once they land.
        const lost = new Map(plain.removals.map(r => [r.part, r.t]));
        for (const p of pieces) assert(p.material==='bed' ? p.legs[0].t >= lost.get(p.part) : p.legs[0].t===lost.get(p.part));
    }
});

test('pieces start inside their part and settle on something that stands', () => {
    for (const {plain} of fights) {
        const {pieces} = breakage(police.map, plain, police), w = world(police.map);
        for (const {part, material, legs: [{from}]} of pieces) {
            if (material==='bed' || material==='lip') continue;
            const {x, y, z} = w.parts[part];
            assert(from.every((v, i) => v >= [x*24-2, y*24-2, z*20][i] && v <= [x*24+26, y*24+26, z*20+20][i]), `part ${part} starts at ${from}`);
        }
        for (const r of plain.removals) w.removed.add(r.part);
        // Broken lips hang from a floor that stands. Everything else has had time to land.
        for (const {part, legs: [{from}], order: [axis], flip: [into]} of pieces.filter(p => p.material==='lip' && p.end===Infinity)) {
            const cell = [Math.floor(from[0]/24), Math.floor(from[1]/24)];
            cell[axis] = Math.round(from[axis]/24)-(into > 0 ? 1 : 0);
            assert(w.alive(...cell, w.parts[part].z, 0)!==undefined, `a lip hangs from nothing at ${from}`);
        }
        const down = pieces.filter(p => p.material!=='lip' && !(p.end < Infinity));
        const settled = loose(down, plain.duration+9, all);
        assert.equal(settled.length, down.length);
        for (const {at: [x, y, z]} of settled) {
            const near = [];
            for (let level = 0; level < w.D; level++) for (const i of w.cell(Math.floor(x/24), Math.floor(y/24), level) || [])
                if (!w.removed.has(i)) near.push(w.parts[i].kind===0 ? level*20+2 : level*20+20);
            const gap = z-Math.max(0, ...near.filter(top => top <= z));
            assert(gap < 14, `a piece floats ${gap.toFixed(1)} above the floor at ${[x,y,z]}`);
        }
    }
});

test('a heap grows only as the parts above it come down', () => {
    let waited = 0;
    for (const {plain} of fights) {
        const {parts} = world(police.map);
        for (const bed of breakage(police.map, plain, police).pieces.filter(p => p.material==='bed')) {
            const {x, y} = parts[bed.part], floor = bed.legs[0].from[2];
            const falls = plain.removals.filter(({part: i}) => parts[i].x===x && parts[i].y===y && parts[i].z*20+20 > floor);
            const height = t => Math.abs(loose([bed], t, all)[0]?.axes[2][2] ?? 0);
            const end = Math.min(bed.end, plain.duration+9)-.01, full = height(end);
            for (const {t} of falls) {
                // One part makes at most 6.4 units of rubble, and each later one 4.2 more, drawn at RISE to the unit.
                const down = falls.filter(r => r.t < t).length, most = down ? 2.2+4.2*down : 0;
                if (t >= end) continue;
                assert(height(t)*RISE <= most+1e-6, `${height(t)} of rubble at ${x},${y} after ${down} parts`);
                if (down && height(t) < full-.1) waited++;
            }
        }
    }
    assert(waited > 0);
});

test('the order parts are drawn in changes nothing but their slots', () => {
    const slots = police.map.instances, instances = slots.slice(), last = slots.length/4-1;
    for (let i = 0; i <= last; i++) instances.set(slots.subarray(4*i, 4*i+4), 4*(last-i));
    const map = {...police.map, instances};
    for (const {level, seed, plain} of fights) {
        const other = stage(map, {...police, level, seed}), {pieces} = breakage(map, other, police);
        assert.deepEqual(other.debris, plain.debris);
        assert.deepEqual(other.removals.map(r => ({...r, part: last-r.part})), plain.removals);
        assert.deepEqual(pieces.map(p => ({...p, part: last-p.part})), breakage(police.map, plain, police).pieces);
    }
});

test('the model holds every piece a fight can ask for', () => {
    const file = readFileSync(new URL('../models/glb/debris.glb', import.meta.url)), {nodes, meshes, materials} = parse(file).json;
    assert.deepEqual(check(file, 'debris').errors, []);
    const drawn = new Map(nodes.filter(n => n.mesh!==undefined).map(n => [n.name, n]));
    for (const [name, count] of Object.entries(versions)) for (let i = 0; i < count; i++) {
        const node = drawn.get(`${name}_${i}`);
        assert(node?.extras.half.length===3, `no ${name}_${i}`);
        for (const {attributes, material} of meshes[node.mesh].primitives)
            assert(attributes.TEXCOORD_1!==undefined && materials[material].pbrMetallicRoughness.baseColorTexture, `${name}_${i} is not finished`);
    }
    for (const {plain} of fights) for (const {shape} of breakage(police.map, plain, police).pieces) assert(drawn.has(shape), `no ${shape}`);
});

test('scraps of carpet land with their pile up', () => {
    // A scrap has no underside, so one that lands on its face draws dark.
    let scraps = 0;
    for (const [level, seed] of [[1,24], [1,40], [1,23]]) {
        const plain = stage(police.map, {...police, level, seed});
        const cloth = breakage(police.map, plain, police).pieces.filter(p => p.shape.startsWith('cloth'));
        for (const {axes} of loose(cloth, plain.duration+9, all)) assert(axes[2][2] > 0, 'a scrap lies on its face');
        scraps += cloth.length;
    }
    assert(scraps > 20);
});

test('a tileset without materials keeps its boxes', () => {
    const {plain} = fights[0];
    assert.equal(breakage(police.map, plain, {...police, set: '01'}), plain);
});

test('robots break into metal parts of their own colors in any tileset', () => {
    const school = open('04', 12), level = 1, teal = [.1, .6, .6];
    const plain = stage(school.map, {...school, level, seed: 5}), {parts} = world(school.map);
    const metal = new Map([...metalOf(school.set).keys()].map(sprite => [sprite, [teal]]));
    const robots = plain.removals.filter(r => metal.has(parts[r.part].sprite)), ids = new Set(robots.map(r => parts[r.part].id));
    assert(robots.length > 5 && robots.length < plain.removals.length);
    const {pieces, debris} = breakage(school.map, plain, {...school, metal});
    // Only the robots' boxes go, and never for more pieces than there were boxes.
    assert.deepEqual(debris, plain.debris.filter(d => !ids.has(d.part)));
    assert(pieces.length <= plain.debris.length-debris.length);
    for (const {part, t} of robots) {
        const own = pieces.filter(p => p.part===part);
        assert(own.length > 1 && own.every(p => p.legs[0].t===t), `robot ${part} left ${own.length} parts`);
        for (const {paint: [r, g]} of own) assert(g > 1.5*r, `a robot's part is ${r.toFixed(2)} red, ${g.toFixed(2)} green`);
    }
    assert.equal(pieces.length, pieces.filter(p => robots.some(r => r.part===p.part)).length);
});

test('concrete drops into the hole and light parts fly', () => {
    const {plain} = fights[1], w = world(police.map), out = {fill: [], metal: []};
    const {pieces} = breakage(police.map, plain, police);
    for (const {part, material, legs} of pieces) {
        const {center} = w.parts[part], {to} = legs.at(-1);
        out[material]?.push(Math.hypot(to[0]-center[0], to[1]-center[1]));
    }
    const mean = list => list.reduce((a, b) => a+b, 0)/list.length;
    // Half a tile, against more than a whole one.
    assert(mean(out.fill) < 12 && mean(out.metal) > 20, `${mean(out.fill)} ${mean(out.metal)}`);
});

test('boards take their color from the floor they were', () => {
    // The published atlas, where a sprite is surrounded by clear texels. Only the top of
    // each floor tile is painted, where the renderer's paintUV() reads it.
    const {plain} = fights[1], size = 2048, pixels = new Uint8Array(size*size*4);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
        const v = y%80-16, across = Math.abs(x%64-8-24);
        if (v >= 36+across/2 && v <= 60-across/2) pixels.set([200, 100, 20, 255], 4*(y*size+x));
    }
    const boards = breakage(police.map, plain, {set: police.set, atlas: {width: size, height: size, pixels}}).pieces
        .filter(p => p.material==='wood' && !p.piles && p.scale[0]===1);
    assert(boards.length > 50);
    for (const {paint: [r, , b]} of boards) assert(r > 2*b, `a board is ${r.toFixed(2)} red, ${b.toFixed(2)} blue`);
});
