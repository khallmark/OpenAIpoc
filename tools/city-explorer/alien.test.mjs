import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {serve,launch} from './audit/browser.mjs';
import {lavaLamps} from './lava.js';

test('both streams above the twin falls descend continuously to the cliff lip',()=>{
    const read=name=>readFileSync(new URL(name,import.meta.url));
    const decode=Function(read('decode.js')+'\nreturn decodeScene;')();
    const data=gunzipSync(read('scenes/city-alien.bin'));
    const {instances}=decode(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength));
    for (const [x,y,axis,lip] of [[2448,1232,0,80],[2384,1296,1,96]]) {
        const v=instances.find(p=>p.x===x && p.y===y && p.z===0).shape.vertices;
        const heights=new Set();
        for (let i=0;i<v.length;i+=8) {
            if (v[i+7]!==3 || v[i+1-axis]!==0) continue;
            const along=v[i+axis]+16;
            assert.ok(Math.abs(v[i+2]-(lip+16-along/2))<.01,`step at ${x},${y} + ${along}`);
            heights.add(v[i+2]);
        }
        assert.equal(heights.size,7);
    }
});

test('the currents lead from both lips of the twin falls down onto the plain',()=>{
    const read=name=>readFileSync(new URL(name,import.meta.url));
    const data=gunzipSync(read('scenes/city-alien.bin'));
    const {flow}=Function(read('decode.js')+'\nreturn decodeScene;')()(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength));
    const byte=p=>parseInt(flow.slice(p,p+2),16),cells=new Map();
    for (let p=0;p<flow.length;p+=260) for (let i=0;i<64;i++) cells.set(800*(8*byte(p+2)+(i>>3))+8*byte(p)+(i&7),[byte(p+4+4*i),byte(p+6+4*i)]);
    // Blend four cells, as the shader does: a direction and the depth behind the bank.
    const current=(x,y)=>{
        const u=x/4-.5,v=y/4-.5,i=Math.floor(u),j=Math.floor(v),sum=[0,0,0];
        for (const [a,b] of [[0,0],[1,0],[0,1],[1,1]]) {
            const [turn,bank]=cells.get(800*(j+b)+i+a)??[0,0],w=(a?u-i:1-u+i)*(b?v-j:1-v+j),angle=(turn-1)/254*2*Math.PI;
            if (turn) {sum[0]+=w*Math.cos(angle);sum[1]+=w*Math.sin(angle)}
            sum[2]+=w*(bank-128)/8;
        }
        return sum;
    };
    // The plain begins past the foot of the last cliff on either side.
    for (const [start,arrived] of [[[2412,1229],(x,y)=>x>2560],[[2386,1258],(x,y)=>y>1400]]) {
        let [x,y]=start;
        for (let step=0;step<300&&!arrived(x,y);step++) {
            const [dx,dy,depth]=current(x,y);
            assert.ok(depth>-1,`left the channel from ${start} at ${x},${y}`);
            x+=dx;y+=dy;
        }
        assert.ok(arrived(x,y),`stuck at ${x},${y} from ${start}`);
    }
});

test('lava lights the rock around it, down the whole face of a fall and no farther',()=>{
    const lights=new Uint8Array(400*400*8*4),column=(x,y)=>4*((400*(y>>1)+(x>>1))*8+4+(x&1)+2*(y&1));
    // A stream along X in rows 200 and 201 drops from 90 to 10 between columns 299 and 300.
    for (let y=200;y<202;y++) for (let x=280;x<320;x++) lights.set([x<300?90:10,x<300?90:10,1,140],column(x,y));
    lavaLamps(lights);
    // Lamps of the 16-unit cell at a point, as lavaSource() reads them.
    const near=(x,y)=>{
        const i=x>>4,j=y>>4,lamps=[];
        for (let k=0;k<12;k++) {
            const [a,b,z,size]=lights.subarray(4*((400*(2*j+(k>>3))+2*i+(k>>2&1))*8+(k&3)));
            if (!size) break;
            lamps.push([16*i+8+a-128,16*j+8+b-128,z]);
        }
        return lamps;
    };
    const foot=near(1208,824);
    assert.ok(foot.every(([x,y])=>x>=1120&&x<1280&&y>=800&&y<808),JSON.stringify(foot));
    for (const height of [30,50,70]) assert.ok(foot.some(([x,,z])=>Math.abs(x-1200)<12&&Math.abs(z-height)<=10),`no light from the fall at ${height}`);
    assert.deepEqual(near(1208,1000),[]);
});

// Runs in Chromium on the built site. The Alien Dimension shares the city's
// page, so each must find its own map and camera again.
test('the Alien Dimension opens, selects its sites and keeps the city apart',{timeout:600000},async()=>{
    const server=await serve('build/audit'), page=await launch({width:1000,height:600,ratio:1});
    const until=async(ready,what)=>{
        for (let i=0;i<1200;i++) {
            if (await page.run(ready).catch(()=>false)) return;
            await new Promise(done=>setTimeout(done,100));
        }
        throw Error(`Timed out: ${what} at ${await page.run('location.href')}. ${page.errors.join(' | ')}`);
    };
    const map=title=>until(`document.title.startsWith('${title}') && document.querySelector('#loading')?.hidden && !!document.querySelector('#xy').textContent`,title);
    const ground=id=>until(`location.pathname.includes('/ground/') && location.hash.startsWith('#${id}') && document.querySelector('#message').hidden`,`map ${id}`);
    // A press that leaves the page can end the call before it answers.
    const go=place=>page.run(`destinations.${place}.click()`).catch(()=>{});
    const jump=key=>page.run(`{const g=document.querySelector('#go');g.value='${key}';g.onchange({target:g})}`);
    const at=()=>page.run(`new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>done([document.querySelector('#xy').textContent,document.querySelector('#scale').textContent].join(' '))))))`);
    const shown=()=>page.run(`document.querySelector('#site').hidden?null:[document.querySelector('#site strong').textContent,document.querySelector('#site a').getAttribute('href')].join(' ')`);
    try {
        await page.go(`${server.url}/_site/?map=alien`);
        await map('Alien Dimension');
        assert.equal(await page.run(`document.querySelector('[aria-current]').dataset.place`),'alien');
        assert.deepEqual(await page.run(`['district','battle','weather','storm','dusk'].filter(id=>!document.getElementById(id).hidden)`),[],'human controls');

        const names=['Incubator Chamber','Spawning Chamber','Food Chamber','Megapod Chamber','Sleeping Chamber','Organic Factory','Alien Farm','Control Chamber','Maintenance Factory','Dimension Gate Generator'];
        for (const [i,name] of names.entries()) {
            await jump('s'+i);
            assert.equal(await shown(),`${name} ground/#${39+i}`);
            await page.run(`document.querySelector('#site .icon').click()`);
            assert.equal(await shown(),null);
            // Press the ground where the camera looks, as a person would.
            await page.run(`{const c=document.querySelector('#city'),o={bubbles:true,clientX:500,clientY:320,pointerId:1,isPrimary:true,button:0};
                c.setPointerCapture=()=>{};c.dispatchEvent(new PointerEvent('pointerdown',o));c.dispatchEvent(new PointerEvent('lostpointercapture',o));c.dispatchEvent(new MouseEvent('click',o))}`);
            assert.equal(await shown(),`${name} ground/#${39+i}`,'picking');
        }
        await jump('s5');
        const organic=await at();
        await go('battlescape');
        await ground(44);
        await go('alien');
        await map('Alien Dimension');
        assert.equal(await shown(),'Organic Factory ground/#44','back on the site');

        await go('city');
        await map('Mega-Primus · Novice');
        await page.run(`{const d=document.querySelector('#district');d.value='3';d.onchange()}`).catch(()=>{});
        await map('Mega-Primus · Medium');
        await jump('44');
        const port=await at();
        for (let i=0;i<2;i++) {
            await go('alien');
            await map('Alien Dimension');
            assert.equal(await at(),organic,'alien camera');
            await go('city');
            await map('Mega-Primus · Medium');
            assert.equal(await at(),port,'city camera');
        }
        await go('alien');
        await map('Alien Dimension');
        await go('models');
        await until("!!location.pathname.includes('/models/') && !!window.destinations?.city.search",'the models');
        await go('city');
        await map('Mega-Primus · Medium');
        assert.equal(await at(),port,'city camera after Models');
        assert.deepEqual(page.errors,[]);
    } finally {
        await page.close();
        server.close();
    }
});
