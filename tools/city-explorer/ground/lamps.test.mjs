// node ground/lamps.test.mjs
// Small made-up rooms, so no game data is needed.
import assert from 'node:assert/strict';
import {detail, findLamps, retraceLamps, sealBlock, traceLamps} from './lamps.js';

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

const buried = room();
sealBlock(size, buried, 4, 2, 0);
const sealed = traceLamps(size, buried, lamps);
assert([[3,2],[5,2],[4,1],[4,3]].every(([x, y]) => at(sealed,x,y,0) === 0), 'a lamp inside solid rock stays dark');

// Breaking the wall must give the same light as tracing the open room.
const two = [...lamps, lamp(12,3,0)], patched = traceLamps(size, walled, two);
const {origin, size:part, light} = retraceLamps(size, open, two, [0,1,2,3,4].map(y => [6,y,0]));
for (let z = 0; z < part[2]; z++) for (let y = 0; y < part[1]; y++) {
    const row = 4*part[0]*(y+part[1]*z);
    patched.set(light.subarray(row, row+4*part[0]), 4*(origin[0]+w*detail*(origin[1]+y+h*detail*(origin[2]+z))));
}
assert.deepEqual(patched, traceLamps(size, open, two), 'damage relights exactly what changed');

// 37BASE sprite 119 is a wall lamp. Broken parts move out of the map.
const cells = Uint16Array.of(3,2,0,119<<3|1, 5,2,65535,119<<3|1, 6,2,0,7<<3|1);
const [found, ...rest] = findLamps('37BASE', size, cells);
assert.equal(rest.length, 0, 'only the standing lamp shines');
assert(found.position[0] > 72 && found.position[0] < 84, 'a wall lamp hangs just in front of its wall');
console.log('lamps ok');
