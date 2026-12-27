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
    // Glass stays smooth at one texel per pixel, and the filler in its clear
    // texels must not show. These tiles cover the same pixels. Moving by a
    // pixel swaps which half of the screen each sprite would paint.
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
    // A stray texel must not mark a plain pane. A solid bar makes a frame,
    // which stays opaque, and leaves the pattern on the glass beside it.
    // One tile, seen at the sprite's own angle, fills the middle of the view.
    function pane(paint,zoom) {
        const art=filled.slice();
        for (let y=0;y<height;y++) for (let x=0;x<64;x++) {
            const at=4*(y*width+64+x), rgb=paint(x-8,y-16);
            if (rgb) art.set([...rgb,255],at);
        }
        gpu.setAtlas({vertices,atlas:{width,height,pixels:art},set:{id:'TEST'}});
        gpu.setMap({size:[1,1,1],instances:new Uint16Array([0,0,0,red<<3]),
            batches:[{start:0,count:6,copies:1,offset:0,z:0,glass:true}]});
        gpu.draw({yaw:Math.PI/4,pitch:Math.PI/6,x:0,y:-8*zoom,zoom,level:1,walls:true,mode:'model',lit:false,profile:'interior'},null);
        const all=new Uint8Array(canvas.width*canvas.height*4), seen={};
        gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,all);
        for (let i=0;i<all.length;i+=4) if (all[i+3]) {
            const key=all.slice(i,i+4).join();
            seen[key]=(seen[key]??0)+1;
        }
        return Object.entries(seen).map(([key,n])=>[...key.split(',').map(Number),n]);
    }
    const painted=(x,y)=>(x+y)&1;
    const speck=(x,y)=>x>18 && x<30 && y===52 && painted(x,y) ? [32,224,32] : null;
    const bar=(x,y)=>x>=20 && x<28 ? [224,224,32] : null;
    const pattern=(x,y)=>bar(x,y) ?? (x>=28 && painted(x,y) ? [32,32,224] : null);
    const panes={
        specked:[1/devicePixelRatio,1,4].map(zoom=>pane(speck,zoom)),
        framed:pane(bar,4), patterned:pane(pattern,4)
    };
    const layers={
        sprites, panes,
        green:stack([green,1]), blue:stack([blue,1]), sameHalf:stack([red,0],[green,1]),
        bothHalves:stack([red,0],[blue,1]), swapped:stack([blue,0],[red,1]),
        three:stack([red,0],[green,1],[blue,2]), coplanar:stack([red,1],[blue,1])
    };
    await shell(15,'01',2,174,185,-432,-20);
    await shell(18,'11',4,156,179,0,0);
    return [layers,await frame(36,'12',3,-36,52.8,.3),await frame(37,'16',4,0,31.5,1.05)];
}

// Offices floors and the real grate share a mesh, and can share a batch. Count
// the pixels each covers from straight above.
async function solidFloors() {
    const {decode}=await import('/ground/decode.js');
    const {renderer}=await import('/ground/renderer.js');
    const response=await fetch('/scenes/ground-06.bin');
    const pack=decode(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    pack.atlas.pixels.fill(255);
    const map=pack.views.find(v=>v.key==='01');
    const grate=map.batches.find(b=>map.instances[b.offset/2+3]>>3===15);
    const canvas=document.createElement('canvas');
    canvas.style='width:360px;height:220px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    return [[3],[15],[35],[36],[47],[48],[15,3,3,48],[3,15,48,3],[3,3,3,3],[15,48,15,48]].map(sprites=>{
        const instances=new Uint16Array(sprites.flatMap((sprite,i)=>[map.size[0]/2+2*(i&1),map.size[1]/2+(i&2),0,8*sprite]));
        gpu.setAtlas(pack);
        gpu.setMap({...map,instances,classic:undefined,moving:[],batches:[{...grate,offset:0,copies:sprites.length}]});
        gpu.draw({yaw:0,pitch:Math.PI/2,x:0,y:0,zoom:1,level:1,walls:true,mode:'model',lit:false,profile:'interior'},null);
        const data=new Uint8Array(canvas.width*canvas.height*4);
        gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
        if (gl.getError()) throw Error('WebGL error on Offices floors');
        return data.filter((v,i)=>i%4===3 && v>127).length;
    });
}

// A part without any shape is a card with its sprite, on either side.
async function cards() {
    const {decode}=await import('/ground/decode.js');
    const {renderer}=await import('/ground/renderer.js');
    const canvas=document.createElement('canvas');
    canvas.style='width:360px;height:220px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    const response=await fetch('/scenes/ground-48.bin');
    const pack=decode(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    for (let i=0;i<pack.atlas.pixels.length;i+=4) pack.atlas.pixels.set([200,120,40,255],i);
    gpu.setAtlas(pack);
    const map=pack.views[0], shares=[];
    for (const lit of [false,true]) for (const yaw of [Math.PI/4,5*Math.PI/4]) for (const kind of [0,1,2,3]) {
        const at=[1,1,0,8*40+kind];
        gpu.setMap({...map,size:[3,3,1],instances:new Uint16Array(at),classic:undefined,batches:[{start:0,count:0,offset:0,copies:1,z:0}]});
        gpu.draw({yaw,pitch:Math.PI/6,x:0,y:0,zoom:3,level:1,walls:true,mode:'model',lit,profile:'interior'},null);
        const data=new Uint8Array(canvas.width*canvas.height*4);
        gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
        let drawn=0, painted=0;
        for (let i=0;i<data.length;i+=4) if (data[i+3]>250) {
            drawn++;
            if (data[i]>60 && data[i]>1.3*data[i+1] && data[i+1]>1.3*data[i+2]) painted++;
        }
        shares.push({lit,yaw:Math.round(yaw*180/Math.PI),kind,drawn,painted});
    }
    if (gl.getError()) throw Error('WebGL error on the cards');
    return shares;
}
// A pane in front of a lift's rim must tint it, wherever either is in the list.
async function rimBehindGlass() {
    const {prepare,scene}=await import('/ground/model.js');
    const {renderer}=await import('/ground/renderer.js');
    const canvas=document.createElement('canvas');
    canvas.style='width:360px;height:220px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    const encode=data=>btoa(Array.from(new Uint8Array(data.buffer),n=>String.fromCharCode(n)).join(''));
    // Everything is painted white but the panes, which are a red checkerboard.
    const palette=new Array(768).fill(255);
    palette.splice(3*200,3,200,0,0);
    const names=['01G131','01G130','01G129','01G128','01F127','01F129','01F128','01F126','02L36','02R36','01F130'];
    const number=tag=>'GLRF'.indexOf(tag[2])*256+names.indexOf(tag)+1;
    const art=new Uint8Array(3185*names.length).fill(255);
    names.forEach((tag,i)=>{ if (/^02/.test(tag)) for (let p=0;p<3185;p++) art[i*3185+p]=(p%49+Math.floor(p/49))&1 ? 200 : 0; });
    function view(cells,yaw) {
        const size=[5,5,2], records=Uint32Array.from(cells,([x,y,z,tag])=>((z*5+y)*5+x)*1024+number(tag));
        const pack={set:{id:'TEST'},parts:Object.fromEntries(names.map((tag,i)=>[number(tag),[i,0,false,tag,false]])),
            shapes:[encode(new Uint8Array(1440))],art:encode(art),chunk:size,size:[1,1,1],layouts:[],sectors:{'01':{size,records:encode(records)}}};
        const made=prepare(pack,palette), map=scene(pack,'01');
        gpu.setAtlas({...made,set:pack.set});
        gpu.setMap(map);
        gpu.draw({yaw,pitch:Math.PI/6,x:0,y:0,zoom:1.5,level:2,solo:true,walls:true,mode:'model',lit:false,profile:'interior'},null);
        const data=new Uint8Array(canvas.width*canvas.height*4);
        gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
        if (gl.getError()) throw Error('WebGL error on a rim');
        return data;
    }
    const pads=[[1,1,0,'01G131'],[2,1,0,'01G130'],[1,2,0,'01G129'],[2,2,0,'01G128']];
    const landing=[...pads,...[0,1].flatMap(z=>[[1,1,z,'01F127'],[2,1,z,'01F129'],[1,2,z,'01F128'],[2,2,z,'01F126']])];
    const cases={landing:[landing,3],small:[[[2,2,1,'01F130']],3]}, found={};
    for (const [name,[lift,edge]] of Object.entries(cases)) for (const [yaw,panes] of [
        [Math.PI/4,[1,2].flatMap(i=>[[edge,i,1,'02L36'],[i,edge,1,'02R36']])],
        [5*Math.PI/4,[1,2].flatMap(i=>[[1,i,1,'02L36'],[i,1,1,'02R36']])]]) {
        // `alone` shows what a pane covers, `bare` where the rim is.
        const bare=view(lift,yaw), alone=view(panes,yaw), both=view([...lift,...panes],yaw);
        let rim=0, painted=0;
        for (let i=0;i<bare.length;i+=4) {
            if (!alone[i+3] || bare[i+3]<250 || Math.min(bare[i],bare[i+1],bare[i+2])<150) continue;
            rim++;
            if ([0,1,2].every(k=>Math.abs(both[i+k]-bare[i+k])<8)) painted++;
        }
        found[`${name} ${Math.round(yaw*180/Math.PI)}`]=[rim,painted];
    }
    return found;
}

async function glassFlash() {
    const {decode}=await import('/ground/decode.js');
    const {renderer}=await import('/ground/renderer.js');
    const response=await fetch('/scenes/ground-15.bin');
    const pack=decode(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const map=pack.views.find(v=>v.key==='01');
    const canvas=document.querySelector('canvas');
    canvas.style='width:360px;height:220px';
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    gpu.setAtlas(pack);
    // Look squarely at one apartment window without a lit wall behind it.
    const window=map.batches.filter(b=>b.glass).flatMap(b=>Array.from({length:b.copies},(_,i)=>({...b,offset:b.offset+8*i,copies:1})))
        .find(b=>[10,15,0,106<<3|1].every((v,i)=>map.instances[b.offset/2+i]===v));
    gpu.setMap({...map,batches:[window]});
    function pixel(position) {
        const nearby=position ? [{position,color:[1,0,0],radius:36,intensity:.5}] : [];
        gpu.draw({yaw:0,pitch:0,x:72*Math.SQRT2,y:-30*Math.sqrt(16/3),zoom:1,level:1,
            walls:true,mode:'model',lit:true,profile:'interior',
            fx:{nearby,lights:[],boxes:[],units:[],sprites:[],beams:[]}},null);
        const rgba=new Uint8Array(4);
        gl.readPixels(canvas.width/2,canvas.height/2,1,1,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
        return [...rgba];
    }
    const off=pixel(), flash=pixel([248,372,10]), moved=pixel([240,380,10]);
    if (!(off[3]>120 && off[3]<140 && flash[3]===off[3] && flash[0]>moved[0]+20))
        throw Error(`Expected a directional glint without opacity change: ${off}; ${flash}; ${moved}`);
    if (String(pixel())!==String(off) || gl.getError()) throw Error('Flash survived reset');
}

// Light a five-tile corridor from one side of a wall and read the floor on both.
async function flashWalls() {
    const {renderer}=await import('/ground/renderer.js');
    const canvas=document.createElement('canvas');
    canvas.style='width:360px;height:220px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    const width=2048, height=80, pixels=new Uint8Array(width*height*4).fill(128);
    const face=(corners,n)=>corners.flatMap(p=>[...p,...n,32,40]);
    const floor=face([[0,0,2],[24,0,2],[24,24,2],[0,0,2],[24,24,2],[0,24,2]],[0,0,1]);
    const wall=face([[0,0,2],[0,24,2],[0,24,20],[0,0,2],[0,24,20],[0,0,20]],[1,0,0]);
    const instances=new Uint16Array([0,1,2,3,4].flatMap(x=>[x,0,0,8]).concat([2,0,0,9]));
    gpu.setAtlas({vertices:new Float32Array([...floor,...wall]),atlas:{width,height,pixels},set:{id:'TEST'}});
    gpu.setMap({size:[5,1,1],instances,batches:[{start:0,count:6,copies:5,offset:0,z:0},{start:6,count:6,copies:1,offset:40,z:0}]});
    function light(x,broken) {
        const nearby=x ? [{position:[x,12,10],color:[1,1,1],radius:112,intensity:1}] : [];
        gpu.draw({yaw:Math.PI/2,pitch:Math.PI/2,x:0,y:0,zoom:1.5,level:1,walls:true,mode:'model',lit:true,profile:'interior',
            fx:{nearby,removed:new Set(broken ? [5] : []),lights:[],boxes:[],units:[],sprites:[],beams:[]}},null);
        const row=new Uint8Array(canvas.width*4);
        gl.readPixels(0,canvas.height/2,canvas.width,1,gl.RGBA,gl.UNSIGNED_BYTE,row);
        return [...row].filter((_,i)=>i%4===1);
    }
    const dark=light(), shut=light(36), open=light(36,true), other=light(84);
    if (gl.getError()) throw Error('WebGL error in the corridor');
    return {dark,shut,open,other};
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

// Light reaches a pane from behind, or as a reflection off its face. Walls and
// floors on the way must stop it, there and on solid surfaces, until they break.
async function barriers() {
    const {renderer}=await import('/ground/renderer.js');
    const canvas=document.createElement('canvas');
    canvas.style='width:360px;height:220px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    const width=2048, height=80, pixels=new Uint8Array(width*height*4);
    // Sprite 1 is glass, painted on every other texel. Sprite 2 is solid.
    for (let y=0;y<height;y++) for (let x=0;x<128;x++) if (x>=64 || (x+y)&1) pixels.set([128,128,128,255],4*(y*width+64+x));
    const face=(corners,n)=>corners.flatMap(([a,b,c])=>[a,b,c,...n,24+a-b,60+(a+b)/2-c*2]);
    const acrossX=face([[0,0,2],[0,24,2],[0,24,20],[0,0,2],[0,24,20],[0,0,20]],[1,0,0]);
    const acrossY=face([[0,0,2],[24,0,2],[24,0,20],[0,0,2],[24,0,20],[0,0,20]],[0,-1,0]);
    const floor=face([[0,0,2],[24,0,2],[24,24,2],[0,0,2],[24,24,2],[0,24,2]],[0,0,1]);
    gpu.setAtlas({vertices:new Float32Array([...acrossX,...acrossY,...floor]),atlas:{width,height,pixels},set:{id:'TEST'}});
    // The first cell is the surface to light, the second stands in the way.
    function path(seen,cell,start,yaw,light) {
        const map={size:[5,2,2],instances:new Uint16Array([...seen,...cell]),
            batches:[{start:0,count:6,copies:1,offset:0,z:seen[2],glass:seen[3]===(1<<3|1)},{start,count:6,copies:1,offset:8,z:cell[2]}]};
        function frame(lit,removed) {
            const nearby=lit ? [{position:light,color:[1,0,0],radius:112,intensity:1}] : [];
            gpu.draw({yaw,pitch:.2,x:0,y:0,zoom:2,level:2,walls:true,mode:'model',lit:true,profile:'interior',
                fx:{nearby,removed:new Set(removed),lights:[],boxes:[],units:[],sprites:[],beams:[]}},null);
            const data=new Uint8Array(canvas.width*canvas.height*4);
            gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
            return data;
        }
        const open={...map,instances:map.instances.slice(0,4),batches:map.batches.slice(0,1)};
        gpu.setMap(open);
        const alone=frame(false,[]), surface=[];
        for (let i=0;i<alone.length;i+=4) if (alone[i+3]>100) surface.push(i);
        const gain=removed=>{
            const dark=frame(false,removed), bright=frame(true,removed);
            return surface.reduce((sum,i)=>sum+bright[i]-dark[i],0)/surface.length;
        };
        const clear=gain([]);
        gpu.setMap(map);
        return {size:surface.length,clear,shut:gain([]),broken:gain([1])};
    }
    const pane=[3,0,0,1<<3|1], wall=[3,0,0,2<<3|1], upstairs=[3,0,1,2<<3|1];
    const across=[[3,1,0,2<<3|2],6,-Math.atan2(24,12),[84,36,10]];
    const results={
        'through a pane':path(pane,[2,0,0,2<<3|1],0,0,[36,12,10]),
        'off a pane':path(pane,...across),
        'on a wall':path(wall,...across),
        'on the storey above':path(upstairs,[3,0,1,2<<3],12,0,[84,12,6])
    };
    if (gl.getError()) throw Error('WebGL error behind a barrier');
    return results;
}

// Enhanced: move a light over bare floor and find the brightest pixel. A matte
// floor is brightest under the light. A steel one is brightest where it mirrors
// the light toward the eye, which lies nearer to the viewer.
async function highlights() {
    const {renderer}=await import('/ground/renderer.js');
    const {names}=await import('/materials/index.js');
    const canvas=document.createElement('canvas');
    canvas.style='width:360px;height:220px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    const width=2048, height=80, pixels=new Uint8Array(width*height*4).fill(128);
    for (let i=3;i<pixels.length;i+=4) pixels[i]=255;
    const vertices=new Float32Array([[0,0,2],[24,0,2],[24,24,2],[0,0,2],[24,24,2],[0,24,2]].flatMap(p=>[...p,0,0,1,32,40]));
    const instances=new Uint16Array(Array.from({length:81},(_,i)=>[i%9,Math.floor(i/9),0,8]).flat());
    const zoom=1.5, pitch=.6, found={}, peaks={};
    for (const name of [null,'matte','steel']) {
        const surfaces=name && {numbers:new Uint8Array(width*height).fill(names.indexOf(name)),panes:[]};
        gpu.setAtlas({vertices,atlas:{width,height,pixels},set:{id:'TEST'},surfaces});
        gpu.setMap({size:[9,9,1],instances,batches:[{start:0,count:6,copies:81,offset:0,z:0}]});
        const frame=(nearby,scorch)=>{
            gpu.draw({yaw:0,pitch,x:0,y:0,zoom,level:1,walls:true,mode:'model',lit:true,profile:'interior',
                fx:{nearby,scorch,removed:new Set(),lights:[],boxes:[],units:[],sprites:[],beams:[]}},null);
            const data=new Uint8Array(canvas.width*canvas.height*4);
            gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
            return data;
        };
        // How much the lamp adds at most, on a clean floor and under a cold blast mark.
        peaks[name]=[[],[{at:[108,108,2],radius:200,power:1,heat:0}]].map(scorch=>{
            const off=frame([],scorch), on=frame([{position:[108,96,14],color:[1,1,1],radius:90,intensity:.7}],scorch);
            return on.reduce((top,v,i)=>i%4===1 ? Math.max(top,v-off[i]) : top,0);
        });
        const dark=frame([]);
        found[name]=[[108,96],[108,126],[90,96]].map(([x,y])=>{
            const lit=frame([{position:[x,y,14],color:[1,1,1],radius:90,intensity:.7}]);
            // The center of everything within a tenth of the peak.
            const gain=Array.from({length:dark.length/4},(_,i)=>lit[4*i+1]-dark[4*i+1]), top=gain.reduce((a,b)=>Math.max(a,b),0)*.9;
            let n=0, across=0, up=0;
            gain.forEach((v,i)=>{ if (v>=top) { n++; across+=i%canvas.width; up+=Math.floor(i/canvas.width); } });
            return [across/n,up/n].map(v=>v/devicePixelRatio);
        });
    }
    if (gl.getError()) throw Error('WebGL error on a named floor');
    const turn=()=>Array.from({length:32},(_,i)=>{
        gpu.draw({yaw:i*Math.PI/8,pitch:i<16 ? .3+i%4*.35 : .52,x:0,y:0,zoom,level:1,walls:true,mode:'model',lit:true,profile:'interior'},null);
        const rgba=new Uint8Array(4);
        gl.readPixels(canvas.width/2,canvas.height/2,1,1,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
        return rgba[1];
    });
    // The same level square, as the bare floor and as the top of a steel prop. See enhanced.js for its paint.
    const shades=[turn()], paint=[-(names.indexOf('steel')-1<<8|1),128+(255|255<<9|15<<18)];
    const top=vertices.map((v,i)=>i%8<6 ? v : paint[i%8-6]);
    gpu.setAtlas({vertices:top,atlas:{width,height,pixels},set:{id:'TEST'},surfaces:{numbers:new Uint8Array(width*height),panes:[]}});
    gpu.setMap({size:[9,9,1],instances,batches:[{start:0,count:6,copies:81,offset:0,z:0}]});
    shades.push(turn());
    return {found,peaks,shades,zoom,pitch};
}

// Power Station fan shafts: Vanilla stands still, Enhanced turns the uncut
// blades without seam specks, reduced motion holds them still, and destroying
// the hub tile removes the blades while the remaining shaft tiles stay.
async function powerFans() {
    const {decode}=await import('/ground/decode.js');
    const {renderer}=await import('/ground/renderer.js');
    const {loadModels}=await import('/ground/library.js');
    const {bindings,inks,modelsOf,propModels}=await import('/ground/props.js');
    const {surfaceMap}=await import('/ground/surfaces.js');
    const {vehicleMeshes,vehicleTiles}=await import('/ground/props/enhanced/parked-vehicles.js');
    const response=await fetch('/scenes/ground-32.bin');
    const pack=decode(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const view=pack.views.find(v=>v.key==='07');
    const canvas=document.createElement('canvas');
    canvas.style='width:240px;height:240px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    // Center of Sector 07's 5x5 shaft is tile (11.5, 11.5) in the 24x24 grid: u = v = -.5 * 24 * sqrt(2).
    const cam={yaw:Math.PI/4,pitch:Math.PI/2,x:0,y:24*2.2,zoom:2.2,level:5,solo:true,walls:true,mode:'model',lit:false,profile:'interior'};
    const grab=(time,removed=new Set())=>{
        const animated=Boolean(gpu.draw({...cam,fx:{removed,removals:[],t:0,lights:[],boxes:[],units:[],sprites:[],beams:[]}},time));
        const data=new Uint8Array(canvas.width*canvas.height*4);
        gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,data);
        if (gl.getError()) throw Error('WebGL error on power fan');
        let specks=0;
        const w=canvas.width, h=canvas.height;
        for (let y=3;y<h-3;y++) for (let x=3;x<w-3;x++) {
            const i=4*(y*w+x);
            if (data[i+3]<=200 && data[i-9]>250 && data[i+15]>250 && data[i+3-12*w]>250 && data[i+3+12*w]>250) specks++;
        }
        return {animated,data,specks};
    };
    const diff=(a,b)=>{
        let n=0;
        for (let i=0;i<a.length;i+=4) if (Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>24) n++;
        return n;
    };
    const vanilla=propModels(pack,'vanilla');
    gpu.setAtlas({...pack,vertices:vanilla.vertices});
    gpu.setMap(vanilla.scene(view));
    const v0=grab(0), v1=grab(1250);
    await loadModels(modelsOf('32'),inks);
    const enhanced=propModels(pack,'enhanced');
    gpu.setAtlas({...pack,vertices:enhanced.vertices,surfaces:surfaceMap(pack),coat:enhanced.coat,coats:enhanced.coats});
    const scene=enhanced.scene(view);
    gpu.setMap(scene);
    const tags=new Map(bindings('32','enhanced')), {instances}=vehicleTiles(view,'32',vehicleMeshes('32',pack.views));
    let hubSlot=-1, rimSlot=-1;
    for (let s=0;s<instances.length/4;s++) {
        if (instances[4*s+2]!==4 || (instances[4*s+3]&3)!==3) continue;
        const tag=tags.get(instances[4*s+3]>>3);
        if (tag==='32F125') hubSlot=s;
        if (tag==='32F115') rimSlot=s;
    }
    const rate=scene.moving.find(b=>b.motion.kind==='spin')?.motion.rate ?? 1;
    const eighth=Math.round(125/rate); // 1/8 turn = 45 degrees, putting blades into the gaps
    const still=grab(null), zero=grab(0), turned=grab(eighth), quarter=grab(eighth*2);
    const hubGone0=grab(0,new Set([hubSlot])), hubGoneTurn=grab(eighth,new Set([hubSlot]));
    const rimGone=grab(eighth,new Set([rimSlot]));
    canvas.remove();
    return {
        vanillaDiff:diff(v0.data,v1.data),
        stillAnimated:still.animated, zeroAnimated:zero.animated, turnedAnimated:turned.animated,
        stillZeroDiff:diff(still.data,zero.data),
        turnedDiff:diff(zero.data,turned.data),
        quarterDiff:diff(zero.data,quarter.data),
        specks:Math.max(zero.specks,turned.specks,quarter.specks),
        hubGoneDiff:diff(zero.data,hubGone0.data),
        hubGoneStillSpinDiff:diff(hubGone0.data,hubGoneTurn.data),
        rimGoneDiff:diff(turned.data,rimGone.data),
    };
}

const server=await serve(out);
let page;
try {
    page=await launch({width:360,height:220,ratio:2});
    await page.go(server.url+'/audit/');
    const [layers,church,access]=await page.run(`(${fields})()`);
    const [grate,...floors]=await page.run(`(${solidFloors})()`), mixed=floors.splice(5);
    const flat=await page.run(`(${cards})()`);
    const rims=await page.run(`(${rimBehindGlass})()`);
    await page.run(`(${glassFlash})()`);
    const [floor,filler]=await page.run(`(${floorJoins})()`);
    const corridor=await page.run(`(${flashWalls})()`);
    const behind=await page.run(`(${barriers})()`);
    const {found,peaks,shades,zoom,pitch}=await page.run(`(${highlights})()`);
    const fans=await page.run(`(${powerFans})()`);
    assert.deepEqual(page.errors,[]);
    assert.equal(fans.vanillaDiff,0,`Vanilla fan moved: ${JSON.stringify(fans)}`);
    assert(!fans.stillAnimated && fans.zeroAnimated && fans.turnedAnimated,`unexpected fan animation state: ${JSON.stringify(fans)}`);
    assert.equal(fans.stillZeroDiff,0,`reduced motion lost the still blades: ${JSON.stringify(fans)}`);
    assert(fans.turnedDiff>2000,`Enhanced fan blades did not turn into the 45° gaps: ${JSON.stringify(fans)}`);
    assert.equal(fans.specks,0,`turning fan tore at tile seams: ${JSON.stringify(fans)}`);
    assert(fans.hubGoneDiff>50000 && fans.hubGoneStillSpinDiff===0,`destroying hub tile left spinning blades: ${JSON.stringify(fans)}`);
    assert(fans.rimGoneDiff>200,`outer shaft tile damage did not remove its wall: ${JSON.stringify(fans)}`);
    // A level surface mirrors one spot of the room, at any angle. It must not flash white.
    shades.forEach((seen,i)=>assert(Math.min(...seen)>100 && Math.max(...seen)-Math.min(...seen)<20,`a grey steel ${['floor','table'][i]} turns white from some angles: ${seen}`));
    const [first,aside,behindIt]=found.steel, [under]=found.matte, seen=JSON.stringify(found);
    // Heights count 1.633 times, and the picture is drawn at the square root of 2.
    // The light hangs 12 above the floor, and its mirror image as far below.
    const scale=zoom*Math.SQRT2, nearer=12*1.633*Math.cos(pitch)*scale;
    const off=(a,b)=>Math.abs(a-b);
    assert(off(found.null[0][1],under[1])<4 && off(found.null[0][0],under[0])<4,`a matte floor is brightest where Vanilla is: ${seen}`);
    assert(off(first[0],under[0])<3 && off(under[1]-first[1],nearer)<.35*nearer,`steel must mirror the light toward the eye: ${seen}`);
    assert(off(Math.abs(aside[0]-first[0]),30*scale)<4 && off(aside[1],first[1])<3,`the highlight must follow the light sideways: ${seen}`);
    assert(off(behindIt[1]-first[1],18*Math.sin(pitch)*scale)<6,`the highlight must follow the light away: ${seen}`);
    // Soot is patchy, and covers at least half of the middle of a mark.
    const [clean,burnt]=peaks.steel.map((v,i)=>v-peaks.matte[i]);
    assert(clean>20 && burnt<.6*clean,`a burnt steel floor still shines: ${JSON.stringify(peaks)}`);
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
    // Every pixel mixes both panes alike, with neither dots nor filler. The
    // filler has no green, so it would turn the mix toward magenta.
    for (const block of layers.sprites) {
        const [r,g,b,a]=block[0];
        assert(block.every(pixel=>near(pixel,block[0])) && a===255 && g>50 && Math.min(r,b)>100 && Math.max(r,b)<180,
            `glass is not smooth at 1:1: ${JSON.stringify(layers.sprites)}`);
    }
    for (const card of flat) assert(card.drawn>1000 && card.painted>.95*card.drawn,`a card lost its sprite: ${JSON.stringify(card)}`);
    assert(grate>500 && grate<.8*floors[0],`the Offices grate lost its holes: ${grate} of ${floors[0]}`);
    assert(floors.every(n=>n===floors[0]),`an Offices floor has holes: ${floors}`);
    // Opposite mixes cover the same as a batch of each.
    assert.equal(mixed[0]+mixed[1],mixed[2]+mixed[3],`a shared batch mixes up floors and grates: ${mixed}`);
    for (const [name,[rim,painted]] of Object.entries(rims))
        assert(rim>100 && painted<.02*rim,`the rim of a lift covers the glass in front of it: ${name}, ${painted} of ${rim} pixels`);
    const {specked,framed,patterned}=layers.panes;
    const clear=([,,,a])=>Math.abs(a-132)<8;
    for (const colors of specked) {
        // Fainter pixels are the antialiased outline.
        const inside=colors.filter(c=>c[3]>125), main=inside.reduce((a,b)=>a[4]>b[4] ? a : b);
        assert(main[4]>200 && clear(main) && inside.every(c=>near(c.slice(0,4),main)),`a stray texel marks smooth glass: ${JSON.stringify(colors)}`);
    }
    const count=(colors,test)=>colors.filter(test).reduce((n,c)=>n+c[4],0);
    const solid=([r,g,b,a])=>a>250 && r>150 && g>150 && b<90;
    assert(count(framed,solid)>1000,`the frame is gone: ${JSON.stringify(framed)}`);
    assert(count(framed,clear)>1000,`framed glass is not clear: ${JSON.stringify(framed)}`);
    assert(count(patterned,solid)>1000,'the frame of a patterned pane is gone');
    assert(count(patterned,c=>clear(c) && c[2]>2*c[0])>500 && count(patterned,c=>clear(c) && c[0]>2*c[2])>500,
        `the pattern beside a frame is gone: ${JSON.stringify(patterned)}`);
    // The rows cross the wall, so each side of it has pixels the flash reaches.
    const {dark,shut,open,other}=corridor, gain=row=>row.map((v,i)=>v-dark[i]);
    const crossed=gain(open).map((v,i)=>v>20 && gain(shut)[i]<3).filter(Boolean).length, reached=gain(shut).filter(v=>v>20).length;
    assert(crossed>40 && reached>40,`a flash must stop at a wall and pass once it breaks: ${crossed} blocked, ${reached} lit`);
    assert(!gain(shut).some((v,i)=>v>8 && gain(other)[i]>8),'light from both sides of a wall reaches the same floor');
    for (const [name,{size,clear,shut,broken}] of Object.entries(behind))
        assert(size>1000 && clear>8 && Math.abs(shut)<1 && Math.abs(broken-clear)<1,`light must stop until the way is open, ${name}: ${JSON.stringify({size,clear,shut,broken})}`);
    // Each tile's top corner is one point between the carpet and the filler.
    assert(floor>10000 && filler<floor/1000,`${filler} of ${floor} floor pixels show the trim or filler around the carpet`);
    assert(church>.001,`distant church beams disappeared: ${church}`);
    // About .06 of the view is this cyan without the wave along the sides.
    assert(access>.07,`square access field disappeared: ${access}`);
} finally {
    await page?.close();
    server.close();
}
