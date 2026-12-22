// Draws the original sprites and the current 3D view from one camera. Both
// come from the published ground packs, so this page carries no art itself.
import {decode} from '../ground/decode.js';
import {renderer} from '../ground/renderer.js';

const $=q=>document.querySelector(q);
const make=(tag,props={},...kids)=>{const e=Object.assign(document.createElement(tag),props);e.append(...kids);return e};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const PITCH=Math.PI/6, HOME=45;

// Set, map, floor, then the point to look at in tile texels, and the zoom.
// Daylight haze would hide the UFO art, so those open in flat light.
const presets={
    'Greenhouse':['18','11',4,204,204,45,1.1],
    'Greenhouse, close':['18','11',4,120,300,30,2.4],
    'Domes':['15','01',2,120,528,30,2],
    'Flared necks':['15','02',2,492,240,20,2.4],
    'Senate':['01','01',2,240,240,30,1],
    'People tubes':['35','00',8,300,300,60,.8],
    'UFO membrane':['53','plan0',5,396,792,90,1.8,'flat'],
    'UFO lift':['58','plan0',3,1008,1008,48,1.8,'flat'],
    'Church lift':['36','12',3,192,72,44,1.65],
    'Base lift':['37','16',4,192,192,65,1.05]
};

const gl=$('#gl'), gpu=renderer(gl), partGl=$('#gl2'), partGpu=renderer(partGl);
const {sets}=await (await fetch('../ground/catalog.json')).json();
const fileOf=Object.fromEntries(sets.map(s=>[s.id.slice(0,2),s]));
const state={set:null,map:null,floor:1,x:0,y:0,z:0,zoom:1,turn:0,mode:'two',split:.5,flip:false,light:'lit'};
let pack, view, frame, job=0, partSet;

// Same light for each setting as the ground viewer.
function climate(id) {
    const n=Number(id);
    return n===37 ? 'base' : n>=39 && n<=48 ? 'alien' : n>=51 ? 'ufo' : n===11 || n===28 ? 'city' : 'interior';
}
async function fetchPack(id) {
    const response=await fetch('../ground/'+fileOf[id].file);
    if (!response.ok) throw Error(`${fileOf[id].title}: HTTP ${response.status}`);
    return decode(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}
function say(text) { $('#status').textContent=text; }

function camera(yaw,mode) {
    const {zoom}=state, [w,h,d]=view.size, cos=Math.cos(yaw), sin=Math.sin(yaw);
    const u=(state.x-w*12)*Math.SQRT2, v=(state.y-h*12)*Math.SQRT2;
    return {yaw,pitch:PITCH,zoom,x:-zoom*(u*sin-v*cos),y:zoom*((state.z-d*10)*2-(u*cos+v*sin)*.5),
        level:state.floor,solo:false,walls:true,mode,lit:state.light==='lit',profile:climate(state.set),
        spill:1,glow:1,pass:0,rain:false,storm:false,day:true};
}
function paint() {
    frame=null;
    if (!view) return;
    const pane=$('#left').getBoundingClientRect(), one=state.mode!=='two';
    gl.style.width=pane.width+'px';
    gl.style.height=pane.height+'px';
    const [left,right]=['#left canvas','#right canvas'].map(q=>$(q));
    const sprite=HOME*Math.PI/180, current=(HOME+state.turn)*Math.PI/180;
    function put(target,yaw,mode,from=0) {
        gpu.draw(camera(yaw,mode),null);
        if (!from && (target.width!==gl.width || target.height!==gl.height)) {
            target.width=gl.width;
            target.height=gl.height;
        }
        const ctx=target.getContext('2d'), x=Math.round(gl.width*from);
        ctx.clearRect(x,0,gl.width-x,gl.height);
        if (x<gl.width) ctx.drawImage(gl,x,0,gl.width-x,gl.height,x,0,gl.width-x,gl.height);
    }
    if (state.mode==='flip') put(left,...(state.flip ? [current,'model'] : [sprite,'classic']));
    else {
        put(left,sprite,'classic');
        put(one ? left : right,current,'model',one ? state.split : 0);
    }
    $('#left span').textContent=state.mode==='flip' && state.flip ? 'Current' : 'Sprite';
}
function draw() {
    frame??=requestAnimationFrame(paint);
}
function save() {
    const n=v=>+v.toFixed(2);
    history.replaceState(null,'','#'+[state.set,state.map,state.floor,n(state.x),n(state.y),n(state.z),n(state.zoom),state.turn,state.mode,state.light].join('/'));
}

function fill(select,items) {
    select.replaceChildren(...items.map(([value,text])=>new Option(text,value)));
}
function fit() {
    const [w,h,d]=view.size, pane=$('#left').getBoundingClientRect();
    Object.assign(state,{x:w*12,y:h*12,z:d*10,zoom:Math.min(pane.width/((w+h)*24+40),pane.height/((w+h)*12+d*40+40))});
}
async function show(set,map,floor,x,y,z,zoom) {
    const mine=++job, changed=set!==state.set;
    if (changed) {
        say(`Loading ${fileOf[set].title}`);
        const next=await fetchPack(set);
        if (mine!==job) return;
        pack=next;
        gpu.setAtlas(pack);
        state.set=set;
        fill($('#map'),pack.views.map(v=>[v.key,v.title ?? v.label ?? v.key]));
    }
    view=pack.views.find(v=>v.key===map) ?? pack.views[0];
    gpu.setMap(view);
    state.map=view.key;
    const floors=[...new Set(view.batches.map(b=>b.z+1))].sort((a,b)=>a-b);
    fill($('#floor'),floors.map(f=>[f,f]));
    state.floor=floors.includes(floor) ? floor : view.floor ?? floors.at(-1);
    if (zoom>0) Object.assign(state,{x,y,z,zoom});
    else fit();
    $('#set').value=set;
    $('#map').value=state.map;
    $('#floor').value=state.floor;
    say('Drag to move and scroll to zoom. Both sides follow. The sprites exist from one angle only, so turning moves Current alone.');
    draw();
    save();
    if (changed && $('#scope').value==='one') gallery().catch(fail);
}
const fail=error=>say(`This view could not be loaded. ${error.message}`);
const go=(...args)=>show(...args).catch(fail);

// Panning keeps the point under the pointer, on whichever side it moves.
function pan(dx,dy,yaw) {
    const cos=Math.cos(yaw), sin=Math.sin(yaw), a=-dx/state.zoom, b=-dy/state.zoom*2;
    state.x+=(a*sin+b*cos)/Math.SQRT2;
    state.y+=(b*sin-a*cos)/Math.SQRT2;
    draw();
    save();
}
function zoomBy(factor,dx=0,dy=0,yaw=HOME*Math.PI/180) {
    const next=clamp(state.zoom*factor,.05,12), k=state.zoom/next;
    pan(dx*(k-1),dy*(k-1),yaw);
    // Pan ran at the old zoom, so scale its step to the new one.
    state.zoom=next;
    draw();
    save();
}
for (const canvas of document.querySelectorAll('.pane canvas')) {
    const yaw=()=>(canvas.parentElement.id==='right' ? HOME+state.turn : HOME)*Math.PI/180;
    const touches=new Map();
    const middle=()=>{
        const [a,b]=[...touches.values()], box=canvas.getBoundingClientRect();
        return b && {x:(a.x+b.x)/2-box.left-box.width/2,y:(a.y+b.y)/2-box.top-box.height/2,size:Math.hypot(a.x-b.x,a.y-b.y)};
    };
    canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);touches.set(e.pointerId,{x:e.clientX,y:e.clientY})};
    canvas.onpointermove=e=>{
        const old=touches.get(e.pointerId);
        if (!old || !view) return;
        const before=middle();
        touches.set(e.pointerId,{x:e.clientX,y:e.clientY});
        const after=middle();
        if (after) {
            pan(after.x-before.x,after.y-before.y,yaw());
            if (before.size) zoomBy(after.size/before.size,after.x,after.y,yaw());
        } else pan(e.clientX-old.x,e.clientY-old.y,yaw());
    };
    canvas.onpointerup=canvas.onpointercancel=e=>touches.delete(e.pointerId);
    canvas.addEventListener('wheel',e=>{
        e.preventDefault();
        if (!view) return;
        const box=canvas.getBoundingClientRect();
        zoomBy(Math.exp(-clamp(e.deltaY,-120,120)*.002),e.clientX-box.left-box.width/2,e.clientY-box.top-box.height/2,yaw());
    },{passive:false});
    canvas.onkeydown=e=>{
        if (!view) return;
        const step={ArrowLeft:[60,0],ArrowRight:[-60,0],ArrowUp:[0,60],ArrowDown:[0,-60]}[e.key];
        if (step) pan(...step,yaw());
        else if (e.key==='+' || e.key==='=') zoomBy(1.25);
        else if (e.key==='-') zoomBy(.8);
        else if (e.key===' ' && state.mode==='flip') { state.flip=!state.flip; draw(); }
        else return;
        e.preventDefault();
    };
}

function setMode(mode) {
    state.flip=mode==='flip' && state.mode==='flip' && !state.flip;
    state.mode=mode;
    $('#stage').className=mode==='two' ? 'two' : 'one';
    $('#split').hidden=mode!=='wipe';
    $('#left .other').hidden=mode!=='wipe';
    for (const b of $('#modes').children) b.setAttribute('aria-pressed',b.value===mode);
    draw();
    if (view) save();
}
for (const b of $('#modes').children) b.onclick=()=>setMode(b.value);
function setSplit(value) {
    state.split=clamp(value,0,1);
    $('#split').style.left=state.split*100+'%';
    $('#split').setAttribute('aria-valuenow',Math.round(state.split*100));
    draw();
}
$('#split').onpointerdown=e=>e.target.setPointerCapture(e.pointerId);
$('#split').onpointermove=e=>{
    if (!e.target.hasPointerCapture(e.pointerId)) return;
    const box=$('#left').getBoundingClientRect();
    setSplit((e.clientX-box.left)/box.width);
};
$('#split').onkeydown=e=>{
    const step={ArrowLeft:-.02,ArrowRight:.02}[e.key];
    if (step) { setSplit(state.split+step); e.preventDefault(); }
};
function setTurn(value) {
    state.turn=value;
    $('#turn').value=value;
    draw();
    if (view) save();
}
$('#turn').oninput=e=>setTurn(+e.target.value);
$('#straight').onclick=()=>setTurn(0);
$('#light').onchange=e=>{state.light=e.target.value;draw();save();gallery().catch(fail)};
$('#fit').onclick=()=>{if(view){fit();draw();save()}};
$('#set').onchange=e=>go(e.target.value,'plan0');
$('#map').onchange=e=>go(state.set,e.target.value);
$('#floor').onchange=e=>{state.floor=+e.target.value;draw();save()};
$('#copy').onclick=async e=>{
    const button=e.currentTarget;
    await navigator.clipboard.writeText(location.href);
    button.textContent='Link copied';
    setTimeout(()=>button.textContent='Copy link to this view',1500);
};
new ResizeObserver(draw).observe($('#stage'));
fill($('#set'),sets.map(s=>[s.id.slice(0,2),`${s.id.slice(0,2)} ${s.title}`]));
for (const [name,place] of Object.entries(presets)) {
    $('#presets').append(make('button',{textContent:name,onclick:()=>{
        setTurn(0);
        state.light=$('#light').value=place[7] ?? 'lit';
        go(...place);
    }}));
}

// Every sprite alone on one tile, next to the model that replaces it.
function artOf(pack) {
    const art=new Map();
    for (const view of pack.views) for (const b of view.batches) {
        const cell=view.instances[b.offset/2+3], id=cell>>3;
        if (!art.has(id)) art.set(id,{id,cell,batch:b,view});
        if (b.glass) art.get(id).glass=true;
    }
    return [...art.values()].sort((a,b)=>a.id-b.id);
}
function drawPart(item,pack,set,canvases) {
    if (partSet!==pack) {
        partGpu.setAtlas(pack);
        partSet=pack;
    }
    const placed=Uint16Array.of(0,0,0,item.cell);
    partGpu.setMap({size:[1,1,1],instances:placed,classic:placed,batches:[{...item.batch,z:0,offset:0,copies:1}]});
    for (const [canvas,mode] of [[canvases[0],'classic'],[canvases[1],'model']]) {
        partGpu.draw({yaw:Math.PI/4,pitch:PITCH,zoom:2,x:0,y:0,level:1,solo:false,walls:true,mode,lit:state.light==='lit',
            profile:climate(set),spill:0,glow:1,pass:0,rain:false,storm:false,day:true},null);
        canvas.width=partGl.width;
        canvas.height=partGl.height;
        canvas.getContext('2d').drawImage(partGl,0,0);
    }
}
function find(item,set) {
    const i=item.batch.offset/2, [x,y,z]=item.view.instances.subarray(i,i+3);
    setTurn(0);
    scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
    go(set,item.view.key,z+1,x*24+12,y*24+12,z*20+10,3);
}
let galleryJob=0, watcher;
async function gallery() {
    const mine=++galleryJob, every=$('#scope').value==='every', all=$('#kind').value==='all';
    watcher?.disconnect();
    const queue=new Map(), root=$('#sets');
    let working=false;
    root.replaceChildren();
    function work() {
        const until=performance.now()+12;
        while (queue.size && performance.now()<until) {
            const [button,task]=queue.entries().next().value;
            queue.delete(button);
            task();
        }
        if (mine===galleryJob && queue.size) requestAnimationFrame(work);
        else working=false;
    }
    const tasks=new Map();
    watcher=new IntersectionObserver(entries=>{
        for (const {target,isIntersecting} of entries) if (isIntersecting && tasks.has(target)) {
            queue.set(target,tasks.get(target));
            tasks.delete(target);
            watcher.unobserve(target);
        }
        if (queue.size && !working) { working=true; requestAnimationFrame(work); }
    },{rootMargin:'300px'});
    // Load further tilesets only as the reader reaches the end of the list.
    async function nearEnd() {
        while (mine===galleryJob && (document.hidden || $('#tail').getBoundingClientRect().top>innerHeight+600)) {
            await new Promise(done=>setTimeout(done,150));
        }
    }
    for (const id of every ? Object.keys(fileOf).sort() : [state.set]) {
        if (every) await nearEnd();
        if (mine!==galleryJob) return;
        const source=id===state.set ? pack : await fetchPack(id);
        if (mine!==galleryJob) return;
        const items=artOf(source).filter(i=>all || i.glass);
        if (!items.length && every) continue;
        const art=make('div',{className:'art'});
        for (const item of items) {
            const canvases=[make('canvas'),make('canvas')];
            const button=make('button',{title:'Show it on a map',onclick:()=>find(item,id)},...canvases,make('small',{textContent:item.batch.effect==='joined' ? `Sprite ${item.id} · Joined into one beam on maps` : `Sprite ${item.id} · Current`}));
            tasks.set(button,()=>drawPart(item,source,id,canvases));
            watcher.observe(button);
            art.append(button);
        }
        root.append(make('section',{},make('h3',{},`${id} ${fileOf[id].title} `,make('small',{textContent:items.length ? `${items.length} sprites` : 'has no glass or lifts'})),art));
    }
}
$('#kind').onchange=$('#scope').onchange=()=>gallery().catch(fail);

// A link holds the whole view: set, map, floor, point, zoom, turn and mode.
function open() {
    const [set,map,floor,x,y,z,zoom,turn,mode,light]=location.hash.slice(1).split('/');
    if (!fileOf[set]) return go(...presets.Greenhouse);
    state.light=light==='flat' ? 'flat' : 'lit';
    $('#light').value=state.light;
    if (['two','wipe','flip'].includes(mode)) setMode(mode);
    setTurnQuietly(clamp(+turn || 0,-180,180));
    return go(set,map,+floor,+x,+y,+z,+zoom);
}
function setTurnQuietly(value) {
    state.turn=value;
    $('#turn').value=value;
}
onhashchange=open;
await open();
