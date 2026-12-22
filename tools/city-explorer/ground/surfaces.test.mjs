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
    // The reduced packs lose the checkerboard, so draw flat panes with it.
    // Look straight down on a stack, listed from the bottom up.
    const paints=[[0,[224,32,32]],[0,[32,224,32]],[1,[32,32,224]]]; // Which half, color
    const width=2048, height=80, pixels=new Uint8Array(width*height*4);
    paints.forEach(([half,rgb],i)=>{
        for (let y=0;y<height;y++) for (let x=0;x<64;x++) {
            if ((x+y+half)&1) pixels.set([...rgb,255],4*(y*width+64*(i+1)+x));
        }
    });
    const corners=[[0,0],[24,0],[24,24],[0,0],[24,24],[0,24]];
    const vertices=new Float32Array(corners.flatMap(([x,y])=>[x,y,2,0,0,1,24+x-y,40+(x+y)/2]));
    function stack(...panes) {
        const instances=new Uint16Array(panes.flatMap(([sprite,z])=>[0,0,z,sprite<<3]));
        gpu.setAtlas({vertices,atlas:{width,height,pixels},set:{id:'TEST'}});
        gpu.setMap({size:[1,1,3],instances,batches:panes.map(([,z],i)=>
            ({start:0,count:6,copies:1,offset:8*i,z,glass:true}))});
        gpu.draw({yaw:Math.PI/4,pitch:Math.PI/2,x:0,y:0,zoom:4,level:3,walls:true,mode:'model',lit:false,profile:'interior'},null);
        const pixel=new Uint8Array(4);
        gl.readPixels(canvas.width/2,canvas.height/2,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
        return [...pixel];
    }
    const [red,green,blue]=[1,2,3];
    // At one texel per pixel the sprites themselves show, and the filler in
    // their clear texels must not. These tiles cover the same pixels. Moving
    // by a pixel swaps which half of the screen each one paints.
    const filled=pixels.slice();
    for (let i=0;i<filled.length;i+=4) if (!filled[i+3]) filled.set([255,0,255],i);
    function native(rear,front,x) {
        const instances=new Uint16Array([0,0,0,rear<<3, 5,5,3,front<<3]);
        gpu.setAtlas({vertices,atlas:{width,height,pixels:filled},set:{id:'TEST'}});
        gpu.setMap({size:[6,6,4],instances,batches:[[0,0],[8,3]].map(([offset,z])=>
            ({start:0,count:6,copies:1,offset,z,glass:true}))});
        const zoom=1/devicePixelRatio;
        gpu.draw({yaw:Math.PI/4,pitch:Math.PI/6,x:x*zoom,y:-16*zoom,zoom,level:4,walls:true,mode:'model',lit:false,profile:'interior'},null);
        const block=new Uint8Array(16);
        gl.readPixels(canvas.width/2,canvas.height/2,2,2,gl.RGBA,gl.UNSIGNED_BYTE,block);
        return [0,4,8,12].map(i=>[...block.slice(i,i+4)]);
    }
    const sprites=[[red,blue],[blue,red]].flatMap(([a,b])=>[0,1].map(x=>native(a,b,x)));
    const layers={
        sprites,
        green:stack([green,1]), blue:stack([blue,1]), sameHalf:stack([red,0],[green,1]),
        bothHalves:stack([red,0],[blue,1]), swapped:stack([blue,0],[red,1]),
        three:stack([red,0],[green,1],[blue,2]), coplanar:stack([red,1],[blue,1])
    };
    await shell(15,'01',2,174,185,-432,-20);
    await shell(18,'11',4,156,179,0,0);
    return [layers,await frame(36,'12',3,-36,52.8,.3),await frame(37,'16',4,0,31.5,1.05)];
}

const server=await serve(out);
let page;
try {
    page=await launch({width:360,height:220,ratio:2});
    await page.go(server.url+'/audit/');
    const [layers,church,access]=await page.run(`(${fields})()`);
    assert.deepEqual(page.errors,[]);
    const near=(a,b)=>a.every((v,i)=>Math.abs(v-b[i])<=3);
    const over=(top,below)=>top.map((v,i)=>i===3 ? 255 : v+below[i]);
    const {green,blue,sameHalf,bothHalves,swapped,three,coplanar}=layers, red=[green[1],green[0],green[2],green[3]];
    assert(Math.abs(green[3]-128)<3 && green[1]>4*green[0],`one pane is half clear: ${green}`);
    assert(near(sameHalf,green),`a pane on the same pixels must hide the one behind: ${sameHalf}`);
    // Each half shows its own pane, and nothing shows through both.
    assert(near(bothHalves,over(blue,red)),`panes on opposite pixels must mix and close: ${bothHalves}`);
    assert(near(swapped,bothHalves),`either half can be in front: ${swapped}`);
    assert(near(three,over(blue,green)),`a third pane must stay hidden: ${three}`);
    assert(near(coplanar,bothHalves),`panes in one plane must both show: ${coplanar}`);
    // Every pixel shows the red or the blue pane, two of each per block.
    for (const block of layers.sprites) {
        const paint=block.map(([r,g,b,a])=>a!==255 || g>60 ? 'other' : r>150 && b<60 ? 'red' : b>150 && r<60 ? 'blue' : 'other');
        assert.deepEqual(paint.sort(),['blue','blue','red','red'],`filler shows at 1:1: ${JSON.stringify(layers.sprites)}`);
    }
    assert(church>.001,`distant church beams disappeared: ${church}`);
    assert(access>.08,`square access field disappeared: ${access}`);
} finally {
    await page?.close();
    server.close();
}
