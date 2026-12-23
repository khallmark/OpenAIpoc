// node --test ground/remains.test.mjs
// Uses the checked-in reduced packs, without a browser or a rebake.
import assert from 'node:assert/strict';
import {existsSync, readFileSync} from 'node:fs';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {sample, stage, world} from './battle.js';
import {decode} from './decode.js';
import {piled, piles, remainsOf} from './remains.js';

const raw=gunzipSync(readFileSync(new URL('../scenes/ground-03.bin',import.meta.url)));
const {views,atlas,vertices}=decode(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length));
const lists=remainsOf('03'), leaves=new Map(lists.flatMap(([model,sprites])=>sprites.map(s=>[s,{start:model,count:3}])));
const fights=[['plan0',3,7],['05',3,7],['02',1,42]].map(([view,level,seed])=>{
    const map={...views.find(v=>v.key===view),remains:leaves};
    return {map,w:world(map),fight:stage(map,{level,seed,atlas,vertices})};
});

test('every pile has a model, and no prop has two',()=>{
    for (const [model] of lists) assert(existsSync(new URL(`../models/glb/${model}.glb`,import.meta.url)),model);
    assert.equal(leaves.size,lists.reduce((n,[,sprites])=>n+sprites.length,0));
    assert.deepEqual(remainsOf('02'),[]);
});

test('a pile stands where a prop was destroyed, for as long as its floor does',()=>{
    let stood=0, fell=0;
    for (const {map,w,fight} of fights) {
        assert.deepEqual(piles(map,new Set(),new Set()),[]);
        const lost=new Map(fight.removals.map(r=>[r.part,r]));
        for (let t=0;t<=fight.duration;t+=.21) {
            const {removed,wrecked}=sample(fight,t), found=new Map(piles(map,removed,wrecked).map(p=>[p.cell.join(),p.start]));
            for (const {i,x,y,z,kind,sprite} of w.parts) {
                if (kind!==3 || !lost.has(i)) continue;
                const gone=lost.get(i), floor=w.alive(x,y,z,0), key=[x,y,z].join();
                const whole=floor!==undefined && !(lost.get(floor)?.t<=t);
                const due=gone.t<=t && gone.cause==='blast' && leaves.has(sprite);
                assert.equal(found.get(key),due && whole ? leaves.get(sprite).start : undefined,`${key} at ${t}`);
                if (due) whole ? stood++ : fell++;
            }
        }
    }
    assert(stood>0 && fell>0,`${stood} stood, ${fell} fell`);
});

test('only a prop that leaves a pile throws no boxes',()=>{
    let quiet=0, loud=0;
    for (const {map,w,fight} of fights) {
        const {removed,wrecked}=sample(fight,fight.duration), ids=piled(map,removed,wrecked);
        const thrown=new Set(sample(fight,fight.duration).boxes.map(b=>b.part));
        for (const {part,t} of fight.removals) {
            const {id,x,y,z}=w.parts[part], now=sample(fight,t);
            const left=piles(map,now.removed,now.wrecked).some(p=>p.cell.join()===[x,y,z].join()) && w.parts[part].kind===3;
            assert(thrown.has(id),`${id} threw nothing to begin with`);
            assert.equal(ids.has(id),left,`${id} at ${t}`);
            left ? quiet++ : loud++;
        }
    }
    assert(quiet>0 && loud>0,`${quiet} quiet, ${loud} loud`);
});
