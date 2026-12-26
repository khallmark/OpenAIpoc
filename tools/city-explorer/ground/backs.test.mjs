// CHROMIUM=/path/to/chrome node --test ground/backs.test.mjs
// The sides that the original never drew, on a made-up tile: no baked shade, no outline.
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {launch, out, serve} from '../audit/browser.mjs';
import {sides} from '../audit/backs.mjs';
import {BACK, backPicture, backsOf} from './backs.js';
import {prepare} from './model.js';
import {curvedGround, detail, gateVoid} from './scenery.js';

const W=49, N=W*65, CLEAR=0, TOP=1, LIT=2, SHADE=3, BLACK=4;
const palette=[0,0,0, 200,60,60, 120,130,60, 24,26,12, 2,2,2];
while (palette.length<768) palette.push(255);

// A full block as the original painted it: lit from the left, dark on the right, with
// a black outline and a dithered shadow on the ground.
function block() {
    const art=new Uint8Array(N);
    for (let v=0;v<65;v++) for (let u=0;u<W;u++) {
        const x=u-24, low=v<Math.floor(Math.abs(x)/2) || v>=64-Math.abs(x)/2;
        if (low) { if (v>50 && u>30 && (u+v)&1) art[v*W+u]=BLACK; continue; }
        const inTop=v<24-Math.abs(x)/2;
        art[v*W+u]=inTop ? TOP : Math.abs(x)>=23 || Math.abs(x)<1 ? BLACK : x<0 ? LIT : SHADE;
    }
    return art;
}
const encode=data=>Buffer.from(data).toString('base64');
const pack=(tags,arts)=>({set:{id:'39INCUB'}, shapes:[encode(new Uint8Array(24*24*20/8).fill(255))], sectors:{},
    art:encode(Buffer.concat(arts)), parts:Object.fromEntries(tags.map((tag,i)=>[768+i,[i,0,0,tag,0]]))});

test('unseen sides wear the lit material, and seen sides keep the art',()=>{
    const art=block(), made=pack(['39F1'],[art]), done=prepare(made,palette);
    const [[sprite,back]]=backsOf(done.atlas), mesh=made.meshes[made.parts[768][1]];
    assert.equal(sprite,0);
    for (let i=mesh.start*8;i<(mesh.start+mesh.count)*8;i+=8) {
        const [nx,ny,nz,u]=done.vertices.subarray(i+3,i+7);
        assert.equal(u>=BACK,nx+ny+nz<0,'only unseen sides read the back');
    }
    const {seen,unseen}=sides(done,mesh,sprite,back);
    assert(seen.dark>.05,'the art has a dark side');
    assert.equal(unseen.dark,0);
    assert(Math.abs(unseen.light-(.3*120+.59*130+.11*60))<2,`unseen sides at ${unseen.light}`);
    // The art itself stays, for Classic and for the seen sides.
    for (let i=0;i<N;i++) {
        const p=4*((16+Math.floor(i/W))*done.atlas.width+8+i%W);
        assert.equal(done.atlas.pixels[p+3],art[i]===CLEAR ? 0 : 255);
        if (art[i]) assert.deepEqual([...done.atlas.pixels.subarray(p,p+3)],palette.slice(3*art[i],3*art[i]+3));
    }
});

test('a tile without shade needs no back',()=>{
    const art=block().map(c=>c===SHADE || c===BLACK ? LIT : c);
    assert.deepEqual(backsOf(prepare(pack(['39F1'],[art]),palette).atlas),[]);
});

test('a dome that faces away takes the paint of the one that faces the camera',()=>{
    // The art of 39F20 shows only its lining, here black.
    const made=pack(['39F18','39F20'],[block().map(c=>c && LIT),block().map(c=>c && BLACK)]), done=prepare(made,palette);
    const backs=new Map(backsOf(done.atlas)), {seen,unseen}=sides(done,made.meshes[made.parts[769][1]],1,backs.get(1));
    assert.equal(seen.dark,1);
    assert.equal(unseen.dark,0);
    // Its own sides must not read that paint, which shows them at other places.
    const {pixels,width,height}=done.atlas, borrowed=id=>pixels[4*((height-1)*width+id)]>>7;
    assert.equal(borrowed(0),0);
    assert.equal(borrowed(1),1);
});

// Runs of eight numbers that detail() makes for a tile: place, normal, U and V.
function corners(tag) {
    const out=[];
    detail(out,tag);
    return Array.from({length:out.length/8},(_,i)=>out.slice(8*i,8*i+8));
}
const toward=([,,,x,y,z])=>x+y+.8165*z; // The original camera sees a face above zero.

test('every strip of an alien dome wears one paint from foot to crest',()=>{
    for (const dome of [['39F17','39F18','39F19','39F20'],['42F213','42F214','42F215','42F216'],['48F143','48F144','48F145','48F146']]) {
        for (const tag of dome) {
            const strips=new Map();
            for (const v of corners(tag)) if (Math.hypot(v[3],v[4])>.01) {
                const way=Math.round(100*Math.atan2(v[4],v[3]));
                strips.set(way,(strips.get(way) ?? new Set()).add(v[6]>=BACK));
            }
            assert(strips.size>16,tag);
            for (const [way,marks] of strips) assert.equal(marks.size,1,`${tag}: two paints at ${way/100}`);
        }
    }
    // A straight run changes paint along a line, so what the original shows keeps its art.
    for (const tag of ['39F33','39F34','39F35','39F36']) for (const v of corners(tag)) assert.equal(v[6]>=BACK,toward(v)<0,tag);
});

test('the far shells read the art of their twin where the twin shows it',()=>{
    const spots=(tag,far)=>new Set(corners(tag).filter(v=>v[5]>.01 && v[5]<.99 && (v[6]>=BACK)===far).map(v=>`${(v[6]%BACK).toFixed(2)},${v[7].toFixed(2)}`));
    for (const [tag,twin] of [['39F17','39F18'],['39F19','39F18'],['39F20','39F18'],['39F34','39F33'],['39F35','39F36'],['42F216','42F213'],['48F146','48F143']]) {
        const own=spots(tag,true), lit=spots(twin,false);
        assert(own.size>8,tag);
        for (const spot of own) assert(lit.has(spot),`${tag} reads ${spot}, which ${twin} does not show`);
    }
});

test('round parts leave the paint of their rim to the back',()=>{
    // A dustbin, and a pipe along Y with its axis at x=12, z=10.
    for (const [tag,outside] of [['02F86',v=>Math.hypot(v[3],v[4])>.9],['20F80',v=>Math.abs(v[4])<.01 && v[3]*(v[0]-12)+v[5]*(v[2]-10)>0]]) {
        const skin=corners(tag).filter(outside), rim=skin.filter(v=>toward(v)>.01 && toward(v)<.5), front=skin.filter(v=>toward(v)>.6);
        assert(rim.length && front.length,tag);
        assert(rim.every(v=>v[6]>=BACK),`${tag} shows its outline`);
        assert(front.every(v=>v[6]<BACK),`${tag} hides its art`);
    }
});

test('a plain fill is close to the usual paint, not a rare hue of middling light',()=>{
    // Stripes of teal in two tones, and green that lies between them in light. They are too
    // narrow to repeat, and leave most of the side without paint.
    const [dark,pale,green]=[1,2,3], colors=[0,0,0, 30,90,80, 90,190,170, 60,200,30], art=new Uint8Array(N);
    const light=c=>.3*colors[3*c]+.59*colors[3*c+1]+.11*colors[3*c+2];
    assert(light(dark)<light(green) && light(green)<light(pale));
    const side=new Uint8Array(N).fill(2), counts=[0,0,0,0];
    for (let v=8;v<56;v++) for (let u=0;u<16;u++) if (u&4) art[v*W+u]=[dark,dark,green,pale][u&3];
    const back=backPicture(art,side,colors);
    for (const c of back) counts[c]++;
    assert.equal(counts.indexOf(Math.max(...counts)),dark);
    assert(counts[green]<.2*N,`${counts[green]} green texels`);
});

async function draw({vertices,atlas,mesh,yaw,traced}) {
    const {renderer}=await import('/ground/renderer.js');
    const canvas=document.createElement('canvas');
    canvas.style='width:120px;height:120px';
    document.body.append(canvas);
    const gpu=renderer(canvas), gl=canvas.getContext('webgl2');
    gpu.setAtlas({vertices:new Float32Array(vertices),atlas:{...atlas,pixels:Uint8Array.from(atob(atlas.pixels),c=>c.charCodeAt(0))},set:{id:'TEST'}});
    gpu.setMap({size:[1,1,1],instances:new Uint16Array([0,0,0,3]),batches:[{...mesh,offset:0,copies:1,z:0}]});
    let failed;
    if (traced) gpu.setLab((await import('/lab.js')).groundLab({path:true,show:'day',shrink:1,stage:0,fail:why=>{ failed=why; }}));
    for (let i=0;i<(traced ? 24 : 1);i++)
        gpu.draw({yaw,pitch:Math.PI/6,x:0,y:0,zoom:1.2,level:1,walls:true,mode:'model',lit:!!traced,spill:1,glow:1,pass:0,profile:'interior'},null);
    if (failed) throw Error(failed);
    const all=new Uint8Array(canvas.width*canvas.height*4);
    gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,all);
    if (gl.getError()) throw Error('WebGL error');
    let solid=0, dark=0;
    for (let i=0;i<all.length;i+=4) if (all[i+3]>250) { solid++; if (all[i]+all[i+1]+all[i+2]<90) dark++; }
    canvas.remove();
    return {solid,dark:dark/solid};
}

test('the renderer finds the back, and does without in an older atlas',async()=>{
    const made=pack(['39F1'],[block()]), {vertices,atlas}=prepare(made,palette), {start,count}=made.meshes[made.parts[768][1]];
    const old=atlas.pixels.slice(0,-2*4*atlas.width);
    const server=await serve(out), page=await launch({width:200,height:200,ratio:1});
    try {
        await page.go(`${server.url}/audit/`);
        const shot=(yaw,pixels=atlas.pixels,traced=false)=>page.run(`(${draw})(${JSON.stringify({vertices:[...vertices],mesh:{start,count},yaw,traced,
            atlas:{width:atlas.width,height:pixels.length/4/atlas.width,pixels:encode(pixels)}})})`);
        const front=await shot(Math.PI/4), back=await shot(5*Math.PI/4), before=await shot(5*Math.PI/4,old);
        assert(back.solid>2000);
        assert(front.dark>.2,`front ${front.dark}`);
        assert(back.dark<.01,`back ${back.dark}`);
        assert(before.dark>.2,`older atlas ${before.dark}`);
        // The shaded east side turns into a black wall once the camera stands past yaw 0.
        const east=await shot(-Math.PI/4), still=await shot(.1), older=await shot(-Math.PI/4,old);
        assert(older.dark>.2,`east side, older atlas ${older.dark}`);
        assert(still.dark>.2,`east side from yaw 6 ${still.dark}`);
        assert(east.dark<.01,`east side ${east.dark}`);
        // Full ray tracing reads the pictures by itself.
        const traced=await shot(5*Math.PI/4,atlas.pixels,true);
        assert(traced.dark<.1,`traced ${traced.dark}`);
        const eastward=await shot(-Math.PI/4,atlas.pixels,true);
        assert(eastward.dark<.1,`traced east side ${eastward.dark}`);
        assert.deepEqual(page.errors,[]);
    } finally {
        await page.close();
        server.close();
    }
});

test('alien ground follows the round edge of its sprite', () => {
    // A sprite that shows the south-east half of a tile, bent like a bow.
    const image = new Uint8Array(49*65);
    for (let row=37; row<64; row++) for (let col=0; col<49; col++) {
        const across=col+.5-24, down=2*(row+.5-37), x=(down+across)/2, y=(down-across)/2;
        if (Math.hypot(x-24,y-24)<20) image[row*49+col]=1;
    }
    const out=[];
    assert.ok(curvedGround(out,'44G35',image));
    assert.equal(out.length%48,0,'Triangles come in pairs.');
    let area=0;
    for (let i=0; i<out.length; i+=24) {
        const [a,b,c]=[0,8,16].map(n=>out.slice(i+n,i+n+3));
        if (out[i+5]<.9) continue;
        const twice=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
        assert.ok(twice>0,'The top looks up.');
        area+=twice/2;
    }
    // A quarter of a disc.
    assert.ok(Math.abs(area-Math.PI*100)<30,`area ${area}`);
    assert.equal(curvedGround([],'44G1',image),false);
    assert.equal(curvedGround([],'02G35',image),false);
});

test('the black tile is a void only under the beams of the gate', () => {
    const out=[], parts=[[8,0,false,'48G17',false],[9,0,false,'48F178',false]];
    assert.ok(gateVoid(out,'48G17',parts));
    assert.equal(out.length,48);
    assert.equal(gateVoid([],'48F101',parts),false);
    assert.equal(gateVoid([],'48G17',parts.slice(0,1)),false);
});
