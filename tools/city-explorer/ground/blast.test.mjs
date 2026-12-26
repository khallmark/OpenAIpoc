// CHROMIUM=/path/to/chrome node ground/blast.test.mjs
// Draws a Heavy Launcher blast and an incendiary fire under a whole floor, and
// the fire behind an outside wall and beside a thin post.
import assert from 'node:assert/strict';
import {launch, out, serve} from '../audit/browser.mjs';

async function blast() {
    const {decode}=await import('/ground/decode.js');
    const {renderer}=await import('/ground/renderer.js');
    const {impactAt,random,sample,spans,world}=await import('/ground/battle.js');
    const {arsenal}=await import('/ground/arsenal.js');
    const load=async set=>decode(await new Response((await fetch(`/scenes/ground-${set}.bin`)).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const pack=await load('02');
    let map=pack.views.find(v=>v.key==='plan0');
    const canvas=document.createElement('canvas');
    canvas.style='width:480px;height:300px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    gpu.setAtlas(pack);
    gpu.setMap(map);
    function timeline(id,from,normal) {
        // No damage, so the floor above stays.
        const tl={units:[],shots:[],blasts:[],debris:[],removals:[],particles:[],lights:[],scorch:[],hits:[],acts:[]}, w=world(map);
        impactAt(tl,w,{...arsenal[id],power:0},id,0,{point:from,normal,part:null},random(7),()=>[.5,.5,.5],spans(w),new Set(),{z:Math.floor(from[2]/20)});
        tl.particles.sort((a,b)=>a.t-b.t);
        return tl;
    }
    function stage(id,at,yaw=Math.PI/4,pitch=.9,zoom=4,from=at,normal=[0,0,1]) {
        const tl=timeline(id,from,normal);
        const [u,v,z]=[at[0]-map.size[0]*12,at[1]-map.size[1]*12,at[2]-map.size[2]*10].map((n,i)=>n*(i===2 ? 2.30940108 : Math.SQRT2));
        const across=u*Math.sin(yaw)-v*Math.cos(yaw), up=z*Math.cos(pitch)-(u*Math.cos(yaw)+v*Math.sin(yaw))*Math.sin(pitch);
        function draw(level,t,without) {
            const fx=sample(tl,t,[-Infinity,level*20]);
            if (without==='all') Object.assign(fx,{sprites:[],beams:[],lights:[]});
            else if (without==='spark') fx.beams=[];
            else if (without==='light') fx.lights=[];
            else if (without==='scorch') fx.scorch=[];
            else if (without==='duplicate') fx.sprites.push(...fx.sprites.filter(s=>s.shape==='flame' || s.shape==='fire'));
            else fx.sprites=fx.sprites.filter(s=>s.shape!==without);
            gpu.draw({yaw,pitch,zoom,x:-across*zoom,y:up*zoom,level,walls:true,mode:'model',lit:true,profile:'interior',spill:1,fx},0);
            const data=new Uint8Array(canvas.width*canvas.height*4);
            gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
            if (gl.getError()) throw Error('WebGL error on a blast');
            return data;
        }
        // How many pixels an effect, or one layer of it, changes in part of the view.
        return (level,t,without='all',part=[0,1,0,1])=>{
            const a=draw(level,t), b=draw(level,t,without), [x0,x1,y0,y1]=part;
            let count=0;
            for (let i=0;i<a.length;i+=4) if (i/4%canvas.width>=x0*canvas.width && i/4%canvas.width<x1*canvas.width && i/4/canvas.width>=y0*canvas.height && i/4/canvas.width<y1*canvas.height && [0,1,2].some(k=>Math.abs(a[i+k]-b[i+k])>2)) count++;
            return count;
        };
    }
    const layers=(changed,list)=>Object.fromEntries(Object.entries(list).map(([layer,t])=>[layer,changed(4,t,layer)]));
    // On the floor of the fourth storey, then against the west wall of the third.
    const at=[276,924,63], big=stage('launcher',at), fire=stage('launcherIN',at), wall=stage('launcherIN',[14,300,44],Math.PI,.25);
    // The wall beside this blast ends 56 further on. Beyond it, the ring shows on the floor.
    const corner=stage('dimension',[292,226,22],Math.PI/4,.9,8,[264.3,159.8,30.4]);
    // This fire burns against a wall. Behind that wall, stairs go down.
    const stairs=stage('launcherIN',[302.4,60,22],Math.PI/4,.75,5,[302.4,48,31.2],[0,-1,0]);
    // Same ignition time and random stream, one tile apart. Seeking back must
    // reproduce each source without locking the two light curves together.
    function burning(point) {
        const tl=timeline('launcherIN',point,[0,0,1]);
        return [3,3.25,3].map(t=>{
            const fx=sample(tl,t,[-Infinity,80]);
            return {height:fx.sprites.find(s=>s.shape==='flame').size, red:fx.lights[0].color[0]};
        });
    }
    const result={
        adjacent:[burning(at),burning([300,924,63])],
        // At full strength an identical second bed must not build up to white.
        overlap:fire(4,3,'duplicate'),
        scorch:{near:stairs(2,.6,'scorch',[0,1,.5,1]),behind:stairs(2,.6,'scorch',[0,1,0,.5]),floor:fire(4,2,'scorch')},
        corner:corner(2,.13,'ring',[.45,.55,.45,.55]),
        hidden:{blast:[.1,.5,1.5].map(t=>big(5,t)), fire:[.1,4,9].map(t=>fire(5,t)), wall:[.1,4,9].map(t=>wall(4,t))},
        blast:layers(big,{glow:.05,fire:.3,ring:.2,spark:.2,smoke:2,light:.1}),
        fire:layers(fire,{flame:4,fire:4,orb:4,smoke:9,spot:10,light:4})
    };
    // In a shop, a thin post stands on the tile edge between this fire and the
    // floor in the middle of the view.
    const shop=await load('12');
    map=shop.views.find(v=>v.key==='13');
    gpu.setAtlas(shop);
    gpu.setMap(map);
    result.scorch.post=stage('launcherIN',[931,660,42],Math.PI/4,.9,8,[948,684,42])(3,.6,'scorch',[.48,.52,.48,.52]);
    return result;
}

const server=await serve(out);
let page;
try {
    page=await launch({width:480,height:300,ratio:1});
    await page.go(server.url+'/audit/');
    const {scorch,corner,hidden,adjacent,overlap,...shown}=await page.run(`(${blast})()`);
    if (process.env.SHOW) console.log(scorch,corner,hidden,shown);
    assert.deepEqual(page.errors,[]);
    assert.equal(overlap,0,'overlapping flame layers must not brighten a fully covered bed');
    for (const [first,,again] of adjacent) assert.deepEqual(first,again);
    for (const key of ['height','red']) {
        const [a,b]=adjacent.map(([first,next])=>next[key]-first[key]);
        assert(a && b && a!==b,`neighbouring fires must vary ${key} independently`);
    }
    assert(scorch.near>200 && scorch.floor>200,`a scorch mark does not show: ${JSON.stringify(scorch)}`);
    assert.equal(scorch.behind,0,'a scorch mark must not show behind the wall that holds the fire');
    assert(scorch.post>200,`a thin post cuts a scorch mark off: ${scorch.post} pixels`);
    assert(corner>200,`the ring is cut off past the end of a wall: ${corner} pixels`);
    for (const [name,pixels] of Object.entries(hidden)) assert.deepEqual(pixels,[0,0,0],`${name}: an effect must not show through a floor or wall`);
    for (const [name,layers] of Object.entries(shown)) for (const [layer,pixels] of Object.entries(layers))
        assert(pixels>200,`${name}: ${layer} does not show: ${pixels} pixels`);
} finally {
    await page?.close();
    server.close();
}
