// CHROMIUM=/path/to/chrome node ground/surfaces.test.mjs
// Uses the checked-in reduced packs, without an installation or a rebake.
import assert from 'node:assert/strict';
import {launch, out, serve} from '../audit/browser.mjs';
import {canopyOrder} from './renderer.js';

// A near and a far pane share a mesh. A second mesh sits between them,
// and the upper floor must stay last regardless of the camera direction.
const instances=new Uint16Array([8,1,0,1, 2,1,0,1, 5,1,0,2, 1,1,1,1]);
const order=canopyOrder({size:[10,3,2],instances},[
    {offset:0,copies:2,z:0}, {offset:16,copies:1,z:0}, {offset:24,copies:1,z:1}
],false);
for (const sign of [1,-1,1]) {
    assert.deepEqual(order(sign,0).map(p=>p.offset),sign===1 ? [8,16,0,24] : [0,16,8,24]);
}

async function fields() {
    const {decode}=await import('/ground/decode.js');
    const {renderer}=await import('/ground/renderer.js');
    const canvas=document.createElement('canvas');
    canvas.style='width:360px;height:220px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    async function load(id) {
        const response=await fetch(`/scenes/ground-${id}.bin`);
        return decode(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    }
    async function frame(id,key,level,x,y,zoom) {
        const pack=await load(id);
        gpu.setAtlas(pack);
        gpu.setMap(pack.views.find(v=>v.key===key));
        gpu.draw({yaw:Math.PI/4,pitch:Math.PI/6,x,y,zoom,level,walls:true,mode:'model',lit:true,
            profile:id===37 ? 'base' : 'interior',spill:1},null);
        const data=new Uint8Array(canvas.width*canvas.height*4);
        gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
        if (gl.getError()) throw Error(`WebGL error on ${id}/${key}`);
        let cyan=0;
        for (let i=0;i<data.length;i+=4) if (data[i+1]-data[i]>95 && data[i+2]-data[i]>55) cyan++;
        return cyan/(data.length/4);
    }
    // Isolate the dome. Even a fully opaque sprite must not put a second
    // set of supports onto the glass when seen from behind.
    const pack=await load(15), map=pack.views.find(v=>v.key==='01');
    const batches=map.batches.filter(b=>{
        const sprite=map.instances[b.offset/2+3]>>3;
        return b.glass && sprite>=174 && sprite<=185;
    });
    function dome() {
        gpu.setAtlas(pack);
        gpu.setMap({...map,batches});
        gpu.draw({yaw:5*Math.PI/4,pitch:Math.PI/6,x:-432,y:-20,zoom:1,level:2,
            walls:true,mode:'model',lit:true,profile:'interior'},null);
        const pixels=new Uint8Array(canvas.width*canvas.height*4);
        gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
        return pixels;
    }
    const original=dome();
    pack.atlas.pixels.fill(255);
    const white=dome();
    if (!original.some((v,i)=>i%4===3 && v>0 && v<255)) throw Error('Missing translucent dome');
    if (!original.every((v,i)=>v===white[i])) throw Error('Sprite projected onto dome');
    return [await frame(36,'12',3,-36,52.8,.3),await frame(37,'16',4,0,31.5,1.05)];
}

// Paint a carpet green, and both its lower right trim and the space around it
// red. Any red on the slab would draw a line along every join.
async function floorJoins() {
    const {decode}=await import('/ground/decode.js');
    const {renderer}=await import('/ground/renderer.js');
    const response=await fetch('/scenes/ground-15.bin');
    const pack=decode(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const map=pack.views.find(v=>v.key==='01'), sprite=21;
    const width=2048, height=pack.atlas.height*width/pack.atlas.width, pixels=new Uint8Array(width*height*4);
    for (let i=0;i<pixels.length;i+=4) pixels.set([255,0,0,255],i);
    const left=sprite%32*64+8, top=(sprite>>5)*80+16;
    for (let y=38;y<=63;y++) for (let x=0;x<48;x++)
        if (Math.abs(x-23.5)<2+2*Math.min(y-38,63-y) && x+2*y<147)
            pixels.set([0,255,0,255],4*((top+y)*width+left+x));
    const canvas=document.createElement('canvas');
    canvas.style='width:360px;height:220px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    gpu.setAtlas({...pack,atlas:{width,height,pixels}});
    const batches=map.batches.filter(b=>!b.z).flatMap(b=>Array.from({length:b.copies},(_,i)=>({...b,offset:b.offset+8*i,copies:1})))
        .filter(b=>map.instances[b.offset/2+3]===sprite*8);
    gpu.setMap({...map,batches});
    gpu.draw({yaw:Math.PI/4,pitch:Math.PI/2,x:0,y:0,zoom:3,level:1,walls:true,mode:'model',lit:false,profile:'interior'},null);
    const data=new Uint8Array(canvas.width*canvas.height*4);
    gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
    let floor=0, filler=0;
    for (let i=0;i<data.length;i+=4) if (data[i+3]) { floor++; if (data[i]>data[i+1]) filler++; }
    return [floor,filler];
}

const server=await serve(out);
let page;
try {
    page=await launch({width:360,height:220,ratio:2});
    await page.go(server.url+'/audit/');
    const [church,access]=await page.run(`(${fields})()`);
    const [floor,filler]=await page.run(`(${floorJoins})()`);
    assert.deepEqual(page.errors,[]);
    // Each tile's top corner is one point between the carpet and the filler.
    assert(floor>10000 && filler<floor/1000,`${filler} of ${floor} floor pixels show the trim or filler around the carpet`);
    assert(church>.001,`distant church beams disappeared: ${church}`);
    assert(access>.08,`square access field disappeared: ${access}`);
} finally {
    await page?.close();
    server.close();
}
