import test from 'node:test';
import assert from 'node:assert/strict';
import {begin,differences,record} from '../audit/tour.mjs';
import {launch,serve} from '../audit/browser.mjs';
import {createPlayer} from './player.js';

test('every frame rate reaches a cut on the same tick',()=>{
    for(const rate of [60,30,10]){
        const player=createPlayer({ticksPerSecond:144,scenes:[{ticks:2016}]}),seen=[];
        player.playing=player.ready=true;
        for(let n=0;n<14*rate;n++){if(n%(rate/10)===0)seen.push(player.tick);player.step(1/rate)}
        assert.deepEqual(seen,Array.from({length:140},(_,i)=>i*144/10),`${rate} fps`);
        assert.ok(player.ended);
    }
});

// Runs in Chromium on the built site. Two fresh pages must agree at any frame
// rate, and the check itself must notice one camera key out of place.
test('a shot repeats exactly, and a moved camera key is noticed',{timeout:600000},async()=>{
    const server=await serve('build/audit');
    const run=async(rate,setup)=>{
        const page=await launch({width:640,height:360,ratio:1});
        try{await begin(page,server.url,{shot:'novice-flight'});return await record(page,rate,setup)}
        finally{await page.close()}
    };
    try{
        const first=await run(60);
        assert.ok(first.length>=200);
        assert.deepEqual(differences(first,await run(10)),[]);
        assert.notDeepEqual(differences(first,await run(60,"const {scenes}=tour.tour,s=scenes[1];scenes[1]={...s,camera:{...s.camera,keys:s.camera.keys.map((key,i)=>i===2?{landmark:'9'}:key)}}")),[]);
    }finally{server.close()}
});
