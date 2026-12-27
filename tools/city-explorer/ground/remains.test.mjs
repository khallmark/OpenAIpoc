// node --test ground/remains.test.mjs
// Uses the checked-in reduced packs, without a browser or a rebake.
import assert from 'node:assert/strict';
import {existsSync, readFileSync} from 'node:fs';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {sample, stage, world} from './battle.js';
import {decode} from './decode.js';
import {brittleOf, heapsOf, piles, remainsOf, settle} from './remains.js';

const mesh=name=>({start:name}), sets=Array.from({length:60},(_,i)=>String(i).padStart(2,'0'));
const FLOOR=0, LEFT=1, RIGHT=2, PROP=3;
const list=name=>[1,2,3,4,5].map(n=>mesh(name+n));
const heaps={1:list('left'),2:list('right'),3:list('prop')};

// A column of tiles, two by two and four storeys high. Each part is [x, y, z, kind, sprite].
function column(parts, removals) {
    const index=parts.map(String), fight=settle({size:[2,2,4],instances:Uint16Array.from(parts.flatMap(([x,y,z,kind,sprite=0])=>[x,y,z,sprite<<3|kind])),
        heaps,remains:new Map([[7,heaps[3][2]],[8,mesh('other')]]),brittle:new Set([5<<3|LEFT,5<<3|PROP])},
        removals.map(({part,...r})=>({...r,part:index.indexOf(String(part))})).sort((a,b)=>a.t-b.t));
    const at=t=>Object.fromEntries(piles({size:[2,2,4]},fight,t).map(p=>[p.cell.join(),p.start]));
    return {...fight,at};
}
const ground=[0,0,0,FLOOR], falls=(part,hit=1,lands=0,size=0)=>({part,t:.5,hit,lands,size,cause:'collapse'});
const blown=(part,t=1)=>({part,t,cause:'blast',explosive:true});

test('every heap has a model, and no prop leaves two',()=>{
    for (const set of sets) {
        const leaves=remainsOf(set), sprites=leaves.flatMap(([,list])=>list);
        assert.equal(new Set(sprites).size,sprites.length,set);
        for (const model of [...leaves.map(([model])=>model),...Object.values(heapsOf(set)).flat()])
            assert(existsSync(new URL(`../models/glb/${model}.glb`,import.meta.url)),model);
        for (const list of Object.values(heapsOf(set))) assert.equal(list.length,5);
        // What leaves its own damaged form doesn't fall as well.
        const brittle=brittleOf(set);
        for (const sprite of sprites) assert(!brittle.has(sprite<<3|PROP),`${set} ${sprite}`);
    }
    assert.equal(remainsOf('03').flatMap(([,list])=>list).length,107);
});

test('a falling part leaves a heap where it lands, once it lands',()=>{
    const wall=[0,0,2,LEFT], {at,hushed}=column([ground,wall],[falls(wall)]);
    assert.deepEqual(at(.99),{});
    assert.deepEqual(at(1),{'0,0,0':'left1'});
    assert.deepEqual([...hushed.values()],[1]);
    // The floor between stops it, unless it breaks too.
    const between=[0,0,1,FLOOR], split=breaks=>column([ground,between,wall],[falls(wall,1,1),...breaks]).at(9);
    assert.deepEqual(split([]),{'0,0,1':'left1'});
    assert.deepEqual(split([{part:between,t:1,cause:'crushed'}]),{'0,0,0':'left1'});
});

test('each part that lands adds half its size to the heap, up to the fifth',()=>{
    const slab=[0,0,1,FLOOR], prop=[0,0,1,PROP], rest=[[0,0,2,FLOOR],[0,0,2,PROP],[0,0,3,FLOOR],[0,0,3,PROP]];
    // A floor adds to the heap of props.
    assert.deepEqual(column([ground,slab,prop],[falls(slab,1,0,5),falls(prop,1.1,0,3)]).at(9),{'0,0,0':'prop4'});
    assert.deepEqual(column([ground,slab,prop,...rest],[slab,prop,...rest].map(p=>falls(p,1,0,2))).at(9),{'0,0,0':'prop5'});
});

test('nothing is left where a part of the same kind still stands',()=>{
    const wall=[0,0,2,LEFT], prop=[0,0,2,PROP];
    assert.deepEqual(column([ground,[0,0,0,LEFT],wall],[falls(wall)]).at(9),{});
    assert.deepEqual(column([ground,[0,0,0,PROP],prop],[falls(prop)]).at(9),{});
    // The other wall is no obstacle, and neither is one that is about to fall too.
    assert.deepEqual(column([ground,[0,0,0,RIGHT],wall],[falls(wall)]).at(9),{'0,0,0':'left1'});
    assert.deepEqual(column([ground,[0,0,1,LEFT],wall],[falls(wall),falls([0,0,1,LEFT],3,0,2)]).at(9),{'0,0,0':'left2'});
});

test('a blast leaves the damaged form, or brings down what has none',()=>{
    const listed=[0,0,0,PROP,7], other=[0,0,0,PROP,8], plain=[0,0,0,PROP,9], brittle=[0,0,0,LEFT,5], slab=[0,0,1,FLOOR];
    assert.deepEqual(column([ground,listed],[blown(listed)]).at(1),{'0,0,0':'prop3'});
    assert.deepEqual(column([ground,plain],[blown(plain)]).at(9),{});
    assert.deepEqual(column([ground,brittle],[blown(brittle)]).at(1),{'0,0,0':'left1'});
    assert.deepEqual(column([ground,brittle],[{...blown(brittle),explosive:false}]).at(9),{});
    // Later rubble adds only to a heap in the list.
    assert.deepEqual(column([ground,listed,slab],[blown(listed),falls(slab,2,0,2)]).at(9),{'0,0,0':'prop4'});
    assert.deepEqual(column([ground,other,slab],[blown(other),falls(slab,2,0,2)]).at(9),{'0,0,0':'other'});
});

test('a heap goes down with its floor',()=>{
    const slab=[0,0,2,FLOOR], prop=[0,0,2,PROP,7], {at}=column([ground,slab,prop],[blown(prop),{part:slab,t:3,cause:'blast'}]);
    assert.deepEqual(at(2.9),{'0,0,2':'prop3'});
    assert.deepEqual(at(3.1),{});
    assert.deepEqual(at(9),{'0,0,0':'prop1'});
    // Playing back again undoes it.
    assert.deepEqual(at(.9),{});
});

test('in real fights every heap has room and something under it',()=>{
    const raw=gunzipSync(readFileSync(new URL('../scenes/ground-03.bin',import.meta.url)));
    const {views,atlas,vertices}=decode(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length));
    let walls=0, props=0;
    for (const [view,level,seed] of [['plan0',3,7],['05',3,7],['02',1,42]]) {
        const own=Object.fromEntries(Object.entries(heapsOf('03')).map(([kind,models])=>[kind,models.map(mesh)]));
        const map={...views.find(v=>v.key===view),heaps:own,brittle:brittleOf('03'),
            remains:new Map(remainsOf('03').flatMap(([model,sprites])=>sprites.map(s=>[s,own[3].find(m=>m.start===model)])))};
        const w=world(map), fight=stage(map,{level,seed,atlas,vertices}), settled=settle(map,fight.removals);
        for (let t=0;t<=fight.duration;t+=.21) {
            w.removed.clear();
            for (const s of sample(fight,t).removed) w.removed.add(s);
            for (const {start,cell:[x,y,z]} of piles(map,settled,t)) {
                assert(z===0 || w.alive(x,y,z,FLOOR)!==undefined,`${start} hangs at ${[x,y,z]} after ${t}`);
                if (start.startsWith('wall')) { walls++; continue; }
                props++;
                assert.equal(w.alive(x,y,z,PROP),undefined,`${start} stands in a prop at ${[x,y,z]} after ${t}`);
            }
        }
    }
    assert(walls>0 && props>0,`${walls} at walls, ${props} of props`);
});
