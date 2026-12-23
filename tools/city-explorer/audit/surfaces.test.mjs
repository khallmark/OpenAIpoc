// node --test audit/surfaces.test.mjs
// Made-up pictures and the reduced packs in Git, so no game data is needed.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {decode} from '../ground/decode.js';
import {surfaceMap, surfaces} from '../ground/surfaces.js';
import {names} from '../materials/index.js';
import {report, runs} from './surfaces.mjs';

const wall = 1, loop = 4;
const sheets = {
    '01SENATE': [[wall,3,'brick','placed',5,null], [wall,4,'broken brick','damaged',0,null], [wall,9,'spare','unused',0,null],
        [loop,0,'flash','animated',0,[wall,3]], [loop,1,'old flash','unused',0,null]],
    // The same picture under another number, and one that no other map has.
    '02POLICE': [[wall,7,'brick','placed',2,null], [wall,8,'door','placed',1,null]]
};
const tags = {'01SENATE:1:3':'01L3', '02POLICE:1:7':'01L3', '02POLICE:1:8':'02L8'};
const tagOf = (...at) => tags[at.join(':')];
const list = named => report(sheets, tagOf, new Map(named.map(tag => [tag, {}])));
const status = (pictures, hash) => pictures.find(p => p.hash === hash).status;

test('a picture without a material is reported by name', () => {
    const before = list(['01L3','02L8']), after = list(['01L3']);
    assert.equal(before.filter(p => p.status === 'guess').length, 1, 'only the damaged wall is still open');
    assert.deepEqual(after.filter(p => p.status !== before.find(q => q.hash === p.hash).status).map(p => [p.tag, p.status, p.at]),
        [['02L8','guess',['02POLICE:left:8']]]);
});
test('repeats, loops, spare art and dead names are told apart', () => {
    const pictures = list(['01L3','02L8','09L9']), brick = pictures.find(p => p.hash === 'brick');
    assert.deepEqual([brick.placed, brick.at.length], [7,2]);
    assert.equal(status(pictures,'flash'), 'named', 'a frame takes the material of its wall');
    assert.equal(status(pictures,'spare'), 'unused');
    assert.equal(status(pictures,'old flash'), 'unused');
    assert.equal(status(pictures,'broken brick'), 'guess');
    assert.deepEqual(pictures.filter(p => p.status === 'missing').map(p => p.tag), ['09L9']);
});
test('runs join only neighbors', () => {
    const parts = {a:[4,0,0,'02L8'], b:[5,0,0,'02L9'], c:[7,0,0,'02L10'], d:[8,0,0,'02R11'], e:[9,0,0,'05L1']};
    assert.equal(runs(parts, new Map([['02L8'],['02L9'],['02L10'],['02R11']])), '4:02L8-9 7:02L10 8:02R11');
});

const at = (map, sprite, x, y, scale=1) => names[map[((sprite>>5)*80+8+y)*scale*2048*scale+((sprite&31)*64+x)*scale]];
test('glass, frame, wall and trim keep their own number', () => {
    // Police Station: 108 is 02L36, glass in a painted grid. 97 is 02L25, wood
    // under paint in palette blocks 2 and 7. 82 is all paint, and 447 is past
    // the last picture, so no material can ever claim it.
    const width = 2048, height = 8+80*14, pixels = new Uint8Array(4*width*height), ink = i => [i, 255-i, i>>1];
    for (let i=0;i<256;i++) for (let y=0;y<8;y++) for (let x=0;x<8;x++) pixels.set([...ink(i),255], 4*(y*width+8*i+x));
    const place = (sprite, x, y, i, a=255) => pixels.set([...ink(i),a], 4*(((sprite>>5)*80+8+y)*width+(sprite&31)*64+x));
    for (let y=0;y<40;y++) for (let x=0;x<40;x++) {
        place(108, x, y, x<4 ? 230 : y<20 ? 0x62 : 231, x<4 || (x+y)&1 ? 255 : 0);
        place(97, x, y, y<20 ? 0x25 : 0xb2);
        place(143, x, y, [0x21,243,244,245][x/10|0]);
        place(76, x, y, y<20 ? 137 : 25);
    }
    const map = surfaceMap({set:{id:'02POLICE'}, atlas:{width,height,pixels}}).numbers;
    assert.equal(at(map,108,2,10), 'paint');
    assert.equal(at(map,108,21,10), 'glass');
    assert.equal(at(map,108,22,10), 'glass', 'a clear texel in the pane is glass too');
    assert.equal(at(map,108,2,30), 'paint');
    assert.equal(at(map,108,21,30), 'glass', 'dither is glass in the palette block of the frame too');
    assert.equal(at(map,97,10,5), 'paint');
    assert.equal(at(map,97,10,30), 'crosswood');
    assert.equal(at(map,82,10,10), 'paint');
    assert.equal(at(map,447,10,10), null);
    // 143 is 02L99, a lift field over a white rim in inks 240 to 244 and block 2.
    assert.deepEqual([5,15,25,35].map(x => at(map,143,x,10)), ['plastic','plastic','plastic','light'], 'a run names single inks');
    // 76 is 02L2, a yellow tube on tiles that belong to another file.
    assert.equal(at(map,76,10,10), 'light');
    assert.notEqual(at(map,76,10,30), 'light', 'only the lamp shines, not its wall');
    assert.equal(map.slice(0, 2048*8).some(Boolean), false, 'swatches belong to no picture');
});
test('the reduced packs keep the material of every named picture', () => {
    const load = id => {
        const raw = gunzipSync(readFileSync(new URL(`../scenes/ground-${id}.bin`, import.meta.url)));
        return decode(raw.buffer.slice(raw.byteOffset, raw.byteOffset+raw.byteLength));
    };
    const police = surfaceMap(load('02')).numbers, flats = surfaceMap(load('15')).numbers;
    // 404 is 01F130, a lift field over a plastic rim.
    assert.equal(at(police,404,20,30,.5), 'light');
    assert.equal(at(flats,106,20,30,.5), 'glass');
    assert.equal(at(flats,59,20,30,.5), 'paint');
    assert.equal(at(flats,45,24,48,.5), 'fabric');
    assert.deepEqual(new Set([20,22,24,26,28,30,32].map(x => at(police,108,x,40,.5))), new Set(['glass','paint']));
    assert.equal(surfaceMap({...load('40'), set:{id:'00NONE'}}), null);
});
test('every name is a real material', () => {
    for (const [tag, {main, frame, blocks, inks}] of surfaces)
        // A lamp may hang on a wall that no file has named yet.
        for (const n of [...main ? [main, frame] : [], ...blocks.values(), ...inks.values()]) assert(names[n], `${tag}: ${n}`);
});
test('every City map has a material for its shapes, and all of the first street', () => {
    const open = file => { const raw = gunzipSync(readFileSync(new URL(`../scenes/${file}.bin`, import.meta.url))); return raw.buffer.slice(raw.byteOffset, raw.byteOffset+raw.byteLength); };
    const decodeCity = Function(readFileSync(new URL('../decode.js', import.meta.url), 'utf8')+'\nreturn decodeScene;')();
    for (let map=1;map<=5;map++) {
        const {surface,instances} = decodeCity(open(`city-${map}`)), packed = open(`materials-${map}`);
        const [magic,count,area] = new Uint32Array(packed,0,3), table = new Uint32Array(packed,12,count), marks = new Uint8Array(packed,12+4*count);
        assert.deepEqual([magic,area,marks.length], [0x314d504d,surface.length,surface.length], `map ${map} and its materials differ`);
        assert(marks.every(i => i<count) && table.every(entry => (entry>>>24&127)<names.length));
        // Around the crossing of the people tubes in Mega-Primus.
        if (map>1) continue;
        let near = 0, bare = 0;
        for (const {shape:{vertices:v},x,y} of instances) if (Math.hypot(x-1280,y-1280)<170) for (let i=0;i<v.length;i+=8) {
            near++;
            if (!(table[marks[Math.floor(v[i+5])*4096+Math.floor(v[i+4])]]>>>24&127)) bare++;
        }
        assert(near>10000);
        assert.equal(bare, 0, `${bare} of ${near} corners on the street have no material`);
    }
});
