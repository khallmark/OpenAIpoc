import test from 'node:test';
import assert from 'node:assert/strict';
import {lightsAt,projection} from './shot.js';
import {firstSurface} from './city.js';
import {groundShot} from './ground.js';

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
