// CHROMIUM=/path/to/chrome node ground/blast.test.mjs
// Draws a Heavy Launcher blast and an incendiary fire under a whole floor, and
// the fire behind an outside wall and beside a thin post. Also draws fire that
// no room holds close behind a wall, from both sides of it. Then draws loose
// effects over plain solids: thin posts, an overhang, a gap, a step.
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
    function stage(id,at,yaw=Math.PI/4,pitch=.9,zoom=4,from=at,normal=[0,0,1],loose) {
        const tl=timeline(id,from,normal);
        const [u,v,z]=[at[0]-map.size[0]*12,at[1]-map.size[1]*12,at[2]-map.size[2]*10].map((n,i)=>n*(i===2 ? 2.30940108 : Math.SQRT2));
        const across=u*Math.sin(yaw)-v*Math.cos(yaw), up=z*Math.cos(pitch)-(u*Math.cos(yaw)+v*Math.sin(yaw))*Math.sin(pitch);
        function draw(level,t,without) {
            const fx=sample(tl,t,[-Infinity,level*20]);
            if (loose) Object.assign(fx,{sprites:loose,beams:[],lights:[]});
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
    // Fire the size of an Auto Cannon burst, 5 behind the outer face of the west
    // wall. No room holds it, as when it spreads past the end of a wall, so
    // only the wall itself keeps it off the near side. From inside, under the
    // cut-off floor, it shows whole.
    const behind=[{at:[5,300,48],size:16,color:[1,.55,.18],alpha:.8,shape:'fire',add:true,seed:3},
        {at:[5,300,42],size:12,color:[1,.55,.18],alpha:.8,shape:'flame',add:true,seed:5}];
    const outside=[[Math.PI,.25],[Math.PI-.6,.25],[Math.PI+.6,.6]].map(([yaw,pitch])=>stage('launcherIN',[5,300,48],yaw,pitch,8,undefined,undefined,behind)(4,0));
    const within=stage('launcherIN',[5,300,48],0,.6,8,undefined,undefined,behind)(3,0);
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
        outside, within,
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

// Draws loose effects over a depth image worked out here from plain solids,
// so each case of clear() has exact geometry and an exact owner for every pixel.
async function surfaces() {
    const {effects}=await import('/ground/effects.js');
    const W=160, H=120, canvas=document.createElement('canvas');
    canvas.width=W;
    canvas.height=H;
    const gl=canvas.getContext('webgl2',{antialias:false,depth:true,alpha:false}), fx=effects(gl);
    const program=gl.createProgram();
    for (const [type,source] of [[gl.VERTEX_SHADER,'#version 300 es\nvoid main(){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0.,1.);}'],
        [gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;uniform highp sampler2D solid;out vec4 result;void main(){gl_FragDepth=texelFetch(solid,ivec2(gl_FragCoord.xy),0).r;result=vec4(0.,0.,0.,1.);}']]) {
        const shader=gl.createShader(type);
        gl.shaderSource(shader,source);
        gl.compileShader(shader);
        gl.attachShader(program,shader);
    }
    gl.linkProgram(program);
    const texture=gl.createTexture();
    gl.activeTexture(gl.TEXTURE4);
    gl.bindTexture(gl.TEXTURE_2D,texture);
    for (const side of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D,side,gl.NEAREST);
    gl.useProgram(program);
    gl.uniform1i(gl.getUniformLocation(program,'solid'),4);
    const box=(x0,y0,z0,x1,y1,z1)=>[[1,0,0,x1],[-1,0,0,-x0],[0,1,0,y1],[0,-1,0,-y0],[0,0,1,z1],[0,0,-1,-z0]];
    // How many pixels of each solid the sprites change, then how many it has. The first pair is empty depth.
    function draw(yaw,pitch,zoom,solids,sprites,center=[0,0,30]) {
        const angle=[Math.cos(yaw),Math.sin(yaw),Math.sin(pitch),Math.cos(pitch)], [cos,sin,tilt,rise]=angle;
        const way=[rise*cos/Math.SQRT2,rise*sin/Math.SQRT2,tilt/2.30940108], depth=new Uint32Array(W*H), owner=new Int8Array(W*H).fill(-1);
        for (let j=0;j<H;j++) for (let i=0;i<W;i++) {
            const x=(i+.5-W/2)/zoom, y=(j+.5-H/2)/zoom;
            const from=[center[0]+(-y*tilt*cos+x*sin)/Math.SQRT2,center[1]+(-y*tilt*sin-x*cos)/Math.SQRT2,center[2]+y*rise/2.30940108];
            let best=-6000;
            solids.forEach((planes,k)=>{
                let low=-Infinity, high=Infinity;
                for (const [a,b,c,limit] of planes) {
                    const along=a*way[0]+b*way[1]+c*way[2], left=limit-(a*from[0]+b*from[1]+c*from[2]);
                    if (along>1e-9) high=Math.min(high,left/along);
                    else if (along<-1e-9) low=Math.max(low,left/along);
                    else if (left<0) high=-Infinity;
                }
                if (low<=high && high>best && high<5000) { best=high; owner[j*W+i]=k; }
            });
            depth[j*W+i]=Math.round((1-best/6000)/2*4294967295);
        }
        gl.activeTexture(gl.TEXTURE4);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,W,H,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,depth);
        gl.activeTexture(gl.TEXTURE0);
        gl.viewport(0,0,W,H);
        gl.enable(gl.DEPTH_TEST);
        gl.depthMask(true);
        gl.depthFunc(gl.ALWAYS);
        gl.useProgram(program);
        gl.drawArrays(gl.TRIANGLES,0,3);
        gl.depthFunc(gl.LESS);
        fx.translucent({sprites,beams:[]},{angle,scale:[2*zoom/W,2*zoom/H],pan:[0,0],center,viewport:[W,H]});
        const data=new Uint8Array(W*H*4), changed=solids.map(()=>0), all=solids.map(()=>0);
        gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,data);
        if (gl.getError()) throw Error('WebGL error on a surface');
        let empty=0, open=0;
        for (let i=0;i<W*H;i++) {
            const lit=data[i*4]>2 || data[i*4+1]>2 || data[i*4+2]>2;
            if (owner[i]<0) { open++; empty+=lit; } else { all[owner[i]]++; changed[owner[i]]+=lit; }
        }
        return [[empty,open],...changed.map((n,k)=>[n,all[k]])];
    }
    const sprite=(at,shape='fire',size=16)=>({at,size,color:[1,.55,.18],alpha:.8,shape,add:true,seed:3});
    const floor=box(-300,-300,10,300,300,20), back=box(-90,-300,20,-80,300,90), result={};
    // A post a pixel or two wide, 6.7 in front of the fire, with the back wall 80 behind it.
    const post=(pixels,zoom,yaw,x=0,y=0)=>{
        const w=pixels/(Math.SQRT2*zoom);
        return draw(yaw,.25,zoom,[floor,back,box(6.7-w,y-w/2,20,6.7,y+w/2,70)],[sprite([x,y,30])],[0,y,30])[3];
    };
    result.post=[[1,1,0],[1,1,.05],[1,1,-.05],[2,1,0],[2,1,.05],[1,.5,0],[1.4,2,.3]].map(([pixels,zoom,yaw])=>post(pixels,zoom,yaw));
    // The same post with the fire on the near side of it.
    result.lit=post(2,1,0,14);
    // The post in the first column of the image, where there is no pixel to its left.
    result.border=draw(0,.25,1,[floor,back,box(6,(W/2-1)/Math.SQRT2,20,6.7,W/Math.SQRT2,70)],[sprite([0,(W/2-6)/Math.SQRT2,30])])[3];
    // The underside of an overhang that leans 5 in 12 toward the camera, with the
    // fire 5 below it. The camera sees that face at a low angle.
    const lean=[[5/13,0,-12/13,0],[-1,0,0,60],[0,1,0,40],[0,-1,0,40],[0,0,1,40]];
    result.lean=draw(0,25*Math.PI/180,3,[lean],[sprite([24+5*5/13,0,10-5*12/13])],[0,0,0])[1];
    // Two blocks a pixel apart with nothing behind the gap, and the fire behind them to one side.
    result.gap=draw(0,.25,1,[box(4,1/Math.SQRT2,-40,6,60,90),box(4,-60,-40,6,0,90)],[sprite([-2,6,30])])[0];
    // A step 4 above the middle of a large blast on the floor, on the far side of it.
    result.step=draw(0,Math.PI/4,2,[floor,box(-40,-40,20,-6.5,40,26)],[sprite([0,0,22],'fire',32)])[2];
    // A glow that the tracer has moved toward the camera, 5 behind a wall and then 5 in front of it.
    const traced=(x,move)=>{
        const at=[x,0,48], [cos,sin,tilt,rise]=[1,0,Math.sin(.25),Math.cos(.25)], eye=[cos*rise,sin*rise,tilt/1.633];
        return draw(0,.25,2,[floor,box(0,-200,20,3,200,90)],[move ? {...sprite(at),from:at,at:at.map((v,i)=>v+eye[i]*16*1.2)} : sprite(at)])[2];
    };
    result.traced={behind:traced(-5,true),front:[traced(8,true),traced(8,false)]};
    // Each shape that is held back, 6 behind a wall and 6 in front of it.
    result.shapes=Object.fromEntries(['glow','fire','smoke','star','orb','halo','flame'].map(shape=>
        [shape,[-6,9].map(x=>draw(.3,.4,2,[floor,box(0,-200,20,3,200,90)],[sprite([x,0,40],shape)])[2][0])]));
    return result;
}

const server=await serve(out);
let page;
try {
    page=await launch({width:480,height:300,ratio:1});
    await page.go(server.url+'/audit/');
    const {scorch,corner,hidden,adjacent,overlap,outside,within,...shown}=await page.run(`(${blast})()`);
    if (process.env.SHOW) console.log(scorch,corner,hidden,shown,{outside,within});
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
    assert.deepEqual(outside,[0,0,0],'fire close behind a wall must not show on its near side');
    assert(within>2000,`fire in front of a wall does not show: ${within} pixels`);
    for (const [name,layers] of Object.entries(shown)) for (const [layer,pixels] of Object.entries(layers))
        assert(pixels>200,`${name}: ${layer} does not show: ${pixels} pixels`);
    const solid=await page.run(`(${surfaces})()`);
    if (process.env.SHOW) console.log(JSON.stringify(solid));
    assert.deepEqual(page.errors,[]);
    for (const [name,[lit,all]] of [...solid.post.map((p,i)=>[`thin post ${i}`,p]),['post at the border',solid.border],['traced glow',solid.traced.behind]]) {
        assert(all>50,`${name}: the solid is out of view`);
        assert.equal(lit,0,`${name}: fire behind it must not show on its near side`);
    }
    assert(solid.lit[0]>50,`fire in front of a thin post does not show on it: ${solid.lit[0]} pixels`);
    assert(solid.lean[0]>4000,`fire below an overhang does not show on it: ${solid.lean[0]} pixels`);
    assert(solid.gap[0]>20,`fire does not show through a gap one pixel wide: ${solid.gap[0]} pixels`);
    assert(solid.step[0]>6000,`a blast does not lie on a step beside it: ${solid.step[0]} pixels`);
    const [[moved],[still]]=solid.traced.front;
    // Drawn nearer, the floor cuts less of it off.
    assert(still>1000 && moved>=still,`a traced glow in front of a wall shows on ${moved} pixels, untraced on ${still}`);
    for (const [shape,[hidden,shown]] of Object.entries(solid.shapes)) {
        assert.equal(hidden,0,`${shape} behind a wall must not show on its near side`);
        assert(shown>1000,`${shape} in front of a wall does not show: ${shown} pixels`);
    }
} finally {
    await page?.close();
    server.close();
}
