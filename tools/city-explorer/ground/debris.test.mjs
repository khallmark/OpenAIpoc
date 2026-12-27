// node --test ground/debris.test.mjs
// Uses the checked-in reduced packs, without a browser or a rebake.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {RISE, fitReleases, sample, stage, stageFalls, world} from './battle.js';
import {check, parse} from '../models/validate.mjs';
import {breakage, loose, versions} from './debris.js';
import {decode} from './decode.js';
import {names} from '../materials/index.js';
import {packed} from './packed.js';
import {metalOf, unpack} from './props.js';
import {surfaces} from './surfaces.js';

function open(id, view = 0) {
    const raw = gunzipSync(readFileSync(new URL(`../scenes/ground-${id}.bin`, import.meta.url)));
    const {set, views, atlas, vertices} = decode(raw.buffer.slice(raw.byteOffset, raw.byteOffset+raw.length));
    return {set: set.id, map: views[view], atlas, vertices};
}
const police = open('02');
const fightsOf = place => [[1,42], [2,42], [2,7], [2,8], [3,42]].map(([level, seed]) =>
    ({level, seed, plain: stage(place.map, {...place, level, seed})}));
const fights = fightsOf(police);
const all = [-Infinity, Infinity];

test('a collapsing floor drops a soldier onto the police prop rim, not through it', () => {
    const {map, vertices} = police, w = world(map);
    const floor = w.alive(15,36,4,0), prop = w.alive(15,36,3,3);
    const fall = until => stageFalls({at:[372,876,91]},w,map.batches,vertices,new Map([[floor,1],[prop,until]]));
    assert(Math.abs(fall(Infinity)[0].to-78.88)<.001);
    assert(fall(1.05)[0].to<67, 'a prop lost in midair cannot catch the boots');
    assert.equal(fall(2)[1].t,2, 'losing the support restarts the fall');
});

test('a thin lip catches the boots only when their footprint reaches it', () => {
    const w = world({size:[1,1,3],instances:[0,0,2,0, 0,0,0,3]});
    const vertices = [[15,0,8],[15,24,8],[16,12,8]].flatMap(p=>[...p,0,0,0,0,0]);
    const fall = x => stageFalls({at:[x,12,51]},w,[{start:0,count:3,offset:8,copies:1}],vertices,new Map([[0,0]]));
    assert.equal(fall(12)[0].to,8);
    assert.equal(fall(11.7)[0].to,0);
});

test('a neighbouring floor supports a boot across an edge but not past a clear corner', () => {
    const w = world({size:[2,2,2],instances:[0,0,1,0, 1,1,1,0]});
    const fall = x => stageFalls({at:[x,22,31]},w,[],[],new Map([[0,1]]));
    assert.deepEqual(fall(22),[]);
    assert.equal(fall(21)[0].to,0);
});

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
        // A part that came loose falls whole. It gives way to its pieces when it hits something.
        const lost = new Map(plain.removals.map(r => [r.part, r.hit ?? r.t]));
        const loose = new Map(plain.removals.map(r => [r.part, r.t]));
        for (const {material, part, legs: [{t}]} of pieces)
            assert(material==='bed' ? t >= lost.get(part) : t===(material==='lip' ? loose : lost).get(part));
    }
});

test('pieces start inside their part and settle on something that stands', () => {
    for (const {plain} of fights) {
        const {pieces} = breakage(police.map, plain, police), w = world(police.map);
        const drops = new Map(plain.removals.map(r => [r.part, r.drops ?? 0]));
        for (const {part, material, legs: [{from}]} of pieces) {
            if (material==='bed' || material==='lip') continue;
            const {x, y, z} = w.parts[part], low = z*20-drops.get(part);
            assert(from.every((v, i) => v >= [x*24-2, y*24-2, low][i] && v <= [x*24+26, y*24+26, low+20][i]), `part ${part} starts at ${from}`);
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
    // The original has no heaps of its own for this one.
    const chamber = open('39');
    let waited = 0;
    for (const {plain} of fightsOf(chamber)) {
        const {parts} = world(chamber.map);
        for (const bed of breakage(chamber.map, plain, chamber).pieces.filter(p => p.material==='bed')) {
            const {x, y} = parts[bed.part], floor = bed.legs[0].from[2];
            const falls = plain.removals.filter(({part: i}) => parts[i].x===x && parts[i].y===y && parts[i].z*20+20 > floor);
            const height = t => Math.abs(loose([bed], t, all)[0]?.axes[2][2] ?? 0);
            const end = Math.min(bed.end, plain.duration+9)-.01, full = height(end);
            for (const {t: loose, hit: t = loose} of falls) {
                // One part makes at most 6.4 units of rubble, and each later one 4.2 more, drawn at RISE to the unit.
                const down = falls.filter(r => (r.hit ?? r.t) < t).length, most = down ? 2.2+4.2*down : 0;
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

test('every tileset breaks into what its parts are made of', () => {
    // Pieces of glass must not come from a wall of flesh. The shapes each material may leave:
    const leaves = {glass: /^shard/, steel: /^(strip|tube)/, wood: /^(board|sliver|plaster|crumb)/, tissue: /^cloth/, chitin: /^(plaster|crumb)/, stone: /^(block|plaster|grit|crumb)/};
    const seen = new Set();
    for (const id of ['07', '18', '22', '41', '50']) {
        const pack = open(id), tags = new Map(unpack(packed[id])), {parts} = world(pack.map);
        for (const seed of [7, 42]) {
            const plain = stage(pack.map, {...pack, level: 1, seed}), {pieces, debris} = breakage(pack.map, plain, pack);
            assert((pieces.length > 0)===(plain.removals.length > 0) && pieces.length+debris.length <= plain.debris.length, `${pieces.length} pieces on ${id}`);
            const lost = new Set(plain.removals.map(r => parts[r.part].id));
            assert(debris.every(d => !lost.has(d.part)), `boxes are left on ${id}`);
            for (const {part, shape, material} of pieces) {
                const made = names[surfaces.get(tags.get(parts[part].sprite))?.main];
                if (!leaves[made] || material==='lip') continue;
                assert.match(shape, leaves[made], `${made} on ${id} left a ${shape}`);
                seen.add(made);
            }
        }
    }
    assert.deepEqual([...seen].sort(), Object.keys(leaves).sort());
});

test('robots break into metal parts of their own colors in any tileset', () => {
    const school = open('04', 12), level = 1, teal = [.1, .6, .6];
    const plain = stage(school.map, {...school, level, seed: 5}), {parts} = world(school.map);
    const metal = new Map([...metalOf(school.set).keys()].map(sprite => [sprite, [teal]]));
    const robots = plain.removals.filter(r => metal.has(parts[r.part].sprite)), ids = new Set(robots.map(r => parts[r.part].id));
    assert(robots.length > 5 && robots.length < plain.removals.length);
    const {pieces, debris} = breakage(school.map, plain, {...school, metal});
    // Never more pieces than there were boxes.
    assert(debris.every(d => !ids.has(d.part)));
    assert(pieces.length <= plain.debris.length-debris.length);
    for (const {part, t} of robots) {
        const own = pieces.filter(p => p.part===part);
        assert(own.length > 1 && own.every(p => p.legs[0].t===t), `robot ${part} left ${own.length} parts`);
        for (const {paint: [r, g]} of own) assert(g > 1.5*r, `a robot's part is ${r.toFixed(2)} red, ${g.toFixed(2)} green`);
    }
    assert(pieces.every(p => (p.material==='robot')===robots.some(r => r.part===p.part)));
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
