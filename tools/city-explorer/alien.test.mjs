import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {serve,launch} from './audit/browser.mjs';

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
