import assert from 'node:assert/strict';
import {test} from 'node:test';
import {collect} from './disc.js';

// Invented one-cell map. Part 2 is the only placed part. Its animation must be
// read from its own 86-byte row. Part 1 is a spare with the closed door flag.
function fixture() {
    const u32=(...n)=>new Uint8Array(new Uint32Array(n).buffer);
    const masks=new Uint8Array(104);
    masks.set(u32(24,24,0x80000000));
    const map=new Uint8Array(3*86);
    map.set([0,0,2,0,0,0,1,1],86+62);
    map.set([1,0,2,0,1,0,0,0],172+62);
    map[172+15]=1;
    const sprite=color=>[1,0,0,0,0,0,1,0,0,0,1,0, ...u32(0), 0,1,0,0,color, ...u32(0xffffffff)];
    const art=new Uint8Array([...sprite(1),...sprite(2),...sprite(3)]);
    const read=path=>{
        if (path.endsWith('LOFTEMPS.DAT')) return masks;
        if (path.endsWith('LOFTEMPS.TAB')) return u32(0,0);
        if (path.endsWith('TACTICAL.PAL')) return new Uint8Array(768);
        if (path.endsWith('PALETTE.PAL')) return new Uint8Array(768).fill(17);
        if (path.endsWith('BUILDING.DAT') || path.endsWith('00.SDT')) return u32(1,1,1);
        if (path.endsWith('00.SMP')) return new Uint8Array([2,0,0,0]);
        if (path.endsWith('MAP.DAT')) return map;
        if (path.endsWith('.TAB')) return u32(0,25,50);
        if (path.endsWith('.PCK')) return art;
        throw Error(path);
    };
    const list=path=>path==='MAPS' ? ['35TUBES','01TEST'] : ['BUILDING.DAT','MAPUNITS','00.SDT'];
    return {read,list,art};
}

test('placed parts precede spares, preserve doors, share art tags and keep the tube palette',()=>{
    const {read,list}=fixture();
    const [one,two]=collect(read,list,{});
    assert.equal(one.id,'01TEST');
    assert.deepEqual(one.parts[2],[0,0,true,'01G2',false]);
    assert.deepEqual(one.parts[1],[1,1,false,'01G2',true]);
    assert.equal(atob(one.art).charCodeAt(0),2);
    assert.equal(atob(one.shapes[0]).charCodeAt(0),1);
    assert.equal(two.parts[2][3],'01G2');
    assert.equal(two.palette[0],17);
    assert.deepEqual(two.colors.slice(-6),[175,0,175,0,175,175]);
});

test('corrupt sprite data aborts the index before any tiles can be published',()=>{
    const {read,list,art}=fixture();
    art[25]=0;
    assert.throws(()=>collect(read,list,{}), /Bad sprite/);
});
