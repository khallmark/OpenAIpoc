import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {lightsAt,projection} from './shot.js';
import {firstSurface} from './city.js';
import {groundShot} from './ground.js';
import {arsenal,alienItems} from '../ground/arsenal.js';

test('ground picks invert the camera including floor height, pan and zoom',()=>{
    const view=projection([120,72,30],Math.PI/4,Math.PI/6,2*Math.SQRT2,Math.sqrt(8/3),-11,25);
    const p=[144,72,50], screen=view.screen(p);
    assert.ok(Math.abs(screen[0]-37)<1e-8 && Math.abs(screen[1]+31)<1e-8);
    for (const pitch of [.21,Math.PI/2]) {
        const camera=projection([50,70,10],1.27,pitch,3,Math.sqrt(8/3),34,17);
        const point=camera.plane(...camera.screen(p),50);
        assert.ok(point.every((x,i)=>Math.abs(p[i]-x)<1e-8));
    }
});

test('city uses the nearest triangle from either side and clears an open span',()=>{
    const walls=[31,12].map(x=>({x,y:0,low:5,high:15,radius:10}));
    const vertices=({x})=>[-10,10,0].flatMap(y=>[x,y,y?5:15,0,0,0,0,0]);
    const cast=(a,b,z)=>firstSurface(walls,vertices,[a,0,z],[b,0,z]);
    assert.deepEqual(cast(0,48,9),{point:[12,0,9],id:1});
    assert.equal(cast(48,0,9).id,0);
    assert.equal(cast(0,48,4).id,-1);
    assert.equal(cast(0,11,8).id,-1);
    assert.equal(cast(0,12,8).id,1);
});

test('flash, moving round and impact use unscaled coordinates and expire on seek',()=>{
    const shot={fire:1,impact:2,from:[4,9,11],to:[10,23,7],color:[.3,1,.5],radius:20};
    assert.deepEqual(lightsAt(shot,1.5).map(l=>l.position),[[7,16,9]]);
    assert.deepEqual(lightsAt(shot,2)[0].position,shot.to);
    assert.deepEqual(lightsAt(shot,4),[]);
    assert.deepEqual(lightsAt(shot,0),[]);
    const [flash,round]=lightsAt(shot,1);
    assert.ok(flash.intensity>round.intensity && round.radius>0);
});

test('a wall stops both shooters, breaks on impact and returns after reset',()=>{
    const map={size:[5,1,1],instances:[0,1,2,3,4].flatMap(x=>[x,0,0,0]).concat([2,0,0,1])};
    for (const alien of [false,true]) {
        const fire=()=>groundShot(map,null,alien,alien?'dimension':'launcher',[12,12,2],[104,12,11],[8,0,9]);
        const shot=fire();
        assert.deepEqual(shot.from,[20,12,11]);
        assert.deepEqual(shot.to,[48,12,11]);
        const hit=shot.frame(shot.impact+.05);
        assert.equal(hit.units[0].alien,alien);
        assert.deepEqual([...hit.removed],[5]);
        assert.equal(shot.frame(0).removed.size,0);
        assert.deepEqual(fire().frame(shot.impact+.05),hit);
    }
    assert.throws(()=>groundShot(map,null,false,'plasma',[46,12,2],[100,12,11]),/barrel/);
    assert.throws(()=>groundShot(map,null,false,'plasma',[-1,12,2],[100,12,11]),/floor/);
});

test('every item of the arsenal repeats exactly, resets clean and only live rounds break walls',()=>{
    const cells=[];
    for (let y=0;y<5;y++) for (let x=0;x<6;x++) cells.push(x,y,0,0);
    const map={size:[6,5,1],instances:[...cells,4,2,0,1]};
    const finite=v=>typeof v==='number' ? !Number.isNaN(v) : !v || typeof v!=='object' || Object.values(v).every(finite);
    assert.deepEqual(alienItems.filter(id=>!arsenal[id]),[]);
    for (const [id,item] of Object.entries(arsenal)) {
        const use=()=>groundShot(map,null,false,id,[36,60,2],item.work ? [84,60,2] : [112,60,11],[8,0,9]);
        const shot=use(), again=use();
        let seen=0;
        // Seek backwards: nothing may carry over from a later moment.
        for (let t=shot.duration;t>0;t-=.31) {
            const frame=shot.frame(t);
            assert.ok(finite(frame),`${id} at ${t}`);
            assert.deepEqual(again.frame(t),frame,id);
            seen=Math.max(seen,frame.sprites.length+frame.beams.length+frame.fields.length);
        }
        assert.ok(seen>0,`${id} shows nothing`);
        const start=shot.frame(0), end=shot.frame(shot.duration);
        assert.equal(start.sprites.length+start.beams.length+start.fields.length+start.removed.size,0,`${id} is not clean at rest`);
        if (item.soft || item.work) assert.equal(end.removed.size,0,`${id} broke the building`);
    }
    assert.deepEqual([...groundShot(map,null,false,'grenade',[36,60,2],[112,60,11],[8,0,9]).frame(5).removed],[30]);
    // A sword that reaches nothing leaves no mark.
    assert.equal(groundShot(map,null,false,'sword',[12,60,2],[90,60,11],[8,0,9]).frame(1).scorch.length,0);
});

test('every item shows each of its layers when it should',()=>{
    // When each layer first and last shows, in seconds from the first impact,
    // and the most of it at once.
    // After an intended change, run this file with LAYERS=1 to write the table
    // again, and check the difference by eye.
    const cells=[];
    for (let y=0;y<9;y++) for (let x=0;x<12;x++) cells.push(x,y,0,0);
    const map={size:[12,9,1],instances:[...cells,8,4,0,1]}, seen={};
    for (const [id,item] of Object.entries(arsenal)) {
        const shot=groundShot(map,null,false,id,[item.reach ? 156 : 60,108,2],item.work ? [156,108,2] : [240,108,11],[8,0,9]), layers=seen[id]={};
        for (let i=0;i<=shot.duration*20;i++) {
            const {sprites,beams,fields,lights,scorch}=shot.frame(i/20), when=+(i/20-shot.impact).toFixed(2);
            const count={};
            for (const layer of [...sprites.map(s=>s.shape),...beams.map(()=>'beam'),...fields.map(()=>'shell'),...lights.map(()=>'light'),...scorch.map(()=>'scorch')])
                count[layer]=(count[layer] ?? 0)+1;
            for (const [layer,n] of Object.entries(count)) layers[layer]=[layers[layer]?.[0] ?? when,when,Math.max(n,layers[layer]?.[2] ?? 0)];
        }
    }
    const file=new URL('layers.json',import.meta.url);
    if (process.env.LAYERS) writeFileSync(file,`{\n${Object.entries(seen).map(([id,l])=>`  "${id}": ${JSON.stringify(l)}`).join(',\n')}\n}\n`);
    assert.deepEqual(seen,JSON.parse(readFileSync(file,'utf8')));
});
