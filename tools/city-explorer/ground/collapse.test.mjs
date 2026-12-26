// node --test ground/collapse.test.mjs
// The original's rules for what falls, on made-up buildings and checked-in reduced packs.
// The expected results come from TACP.EXE. See docs/original-game/findings/battle-collapse.md.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {world} from './battle.js';
import {ruin} from './collapse.js';
import {decode} from './decode.js';
import {strengthsOf} from './strengths.js';

const [FLOOR,LEFT,,PROP]=[0,1,2,3], full=()=>.5;
// Break the listed parts at once, and return what else goes, by place.
function cut(map, parts, roll = full) {
    const w=world(map), gone=new Map(), name=({x,y,z,kind})=>[x,y,z,kind].join();
    const falls=ruin(map,w,roll,(slot,fall)=>gone.set(name(w.parts[slot]),fall));
    const slots=parts.map(p=>w.alive(...p));
    for (const slot of slots) w.removed.add(slot);
    for (const slot of slots) falls.broke(slot,0);
    falls.until(Infinity);
    return gone;
}
const build=(size,parts)=>({size,instances:Uint16Array.from(parts.flat())});
const square=(from,to,z)=>Array.from({length:(to-from+1)**2},(_,i)=>[from+i%(to-from+1),from+Math.floor(i/(to-from+1)),z,FLOOR]);
const open=id=>{
    const raw=gunzipSync(readFileSync(new URL(`../scenes/ground-${id}.bin`,import.meta.url)));
    return decode(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length));
};

test('a corner that loses its post falls, and a floor with three neighbours stays', () => {
    // A 3 by 3 floor on a post under each corner and one under the middle.
    const posts=[[2,2],[4,2],[2,4],[4,4],[3,3]].map(([x,y])=>[x,y,0,LEFT]);
    const map=build([7,7,3],[...square(0,6,0),...square(2,4,1),...posts]);
    assert.deepEqual([...cut(map,[posts[0]]).keys()],[]);
    assert.deepEqual([...cut(map,posts).keys()].sort(),square(2,4,1).map(String).sort());
});

test('a storey takes 26 ticks to fall, and breaks nothing stronger than its impact', () => {
    const map=build([5,5,3],[...square(0,4,0),[2,2,1,FLOOR],[2,2,0,LEFT],[2,2,0,PROP]]);
    const gone=cut(map,[[2,2,0,LEFT]]), {loose,hit,lands,drops}=gone.get('2,2,1,0');
    assert(Math.abs((hit-loose)*36-25)<1.5,`${(hit-loose)*36} ticks`);
    assert.equal(lands,0);
    assert(drops>18 && drops<=20);
    // Size 4 after one storey does 96, more than the 30 of the prop under it.
    assert(gone.has('2,2,0,3'));
});

test('real buildings lose what they lose in the original', () => {
    // One storey of walls cut. The counts are the original's own.
    for (const [set,sector,area,lost] of [
        ['06','07',[8,9],18], ['28','06',[35,28],16], ['36','08',[7,5],61], ['18','02',[12,6],652]
    ]) {
        const map=open(set).views.find(v=>v.key===sector), before=world(map).parts;
        const walls=before.filter(p=>p.z===1 && p.kind && p.x>=area[0] && p.x<area[0]+6 && p.y>=area[1] && p.y<area[1]+6);
        // Its list leaves out the ground storey.
        const gone=[...cut(map,walls.map(p=>[p.x,p.y,p.z,p.kind])).keys()].filter(key=>key.split(',')[2]>0);
        assert.equal(gone.length,lost,`${set} ${sector}`);
    }
});

test('every part on the maps is known', () => {
    for (const id of ['01','25','37','58']) {
        const known=strengthsOf(id);
        for (const {instances} of open(id).views) for (let i=3;i<instances.length;i+=4)
            assert(known.has(instances[i]&~4),`${id} ${instances[i]>>3}/${instances[i]&3}`);
    }
});
