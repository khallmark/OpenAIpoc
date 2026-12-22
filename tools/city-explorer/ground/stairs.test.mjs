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
    });
}
