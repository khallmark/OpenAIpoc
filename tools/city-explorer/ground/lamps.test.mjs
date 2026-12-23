// node ground/lamps.test.mjs
// Small made-up rooms, so no game data is needed.
import assert from 'node:assert/strict';
import {detail, findLamps, lampRooms, retraceLamps, sealBlock, traceLamps} from './lamps.js';

const size = [16,6,2], [w, h] = size;
const slot = (x, y, z) => 4*(x+w*(y+h*z));
const lamp = (x, y, z) => ({position:[(x+.5)*24, (y+.5)*24, z*20+10], color:[1,.5,.25], radius:120, intensity:1});
const at = (light, x, y, z) => light[4*(x*detail+w*detail*(y*detail+h*detail*z*detail))];
function room() {
    const stops = new Uint8Array(w*h*size[2]*4);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) stops[slot(x, y, 1)] = 255; // The ceiling
    return stops;
}

const open = room(), lamps = [lamp(4,2,0)];
const lit = traceLamps(size, open, lamps);
assert(at(lit,6,2,0) > 60, 'a lamp lights the room around it');
assert(at(lit,6,2,0) > at(lit,8,2,0), 'light fades with distance');
assert.equal(at(lit,14,2,0), 0, 'light ends at its reach');
assert.equal(at(lit,4,2,1), 0, 'a ceiling stops light');

// The wall stands on the low X edge of column 6, with a doorway in row 5.
const walled = room();
for (let y = 0; y < 5; y++) walled[slot(6, y, 0)+1] = 255;
const split = traceLamps(size, walled, lamps);
assert(at(split,5,1,0) > 60, 'the lamp still lights its own side');
assert(at(split,7,1,0) < at(lit,7,1,0)/3, 'a wall casts a shadow');
assert(at(split,6,5,0) > at(split,6,1,0), 'light gets out through the doorway');

// Even light stays wherever no lamp is near.
const wide = [40,6,2], rooms = lampRooms(wide, lamps);
assert.equal(rooms[4+40*2], 255, 'the room around a lamp is lamplit');
assert.equal(rooms[30+40*2], 0, 'a far room keeps its even light');

const buried = room();
sealBlock(size, buried, 4, 2, 0);
const sealed = traceLamps(size, buried, lamps);
assert([[3,2],[5,2],[4,1],[4,3]].every(([x, y]) => at(sealed,x,y,0) === 0), 'a lamp inside solid rock stays dark');

// Relighting around damage must match tracing the whole map again.
function relights([w, h, d], before, after, changed) {
    const whole = [w, h, d], patched = traceLamps(whole, ...before), {origin, size:part, light} = retraceLamps(whole, ...after, changed);
    for (let z = 0; z < part[2]; z++) for (let y = 0; y < part[1]; y++) {
        const row = 4*part[0]*(y+part[1]*z);
        patched.set(light.subarray(row, row+4*part[0]), 4*(origin[0]+w*detail*(origin[1]+y+h*detail*(origin[2]+z))));
    }
    assert.deepEqual(patched, traceLamps(whole, ...after), 'damage relights exactly what changed');
    return part;
}
const two = [...lamps, lamp(12,3,0)];
relights(size, [walled, two], [open, two], [0,1,2,3,4].map(y => [6,y,0]));

// On a large map only a box around the damage is traced. Walls and lamps lie
// inside it, across its edges and beyond them, and one lamp breaks.
const large = [40,30,30], tile = (x, y, z) => 4*(x+40*(y+30*z)), intact = new Uint8Array(40*30*30*4);
for (let z = 0; z < 30; z++) for (let y = 0; y < 30; y++) for (let x = 0; x < 40; x++) {
    if (z%3 === 0) intact[tile(x,y,z)] = 255;
    if (x%7 === 2 && y%5) intact[tile(x,y,z)+1] = 255;
    if (y%6 === 1 && x%4) intact[tile(x,y,z)+2] = 60;
}
const holed = intact.slice(), hole = [[20,15,15],[21,15,15],[23,16,15]];
for (const [x, y, z] of hole) holed.fill(0, tile(x,y,z), tile(x,y,z)+3);
const standing = [[17,14,15],[26,18,16],[9,15,15],[31,12,14],[20,4,15],[21,27,16],[20,15,3],[22,14,27],[2,2,2],[38,28,28]].map(at => lamp(...at));
const patch = relights(large, [intact, [...standing, lamp(20,15,15)]], [holed, standing], hole);
assert(patch.every((n, k) => n < large[k]*detail), 'only part of a large map is traced again');

// 37BASE sprite 119 is a wall lamp. Broken parts move out of the map.
const cells = Uint16Array.of(3,2,0,119<<3|1, 5,2,65535,119<<3|1, 6,2,0,7<<3|1);
const [found, ...rest] = findLamps('37BASE', size, cells);
assert.equal(rest.length, 0, 'only the standing lamp shines');
assert(found.position[0] > 72 && found.position[0] < 84, 'a wall lamp hangs just in front of its wall');

// 50SENSO sprite 346 throws its beam along +X, and 331 hangs and shines down.
const [studio] = findLamps('50SENSO', size, Uint16Array.of(6,2,0,346<<3|3)), beam = traceLamps(size, open, [studio]);
assert(at(beam,8,2,0) > 60, 'a studio lamp lights what it faces');
assert(at(beam,4,2,0) < at(beam,8,2,0)/4, 'only stray light gets behind a studio lamp');
const backdrop = room();
for (let y = 0; y < h; y++) backdrop[slot(8, y, 0)+1] = 255;
assert(at(traceLamps(size, backdrop, [studio]),9,2,0) < at(beam,9,2,0)/4, 'a wall stops the beam');
const [spot] = findLamps('50SENSO', size, Uint16Array.of(6,2,1,331<<3|3)), under = traceLamps(size, new Uint8Array(open.length), [spot]);
assert(at(under,6,2,0) > 60 && at(under,9,2,1) < at(under,6,2,0)/4, 'a hanging spotlight lights the floor under it');
console.log('lamps ok');
