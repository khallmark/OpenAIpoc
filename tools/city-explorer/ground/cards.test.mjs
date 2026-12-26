// Parts without a shape of their own, on made-up sprites and shapes.
import assert from 'node:assert/strict';
import test from 'node:test';
import {prepare,scene} from './model.js';
import {stageFalls,world} from './battle.js';

const n=49*65, encode=data=>Buffer.from(data.buffer ?? data).toString('base64');
const bits=solid=>{
    const shape=new Uint8Array(1440);
    for (let i=0;i<11520;i++) if (solid(i%24,Math.floor(i/24)%24,Math.floor(i/576))) shape[i>>3] |= 1<<(i&7);
    return encode(shape);
};
// The sprite of a box, as the original view shows it.
function sprite(X,Y,Z) {
    const image=new Uint8Array(n);
    for (let x=0;x<=X;x+=.25) for (let y=0;y<=Y;y+=.25) for (let z=0;z<=Z;z+=.25)
        if (x===X || y===Y || z===Z || !x || !y) image[Math.min(64,Math.floor(40+(x+y)/2-2*z))*49+Math.floor(24+x-y)]=7;
    return image;
}
const thin=new Uint8Array(n).fill(9,20*49,20*49+40);
const art=[sprite(24,24,2),sprite(3,24,20),sprite(24,3,20),sprite(24,24,20),thin,thin,sprite(24,24,20),sprite(24,24,5)];
const empty=bits(()=>false), slab=bits((x,y,z)=>z<2), post=bits((x,y)=>x>8 && x<16 && y>8 && y<16);
function pack() {
    const image=new Uint8Array(n*art.length);
    art.forEach((a,i)=>image.set(a,i*n));
    // Sprite, shape, cutout, tag, door and the shape of another set.
    const parts={1:[0,0,false,'99G1',false],257:[1,0,false,'99L1',false],513:[2,0,false,'99R1',false],769:[3,0,false,'99F1',false],
        770:[4,0,false,'99F2',false],771:[5,0,false,'99F3',false,1],772:[6,1,false,'99F4',false],
        2:[7,0,false,'99G2',false],3:[7,0,false,'99G3',false,2]};
    const records=Uint32Array.from([1,257,513,769,1024+770,2048+771,3072+772]);
    return {parts,shapes:[empty,post,slab],art:encode(image),chunk:[4,1,1],size:[1,1,1],layouts:[[['00',0,0,0]]],
        sectors:{'00':{size:[4,1,1],records:encode(records)}}};
}

test('a part without a shape borrows one, or takes the block that its sprite fills',()=>{
    const p=pack(), {vertices}=prepare(p,new Uint8Array(768)), size=part=>{
        const {start,count,effect}=p.meshes[p.parts[part][1]], high=[0,0,0];
        for (let i=start*8;i<(start+count)*8;i+=8) for (let j=0;j<3;j++) high[j]=Math.max(high[j],vertices[i+j]);
        return [high.join(),effect];
    };
    assert.deepEqual(size(1),['24,24,2','picture']);
    assert.deepEqual(size(2),['24,24,5','picture'],'a raised pad is as high as its sprite');
    assert.deepEqual(size(3),['24,24,5','picture'],'the lower slab of another set would show its sides on top');
    assert.deepEqual(size(257),['3,24,20','picture']);
    assert.deepEqual(size(513),['24,3,20','picture']);
    assert.deepEqual(size(769),['24,24,20','picture']);
    assert.deepEqual(size(770),['0,0,0',undefined],'a thin glow must stay a card');
    assert.deepEqual(size(771),['16,16,20','picture'],'the shape of the other set');
    assert.deepEqual(size(772),['16,16,20',undefined],'a shape of its own comes first');
});

test('a borrowed shape is only a picture',()=>{
    const p=pack(), {vertices}=prepare(p,new Uint8Array(768)), map=scene(p,'plan0'), w=world(map);
    // Someone falls beside nothing, onto the borrowed post and onto a real one.
    const floor=x=>[...w.parts].find(q=>q.x===x && q.kind===3).i;
    const falls=x=>{
        const cells={cell:(a,b,c)=>c===1 ? [w.parts.length] : [floor(x)],parts:[...w.parts,{kind:0}]};
        return stageFalls({at:[x*24+12,12,31]},cells,map.batches,vertices,new Map([[w.parts.length,1]]));
    };
    assert.deepEqual(falls(2).map(f=>f.to),[0],'a picture holds nobody');
    assert.deepEqual(falls(3).map(f=>f.to),[],'a real post does');
});
