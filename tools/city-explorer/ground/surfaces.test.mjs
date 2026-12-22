// CHROMIUM=/path/to/chrome node ground/surfaces.test.mjs
// Uses the checked-in reduced packs, without an installation or a rebake.
import assert from 'node:assert/strict';
import {launch, out, serve} from '../audit/browser.mjs';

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
    // Isolate the curved glass. Even a fully opaque sprite must not put
    // supports, foliage or filler onto it when seen from behind.
    async function shell(id,key,level,first,last,x,y) {
        const pack=await load(id), map=pack.views.find(v=>v.key===key);
        const batches=map.batches.filter(b=>{
            const sprite=map.instances[b.offset/2+3]>>3;
            return b.glass && sprite>=first && sprite<=last;
        });
        function draw() {
            gpu.setAtlas(pack);
            gpu.setMap({...map,batches});
            gpu.draw({yaw:5*Math.PI/4,pitch:Math.PI/6,x,y,zoom:1,level,
                walls:true,mode:'model',lit:true,profile:'interior'},null);
            const pixels=new Uint8Array(canvas.width*canvas.height*4);
            gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
            return pixels;
        }
        const original=draw();
        // Only the nearest pane shows. Several layers of glass must be as
        // clear as one, apart from highlights and antialiased edges.
        let glass=0, single=0;
        for (let i=3;i<original.length;i+=4) if (original[i]) {
            glass++;
            if (Math.abs(original[i]-128)<3) single++;
        }
        if (single<.9*glass) throw Error(`Stacked glass builds up on ${id}: ${single} of ${glass}`);
        pack.atlas.pixels.fill(255);
        const white=draw();
        if (!original.some((v,i)=>i%4===3 && v>0 && v<255)) throw Error(`Missing curved glass on ${id}`);
        if (!original.every((v,i)=>v===white[i])) throw Error(`Sprite projected onto curved glass on ${id}`);
    }
    await shell(15,'01',2,174,185,-432,-20);
    await shell(18,'11',4,156,179,0,0);
    return [await frame(36,'12',3,-36,52.8,.3),await frame(37,'16',4,0,31.5,1.05)];
}

const server=await serve(out);
let page;
try {
    page=await launch({width:360,height:220,ratio:2});
    await page.go(server.url+'/audit/');
    const [church,access]=await page.run(`(${fields})()`);
    assert.deepEqual(page.errors,[]);
    assert(church>.001,`distant church beams disappeared: ${church}`);
    assert(access>.08,`square access field disappeared: ${access}`);
} finally {
    await page?.close();
    server.close();
}
