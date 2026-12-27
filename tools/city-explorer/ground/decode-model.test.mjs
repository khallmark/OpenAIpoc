import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {readModel} from './library.js';

test('deck railing keeps every decoded corner without copying accessor buffers',()=>{
    const buffer=new Uint8Array(readFileSync(new URL('../models/glb/deck-railing.glb',import.meta.url))).buffer;
    // Node's Blob may slice each embedded image. Count only non-image reads.
    const size=new DataView(buffer).getUint32(12,true);
    const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,size)));
    const images=doc.images.map(image=>doc.bufferViews[image.bufferView]);
    let copies=0;
    buffer.slice=(start,end)=>{
        if (!images.some(v=>start===28+size+v.byteOffset && end-start===v.byteLength)) copies++;
        return ArrayBuffer.prototype.slice.call(buffer,start,end);
    };
    const model=readModel(buffer);
    assert.deepEqual([model,...model.levels].map(m=>m.faces.length),[220,164]);
    // Snapshot of the original reader, including normals, UVs, materials and level errors.
    assert.equal(createHash('sha256').update(JSON.stringify(model)).digest('hex'),
        '01e3d7ee859634c9aec8c6207513d457d17ed9220ec873a972788aebc3dc14c7');
    assert.equal(copies,0);
});

test('interleaved corners and strided indices decode alike at unaligned offsets',()=>{
    function triangle(pad) {
        const doc={
            scenes:[{nodes:[0]}],nodes:[{mesh:0}],materials:[{name:'test.plate'}],
            meshes:[{primitives:[{attributes:{POSITION:0,NORMAL:1},indices:2,material:0}]}],
            bufferViews:[{byteOffset:pad,byteStride:24},{byteOffset:pad+72,byteStride:4}],
            accessors:[0,12].map(byteOffset=>({byteOffset,bufferView:0,type:'VEC3',componentType:5126,count:3}))
                .concat({bufferView:1,type:'SCALAR',componentType:5123,count:3})
        };
        const json=JSON.stringify(doc), size=Math.ceil(json.length/4)*4, start=28+size+pad;
        const buffer=new ArrayBuffer(start+84), data=new DataView(buffer);
        data.setUint32(12,size,true);
        new Uint8Array(buffer,20,size).set(new TextEncoder().encode(json.padEnd(size)));
        for (let i=0;i<3;i++) {
            data.setFloat32(start+i*24,i+.5,true);
            data.setFloat32(start+i*24+16,1,true);
            data.setUint16(start+72+i*4,2-i,true);
        }
        return readModel(buffer);
    }
    const aligned=triangle(0);
    assert.deepEqual(aligned.faces[0].corners.map(c=>c.at[0]),[2.5,1.5,.5]);
    assert.deepEqual(triangle(1),aligned);
});
