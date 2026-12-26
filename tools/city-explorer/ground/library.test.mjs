// CHROMIUM=/path/to/chrome node ground/library.test.mjs
// A fight that starts before the model library has loaded, and one whose
// library cannot be had at first. Build _site first.
import assert from 'node:assert/strict';
import {launch, out, serve} from '../audit/browser.mjs';

// Holds the library's checklist back until the test answers for it.
const gate = `{
    const real=window.fetch, held=[];
    window.fetch=(...a)=>window.broken && String(a[0]).endsWith(window.broken) ? Promise.resolve(new Response(null,{status:503})) : String(a[0]).endsWith('checklist.json') ? new Promise((done,fail)=>held.push({done:()=>done(real(...a).then(async r=>window.unlisted ? new Response(JSON.stringify((await r.json()).filter(m=>m.art!==window.unlisted))) : r)),fail:()=>fail(Error('offline'))})) : real(...a);
    window.answer=how=>held.shift()[how]();
    window.asked=()=>held.length;
}`;
const until = async (page, what, seconds = 60) => {
    for (let i = 0; i < seconds*10; i++) {
        if (await page.run(what)) return;
        await new Promise(done => setTimeout(done, 100));
    }
    throw Error(`Timed out on: ${what}`);
};
const state = `({time:groundFx.timeline ? +document.getElementById('clock').value : null, note:document.getElementById('battleNote').textContent,
    fx:Boolean(groundFx.camera.fx), lineup:!document.getElementById('lineup').hidden})`;
const pause = page => page.run('new Promise(done=>setTimeout(done,1000))');

const server = await serve(out);
async function open(work) {
    const page = await launch({width: 480, height: 300, ratio: 1});
    try {
        await page.send('Page.addScriptToEvaluateOnNewDocument', {source: gate});
        await page.go(server.url+'/_site/ground/#02/plan0/2');
        await until(page, 'window.asked() && document.getElementById("message").hidden');
        await work(page);
        assert.deepEqual(page.errors, []);
    } finally { await page.close(); }
}
try {
    await open(async page => {
        // Rounds in flight before their models exist.
        await page.run(`(async()=>{
            const {sample}=await import('./battle.js'), battle=groundFx.load(7,2);
            let t=0;
            while (!sample(battle,t).items.length) t+=.02;
            groundFx.seek(t);
        })()`);
        await pause(page);
        assert.deepEqual(page.errors, [], 'a round without its model must not stop the fight');
        await page.run(`document.getElementById('replay').click()`);
        // The slider moves with the next frame, which may take a while.
        await until(page, `(${state}).time===0`);
        await pause(page);
        const early = await page.run(state);
        assert.equal(early.time, 0, 'the fight waits for its soldiers');
        assert.equal(early.fx, false, 'nothing of the fight shows without them');
        assert.match(early.note, /Loading/);
        await page.run(`answer('done')`);
        await until(page, `(${state}).time>0`);
        assert.equal((await page.run(state)).note, '');
    });
    await open(async page => {
        const views = await page.run(`(() => {
            groundFx.load(7,2);
            const clock=document.getElementById('clock'), camera=groundFx.camera;
            clock.focus();
            clock.value=1;
            clock.dispatchEvent(new Event('input',{bubbles:true}));
            const view=()=>({
                look:document.querySelector('#looks [aria-pressed="true"]').dataset.look,
                time:Number(clock.value), camera:[camera.x,camera.y,camera.zoom,camera.level,camera.yaw,camera.pitch]
            });
            const toggle=()=>{
                document.activeElement.dispatchEvent(new KeyboardEvent('keydown',{key:'v',bubbles:true}));
                return view();
            };
            return [view(),toggle(),toggle()];
        })()`);
        assert.equal(views[0].time, 1);
        assert.equal(views[0].look, 'vanilla');
        assert.deepEqual(views[1], {...views[0], look:'enhanced'});
        assert.deepEqual(views[2], views[0]);
    });
    await open(async page => {
        await page.run(`answer('fail')`);
        await until(page, `document.querySelector('#battleNote button')`);
        await page.run(`document.getElementById('fire').click()`);
        await pause(page);
        const failed = await page.run(state);
        assert.match(failed.note, /could not be loaded/);
        assert.equal(failed.time, 0, 'no fight without its soldiers');
        assert.equal(failed.fx, false, 'no stand-ins after a failed load');
        assert.equal(failed.lineup, false);
        await page.run(`document.querySelector('#battleNote button').click()`);
        await until(page, 'window.asked()');
        await page.run(`answer('done')`);
        await until(page, `(${state}).time>0`);
        assert.equal((await page.run(state)).fx, true, 'the waiting fight starts by itself');
        assert.equal((await page.run(state)).note, '');
    });
    // The M4000's file fails, or the list does not name its model.
    for (const [fault, mended] of [[`broken='/m4000.glb'`, `broken=''`], [`unlisted='item7'`, `unlisted=''`]]) await open(async page => {
        await page.run(`window.${fault}; document.getElementById('fire').click(); answer('done')`);
        await until(page, `document.querySelector('#battleNote button')`);
        const failed = await page.run(state);
        assert.equal(failed.time, 0, 'no fight without one of its weapons');
        assert.equal(failed.fx, false);
        await page.run(`window.${mended}; document.querySelector('#battleNote button').click()`);
        await until(page, 'window.asked()');
        await page.run(`answer('done')`);
        await until(page, `(${state}).time>0`);
    });
} finally { server.close(); }
