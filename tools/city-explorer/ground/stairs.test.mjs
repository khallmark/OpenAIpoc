import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {gunzipSync} from 'node:zlib';
import {decode} from './decode.js';
import {repairStairs} from './stairs.mjs';

const unpack=raw=>decode(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength));

for (const [id,runner,border] of [['01',252,261],['15',344,354]]) {
    test(`Ground ${id}: fit the stairs in the shipped pack without moving damage slots`,()=>{
        const raw=gunzipSync(readFileSync(new URL(`../scenes/ground-${id}.bin`,import.meta.url)));
        const before=unpack(raw);
        const result=gunzipSync(repairStairs(raw,before));
        const after=unpack(result);
        assert.equal(repairStairs(result,after),undefined);
        assert(after.tops.includes(border));
        const found=new Set();
        for (const [i,view] of after.views.entries()) {
            assert.deepEqual(view.instances,before.views[i].instances);
            for (const {start,count,offset,copies} of view.batches) {
                const sprite=view.instances[offset/2+3]>>3;
                if (start*8>=before.vertices.length) {
                    // A wall can share a collision box with a stair border.
                    for (let j=1;j<copies;j++) assert.equal(view.instances[offset/2+4*j+3]>>3,sprite);
                }
                if (sprite!==runner && sprite!==border) continue;
                const ink=sprite===runner ? 163 : 18;
                assert.equal(after.atlas.pixels[16*ink+3],255);
                for (let k=start*8;k<(start+count)*8;k+=8) {
                    if (after.vertices[k+5]===1 && after.vertices[k]===0) {
                        assert.equal(after.vertices[k+6],-ink);
                        found.add(sprite);
                    }
                }
            }
        }
        assert.deepEqual(found,new Set([runner,border]));

        // Cream and slate, as the original sprites paint them. These parts
        // climb along y, so x tells the outer walls from the parapet.
        // Each wall is edged like its steps, to hide it where runners join.
        const cream=18, slate=229, carpet=165, stone=235, uphill=border, downhill=border+8;
        const walls={}, treads=new Set();
        for (const view of after.views) for (const {start,count,offset} of view.batches) {
            const sprite=view.instances[offset/2+3]>>3;
            if (start*8<before.vertices.length || ![runner,uphill,downhill].includes(sprite)) continue;
            for (let k=start*8;k<(start+count)*8;k+=8) {
                // Stone treads share the cream ink but keep their grain.
                if (sprite!==runner && after.vertices[k+5]===1 && Math.abs(after.vertices[k]-12)>4 && after.vertices[k+6]===-cream) treads.add(after.vertices[k+7]);
                if (Math.abs(after.vertices[k+3])<.9) continue;
                const part=`${sprite} ${Math.abs(after.vertices[k]-12)>11 ? 'wall' : 'parapet'}`;
                (walls[part]??=new Set()).add(-after.vertices[k+6]);
                assert.equal(after.vertices[k+7],1,`${part} has a generated pattern`);
            }
        }
        assert.deepEqual(treads,new Set([0]),'the stone treads lost their grain');
        assert.deepEqual(walls,{
            [`${runner} wall`]:new Set([cream,carpet]),
            [`${uphill} wall`]:new Set([slate,stone]), [`${uphill} parapet`]:new Set([cream]),
            [`${downhill} wall`]:new Set([cream,stone]), [`${downhill} parapet`]:new Set([cream]),
        });
        for (const [ink,color] of [[cream,[231,227,182]],[slate,[73,73,81]]])
            assert(color.every((v,i)=>Math.abs(after.atlas.pixels[16*ink+i]-v)<=8),`ink ${ink} is missing from the reduced atlas`);
    });
}
