import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {lightsAt,projection} from './shot.js';
import {firstSurface} from './city.js';
import {groundShot} from './ground.js';
import {soundEvents} from './ordnance.js';
import {arsenal,alienItems} from '../ground/arsenal.js';

test('City uses the fitted gun sample and a single split before fragment impacts',()=>{
    const round=(row,fire,impact)=>({w:{row,guided:row===24},fire,impact,quiet:row===24});
    const events=soundEvents({rounds:[round(15,0,1),round(24,1.03,2),round(24,1,3)]});
    assert.deepEqual(events.map(e=>[e.time,e.file.split('/').pop()]),
        [[0,'ruptmult'],[1,'mbspread'],[2,'explosn2'],[3,'explosn2']]);
    assert.deepEqual([17,21,22].map(row=>soundEvents({rounds:[round(row,0,1)]})[0].file),
        ['strategc/weapons/marsdef','strategc/weapons/marsplas','strategc/weapons/mars_glm']);
});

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

test('each round detaches at release while flash and laser follow the posed grip',()=>{
    const map={size:[6,1,1],instances:[0,1,2,3,4,5].flatMap(x=>[x,0,0,0])};
    const tip=u=>[20+u.time,12,u.aim[2]-Math.min(1,u.since*20)];
    const use=id=>groundShot(map,null,false,id,[12,12,2],[129,12,14],tip);
    for (const id of ['lawpistol','m4000','autocannon','autocannonAP','autocannonIN']) {
        const shot=use(id);
        for (const r of shot.rounds) {
            assert.deepEqual(r.from,[20+r.fire,12,14]);
            // A slower round from the previous release can still be airborne.
            const frame=shot.frame(r.fire+.025), head=frame.beams.findLast(b=>b.color===arsenal[id].color);
            assert.deepEqual(frame.sprites.find(s=>s.shape==='star').at,tip(frame.units[0]));
            assert.ok(Math.hypot(...head.to.map((v,i)=>v-head.from[i]))<=9.00001);
            assert.ok(Math.abs(head.from[2]-(14+(r.to[2]-14)*.025/(r.impact-r.fire)))<1e-6);
        }
    }
    const laser=use('sniper'), frame=laser.frame(laser.fire+.01);
    assert.deepEqual(frame.beams[0].from,tip(frame.units[0]));
    assert.deepEqual(frame.beams[0].to,laser.to);
});

test('AP, HE and incendiary share cannon timing but only explosive payloads add a blast sample',()=>{
    const map={size:[6,1,1],instances:[0,1,2,3,4,5].flatMap(x=>[x,0,0,0])};
    const use=id=>groundShot(map,null,false,id,[12,12,2],[109,12,11]);
    for (const [id,extra] of [['autocannonAP',[]],['autocannon',['explosn1']],['autocannonIN',['firexpls']]]) {
        const shot=use(id), events=soundEvents(shot,id);
        assert.equal(shot.rounds[1].fire,shot.fire+34/144);
        assert.equal(shot.impact,shot.fire+88/352);
        assert.deepEqual(events.filter(e=>e.time===shot.impact).map(e=>e.file.split('/').pop()),['bullet3',...extra]);
        assert.equal(events.filter(e=>e.file==='tactical/weapons/megcanon').length,3);
    }
    const gas=use('stungas');
    assert.deepEqual(lightsAt(gas,gas.impact),[]);
    assert.equal(soundEvents(gas,'stungas').at(-1).file,'tactical/explosns/gasexpls');
    const mine=use('boomeroid');
    const hops=soundEvents(mine,'boomeroid').filter(e=>e.file==='tactical/weapons/boomroid');
    assert.equal(hops.length,4);
    assert.ok(hops.every(e=>e.time>mine.fire && e.time<mine.impact));
});

test('stun current and gas leave the same wall that high explosive destroys',()=>{
    const map={size:[5,1,1],instances:[0,1,2,3,4].flatMap(x=>[x,0,0,0]).concat([2,0,0,1])};
    const use=id=>groundShot(map,null,false,id,[12,12,2],[104,12,11]);
    for (const id of ['stun','stungas']) {
        const shot=use(id), frame=shot.frame(shot.impact+.5);
        assert.ok(frame.beams.length);
        assert.equal(frame.scorch.length+frame.removed.size+frame.shake,0);
        assert.equal(frame.sprites.some(s=>s.shape==='fire'),false);
    }
    const he=use('launcher'), frame=he.frame(he.impact+.05);
    assert.ok(frame.removed.has(5) && frame.shake>0 && frame.sprites.some(s=>s.shape==='fire'));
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
            // JSON has no negative zero when a frame lands just before impact.
            const {sprites,beams,fields,lights,scorch}=shot.frame(i/20), when=+(i/20-shot.impact).toFixed(2)+0;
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
