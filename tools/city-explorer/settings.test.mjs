import test from 'node:test';
import assert from 'node:assert/strict';
import {serve,launch} from './audit/browser.mjs';

// Runs in Chromium on the built site: every choice a viewer makes must still
// be there after moving to another map, in either direction.
test('settings survive every kind of map change',{timeout:600000},async()=>{
    const server=await serve('build/audit'), page=await launch({width:1000,height:600,ratio:1});
    const until=async(ready,what)=>{
        for (let i=0;i<1200;i++) {
            if (await page.run(ready).catch(()=>false)) return;
            await new Promise(done=>setTimeout(done,100));
        }
        throw Error(`Timed out: ${what}. ${page.errors.join(' | ')}`);
    };
    const city=n=>until(`document.querySelector('#district')?.value==='${n}' && document.querySelector('#loading').hidden`,`city ${n}`);
    const ground=place=>until(`location.pathname.includes('/ground/') && location.hash.startsWith('#${place}') && !!window.groundFx && document.querySelector('#message').hidden`,`map ${place}`);
    // A press that leaves the page can end the call before it answers.
    const leave=js=>page.run(js).catch(()=>{});
    const press=(...ids)=>page.run(ids.map(id=>`document.querySelector('${id}').click()`).join(';'));
    const read=()=>page.run(`(()=>{
        const on=s=>[...document.querySelectorAll(s)].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.id||b.dataset.mode||b.dataset.look).join();
        return {style:on('#styles button,#modes button'),props:on('#looks button'),panel:on('#fixed,#dynamic,#weather,#storm,#day,#solo,#walls,#lights'),
            amount:document.querySelector('#amount').value,pass:document.querySelector('#passes').selectedIndex,antidither:!!window.lab?.state?.undither};
    })()`);
    try {
        await page.go(`${server.url}/_site/?map=1`);
        await city(1);
        await press('#mesh','#weather','#lights');
        await until('!!window.lab','Lighting panel');
        await page.run(`{const box=document.querySelector('#lab').shadowRoot.querySelector('#undither');box.checked=true;box.onchange();
            const time=document.querySelector('#amount');time.value=9.5;time.oninput()}`);
        await press('#lights');
        const enhanced=()=>until(`document.querySelector('[data-look=enhanced]').getAttribute('aria-pressed')==='true'`,'Enhanced');
        // The second press comes while Enhanced still loads.
        await press('[data-look=enhanced]','[data-look=vanilla]');
        await until("!document.querySelector('#looks button:disabled')",'the surface materials');
        assert.equal((await read()).props,'vanilla','the last look pressed wins');
        await press('[data-look=enhanced]');
        await enhanced();
        const chosen=await read();
        assert.deepEqual(chosen,{style:'mesh',props:'enhanced',panel:'dynamic',amount:'9.5',pass:0,antidither:true});

        await leave("{const d=document.querySelector('#district');d.value='5';d.onchange()}");
        await city(5);
        await until(`window.lab?.state.undither && document.querySelector('#lights').getAttribute('aria-pressed')==='false'`,'Lighting panel');
        await enhanced();
        assert.deepEqual(await read(),chosen,'City to City');

        await leave("destinations.alien.click()");
        await until(`document.title==='Alien Dimension' && document.querySelector('#loading').hidden && window.lab?.state.undither && document.querySelector('#lights').getAttribute('aria-pressed')==='false'`,'the Alien Dimension');
        await enhanced();
        assert.deepEqual(await read(),chosen,'City to Alien Dimension');
        // Noon is the usual hour here but not in the city, so it must travel.
        await page.run(`{const time=document.querySelector('#amount');time.value=12;time.oninput();
            const go=document.querySelector('#go');go.value='s0';go.onchange({target:go})}`);
        await leave("destinations.battlescape.click()");
        await ground(39);
        await until('window.lab?.state.undither','Lighting panel');
        const arrived=await read();
        assert.equal(arrived.style,'mesh','Alien Dimension to Battlescape');
        assert.ok(arrived.antidither);

        await press('[data-look=enhanced]','#storm','#solo','#walls','#fixed');
        await page.run("{const glow=document.querySelector('#amount');glow.value=35;glow.oninput()}");
        await press('#fixed');
        const inside=await read();
        await press('#next');
        await ground(40);
        assert.deepEqual(await read(),inside,'map to map');
        await page.run('window.same=true');
        await page.run("location.hash='#02/13/1'");
        await ground('02');
        assert.deepEqual(await read(),inside,'alien interior to human building');
        assert.ok(await page.run('window.same'),'every ground map shares one page');

        await leave("destinations.city.click()");
        await city(5);
        const back=await read();
        assert.deepEqual([back.style,back.amount,back.panel],['mesh','12','fixed'],'back in the city');

        await leave("destinations.models.click()");
        await until("location.pathname.includes('/models/') && !document.querySelector('#lights').checked && !!document.querySelector('#lab')?.hidden",'the models');
        // Switches changed in Models reach the next page and a reload.
        const flip=on=>page.run(`{const box=document.querySelector('#lab').shadowRoot.querySelector('#undither');box.checked=${on};box.dispatchEvent(new Event('change',{bubbles:true}))}`);
        const kept=()=>page.run("[location.href,destinations.city.href,destinations.battlescape.href].map(link=>new URL(link).searchParams.get('lab')).join()");
        await flip(false);
        assert.equal(await kept(),',,');
        await flip(true);
        assert.equal(await kept(),Array(3).fill('undither,hidden').join());
        await leave("destinations.battlescape.click()");
        await until(`location.pathname.includes('/ground/') && !!window.groundFx && document.querySelector('#message').hidden && !!window.lab`,'the last map');
        assert.deepEqual(await read(),inside,'City to Models to Battlescape');
        assert.deepEqual(page.errors,[]);
    } finally {
        await page.close();
        server.close();
    }
});
