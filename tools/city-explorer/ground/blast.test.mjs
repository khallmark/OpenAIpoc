// CHROMIUM=/path/to/chrome node ground/blast.test.mjs
// Draws one Heavy Launcher blast with a whole floor above it.
import assert from 'node:assert/strict';
import {launch, out, serve} from '../audit/browser.mjs';

async function blast() {
    const {decode}=await import('/ground/decode.js');
    const {renderer}=await import('/ground/renderer.js');
    const {impactAt,random,sample,spans,world}=await import('/ground/battle.js');
    const {arsenal}=await import('/ground/arsenal.js');
    const response=await fetch('/scenes/ground-02.bin');
    const pack=decode(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const map=pack.views.find(v=>v.key==='plan0');
    const canvas=document.createElement('canvas');
    canvas.style='width:480px;height:300px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    gpu.setAtlas(pack);
    gpu.setMap(map);
    // On the floor of the fourth storey. No damage, so the floor above stays.
    const at=[276,924,63], yaw=Math.PI/4, pitch=.9, zoom=4;
    const tl={units:[],shots:[],blasts:[],debris:[],removals:[],particles:[],lights:[],scorch:[],hits:[],acts:[]}, w=world(map);
    impactAt(tl,w,{...arsenal.launcher,power:0},'launcher',0,{point:at,normal:[0,0,1],part:null},random(7),()=>[.5,.5,.5],spans(w),new Set(),{z:3});
    tl.particles.sort((a,b)=>a.t-b.t);
    const [u,v,z]=[at[0]-map.size[0]*12,at[1]-map.size[1]*12,at[2]-map.size[2]*10].map((n,i)=>n*(i===2 ? 2.30940108 : Math.SQRT2));
    const across=u*Math.sin(yaw)-v*Math.cos(yaw), up=z*Math.cos(pitch)-(u*Math.cos(yaw)+v*Math.sin(yaw))*Math.sin(pitch);
    function draw(level,t,without) {
        const fx=sample(tl,t,[-Infinity,level*20]);
        if (without==='all') Object.assign(fx,{sprites:[],beams:[],lights:[]});
        else if (without==='spark') fx.beams=[];
        else fx.sprites=fx.sprites.filter(s=>s.shape!==without);
        gpu.draw({yaw,pitch,zoom,x:-across*zoom,y:up*zoom,level,walls:true,mode:'model',lit:true,profile:'interior',spill:1,fx},0);
        const data=new Uint8Array(canvas.width*canvas.height*4);
        gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
        if (gl.getError()) throw Error('WebGL error on a blast');
        return data;
    }
    const changed=(level,t,without)=>{
        const a=draw(level,t), b=draw(level,t,without);
        let count=0;
        for (let i=0;i<a.length;i+=4) if ([0,1,2].some(k=>Math.abs(a[i+k]-b[i+k])>2)) count++;
        return count;
    };
    return {
        above:[.1,.5,1.5].map(t=>changed(5,t,'all')),
        inside:Object.fromEntries([['glow',.05],['fire',.3],['ring',.2],['spark',.2],['smoke',2]].map(([layer,t])=>[layer,changed(4,t,layer)]))
    };
}

const server=await serve(out);
let page;
try {
    page=await launch({width:480,height:300,ratio:1});
    await page.go(server.url+'/audit/');
    const {above,inside}=await page.run(`(${blast})()`);
    assert.deepEqual(page.errors,[]);
    assert.deepEqual(above,[0,0,0],'a blast must not show through the floor above it');
    for (const [layer,pixels] of Object.entries(inside)) assert(pixels>200,`${layer} does not show: ${pixels} pixels`);
} finally {
    await page?.close();
    server.close();
}
