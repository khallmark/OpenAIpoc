import assert from 'node:assert/strict';
import {existsSync,readFileSync} from 'node:fs';
import test from 'node:test';
import {gunzipSync} from 'node:zlib';
import {decode} from './decode.js';
import {repairSlopes} from './slopes.mjs';

const unpack=raw=>decode(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength));
const release=new URL('../build/viewer-ground-v4-ground-full/',import.meta.url);

// The mesh and sprite drawn for one part of a cell.
function drawn({views}, key, at, kind) {
    const view=views.find(v=>v.key===key) ?? views[0];
    for (const {start,count,offset,copies} of view.batches) for (let i=offset/2;i<offset/2+4*copies;i+=4) {
        if (view.instances.subarray(i,i+3).join()===at && (view.instances[i+3]&3)===kind)
            return {start,count,sprite:view.instances[i+3]>>3};
    }
    assert.fail(`${key} ${at}: nothing drawn`);
}
function points({vertices}, {start,count}) {
    return Array.from({length:count},(_,i)=>[...vertices.subarray((start+i)*8,(start+i)*8+8)]);
}
// Heights of a mesh at the corners of its tile, as [x,y,height].
function corners(pack, mesh) {
    const top=new Map();
    for (const [x,y,z] of points(pack,mesh)) if (x%24===0 && y%24===0) top.set(`${x},${y}`,Math.max(z,top.get(`${x},${y}`) ?? 0));
    return Object.fromEntries(top);
}

for (const [format,root] of [['reduced',new URL('../scenes/',import.meta.url)],['full',release]]) {
    const skip=!existsSync(root) && 'needs the viewer-ground-v4 release';
    const load=id=>gunzipSync(readFileSync(new URL(`ground-${id}.bin`,root)));
    const repair=id=>{
        const raw=load(id), before=unpack(raw), result=gunzipSync(repairSlopes(raw,unpack(raw)));
        return {before,result,after:unpack(result)};
    };

    for (const id of ['07','08','12','27','35','51','52','53','54','55','56','57','58']) {
        test(`Ground ${id} ${format}: smooth the slopes without moving damage slots`,{skip},()=>{
            const {before,result,after}=repair(id);
            assert.equal(repairSlopes(result,unpack(result)),undefined,'repaired twice');
            for (const [i,view] of after.views.entries()) {
                const old=before.views[i];
                assert.equal(view.instances.length,old.instances.length);
                for (let j=0;j<view.instances.length;j++) {
                    const part=j%4===3;
                    assert.equal(part ? view.instances[j]&3 : view.instances[j],part ? old.instances[j]&3 : old.instances[j]);
                }
                assert.deepEqual(view.classic,old.classic);
            }
            assert.deepEqual(after.atlas.pixels.subarray(0,before.atlas.pixels.length),before.atlas.pixels);
        });
    }

    test(`Port ${format}: smooth ramps keep both rails and take their twin's paint`,{skip},()=>{
        const {before,after}=repair('08');
        assert.deepEqual(corners(after,drawn(after,'03','7,11,0',3)),{'0,0':12,'24,0':12,'0,24':2,'24,24':2});
        // The far rail and its panel stand inside the ramp's tile, above the slope.
        const high=(at,kind,edge)=>points(after,drawn(after,'03',at,kind)).filter(([x,y,z])=>x<edge && y>23 && z>8).length;
        assert(high('7,11,0',3,5)>0,'missing far rail');
        assert(high('9,11,0',1,2)>0,'missing near rail');
        // 08F78 climbs away from the original camera and borrows from 08F74.
        const own=drawn(before,'03','7,11,0',3).sprite, {sprite}=drawn(after,'03','9,7,1',3);
        const {width,pixels}=after.atlas, scale=2048/width, shift=format==='full' ? 65 : 64;
        const pixel=(s,u,v)=>pixels.subarray(4*(((s%32)*64+8+u)/scale+((s>>5)*80+16+v)/scale*width)).subarray(0,3);
        let painted=0;
        for (let v=20;v<56;v+=2) for (let u=8;u<40;u+=2) {
            assert.deepEqual(pixel(sprite,u,shift+v),pixel(own,u,v));
            if (pixel(own,u,v).some(c=>c>0)) painted++;
        }
        assert(painted>200);
    });

    test(`UFO 2 ${format}: rock faces keep their floor and the real corner`,{skip},()=>{
        const {before,after}=repair('52');
        const run=drawn(after,'plan0','32,16,1',3), corner=drawn(after,'plan0','33,16,1',3);
        assert.notEqual(run.start,corner.start,'rock corner was flattened');
        assert.deepEqual(drawn(after,'plan0','39,40,0',0),drawn(before,'plan0','39,40,0',0),'floor changed under the rock');
    });

    test(`UFO 1 ${format}: a corner rock in a straight run takes the straight face`,{skip},()=>{
        // Solid earth behind 55,21 decides which way the face climbs.
        const {after}=repair('51');
        const middle=drawn(after,'plan0','55,21,0',3);
        assert.equal(middle.sprite,drawn(after,'plan0','54,21,0',3).sprite);
        assert.deepEqual(corners(after,middle),{'0,0':20,'24,0':20,'0,24':2,'24,24':2});
    });

    test(`Port ${format}: refuse a pack whose sprites do not match the table`,{skip},()=>{
        // 08F74 lends its paint, 08F84 is an ordinary slope and 08L45 a wall part.
        for (const [sprite,tag] of [[220,'08F74'],[224,'08F84'],[112,'08L45']]) {
            const raw=load('08'), pack=unpack(raw);
            for (const {instances} of pack.views) for (let i=3;i<instances.length;i+=4) {
                if (instances[i]>>3===sprite) instances[i]=instances[i]&7;
            }
            assert.throws(()=>repairSlopes(raw,pack),new RegExp(`08PORT: sprite ${sprite} is not drawn as ${tag}`));
        }
    });

    test(`Police ${format}: leave other packs alone`,{skip},()=>{
        const raw=load('02');
        assert.equal(repairSlopes(raw,unpack(raw)),undefined);
    });
}
