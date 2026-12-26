import test from 'node:test';
import assert from 'node:assert/strict';
import {serve,launch,out} from '../audit/browser.mjs';

// Runs in Chromium: the real panel on a five-tile map with a wall, before the
// model library arrives.
async function scenarios() {
    const {mountGround}=await import('/playground/ground.js');
    const map={size:[5,1,1],instances:[0,1,2,3,4].flatMap(x=>[x,0,0,0]).concat([2,0,0,1])};
    const canvas=document.querySelector('canvas');
    canvas.style.cssText='width:360px;height:220px';
    function mount() {
        document.querySelector('#weapons')?.remove();
        let units;
        const camera={level:1,yaw:Math.PI/4,pitch:Math.PI/6,zoom:1,x:0,y:0};
        const range=mountGround({canvas,camera,getMap:()=>map,getUnits:()=>units,getVertices:()=>null,draw(){},enter(){}});
        const root=document.querySelector('#weapons').shadowRoot, $=s=>root.querySelector(s);
        const set=(field,value)=>{field.value=value;field.dispatchEvent(new Event('change'))};
        const coordinates=[...root.querySelectorAll('[type=number]')];
        $('#open').click();
        [12,12,2,104,12,11].forEach((n,i)=>set(coordinates[i],n));
        return {$,set,
            load() { units={equip:()=>[9,0,9]}; range.retry(); },
            state:()=>({open:!$('section').hidden,unit:$('#unit').value,gun:$('#gun').value,at:coordinates.map(i=>+i.value),
                fire:!$('#fire').disabled,time:+$('[type=range]').value,alien:camera.fx?.units[0].alien ?? null,
                aiming:$('#Aim').getAttribute('aria-pressed'),text:$('output').textContent})};
    }
    const alien=p=>{p.set(p.$('#unit'),'alien');p.set(p.$('#gun'),'devastator')};
    const result={};

    let p=mount();
    alien(p);
    p.set(p.$('[aria-label="Aim X"]'),100);
    p.$('#Aim').click();
    result.waiting=p.state();
    p.load();
    result.loaded=p.state();

    const clock=p.$('[type=range]');
    clock.value=clock.max;
    clock.dispatchEvent(new Event('input'));
    result.end=p.$('#fire').textContent;
    p.$('#fire').click();
    result.again={text:p.$('#fire').textContent,time:+clock.value};
    p.$('#fire').click();

    p=mount();
    alien(p);
    p.set(p.$('#unit'),'agent');
    result.agentWaiting=p.state();
    p.load();
    p.$('#impact').click();
    result.agent=p.state();
    p.load();
    result.agentAfter=p.state();

    p=mount();
    alien(p);
    p.$('#close').click();
    p.load();
    result.closed=p.state();
    p.$('#open').click();
    result.reopened=p.state();
    return result;
}

test('an alien picked before its model loads becomes ready without disturbing other shots',async()=>{
    const server=await serve(out);
    let page;
    try {
        page=await launch({width:360,height:220,ratio:1});
        await page.go(server.url+'/audit/');
        const r=await page.run(`(${scenarios})()`);
        assert.deepEqual(page.errors,[]);
        assert.equal(r.waiting.fire,false);
        assert.match(r.waiting.text,/not loaded/);

        assert.equal(r.loaded.fire,true);
        assert.equal(r.loaded.alien,true);
        assert.equal(r.loaded.gun,'devastator');
        assert.deepEqual(r.loaded.at,[12,12,2,100,12,11]);
        assert.equal(r.loaded.aiming,'true');

        assert.equal(r.end,'Repeat');
        assert.deepEqual(r.again,{text:'Pause',time:0},'one press replays a shot dragged to its end');

        assert.equal(r.agentWaiting.fire,false,'nobody fires without a model');
        assert.equal(r.agentWaiting.alien,null);
        assert.ok(r.agent.time>0);
        assert.deepEqual(r.agentAfter,r.agent);

        assert.equal(r.closed.open,false);
        assert.equal(r.closed.alien,null);
        assert.equal(r.reopened.fire,true);
    } finally {
        await page?.close();
        server.close();
    }
});

// The bar covered the panel's heading and its close button in short windows.
async function belowBar() {
    const {controls}=await import('/playground/controls.js');
    document.body.insertAdjacentHTML('beforeend','<div id="topbar" style="position:fixed;top:10px;left:0;right:0"></div>');
    const bar=document.querySelector('#topbar'), gaps=[];
    controls({canvas:document.querySelector('canvas'),shooters:{},weapons:()=>[],initial(){throw Error('no map')},enter(){},exit(){}});
    const root=document.querySelector('#weapons').shadowRoot;
    root.querySelector('#open').click();
    for (const height of [40,150]) {
        bar.style.height=`${height}px`;
        await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)));
        const {top,bottom}=root.querySelector('section').getBoundingClientRect();
        gaps.push([top-bar.getBoundingClientRect().bottom,innerHeight-bottom]);
    }
    return gaps;
}

test('the panel stays below the top bar as the bar wraps onto more rows',async()=>{
    const server=await serve(out);
    let page;
    try {
        page=await launch({width:960,height:420,ratio:1});
        await page.go(server.url+'/audit/');
        const gaps=await page.run(`(${belowBar})()`);
        assert.deepEqual(page.errors,[]);
        for (const [above,below] of gaps) assert.ok(above>=8 && below>=8,`gap to the bar ${above}, to the window's edge ${below}`);
    } finally {
        await page?.close();
        server.close();
    }
});

// At 700 x 420 the City's notice of its sources showed from under the open panel.
async function besidePanel() {
    const {controls}=await import('/playground/controls.js');
    document.body.insertAdjacentHTML('beforeend',`<footer style="position:fixed;left:10px;right:10px;bottom:10px;display:flex;gap:8px;align-items:flex-end">
        <aside style="flex:none;width:106px;height:120px"></aside><div style="flex:none;margin-left:auto;width:220px;height:40px"></div></footer>`);
    controls({canvas:document.querySelector('canvas'),shooters:{},weapons:()=>[],initial(){throw Error('no map')},enter(){},exit(){}});
    const root=document.querySelector('#weapons').shadowRoot, settle=()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)));
    root.querySelector('#open').click();
    await settle();
    // As in the City: the notice arrives once the scenery has loaded.
    document.querySelector('footer aside').insertAdjacentHTML('afterend','<small id="credit" style="margin-right:auto;max-width:270px;font-size:10px">Ruins contain information licensed under a licence. Tracks and highway from a map.</small>');
    await settle();
    const notice=document.querySelector('#credit'), edges=()=>{
        const p=root.querySelector('section').getBoundingClientRect(), n=notice.getBoundingClientRect();
        return {panel:p.right,left:n.left,right:n.right,width:innerWidth};
    };
    const open=edges();
    root.querySelector('#close').click();
    await settle();
    return {open,closed:edges()};
}

test('the notice of sources moves out from under the open panel',async()=>{
    const server=await serve(out);
    let page;
    try {
        page=await launch({width:700,height:420,ratio:1});
        await page.go(server.url+'/audit/');
        const {open,closed}=await page.run(`(${besidePanel})()`);
        assert.deepEqual(page.errors,[]);
        assert.ok(open.left>=open.panel,`the notice starts at ${open.left}, the panel ends at ${open.panel}`);
        assert.ok(open.right<=open.width-10-220,'the notice stays clear of the buttons on the right');
        assert.equal(closed.left,10+106+8,'closing the panel puts the notice back');
    } finally {
        await page?.close();
        server.close();
    }
});
