// Work the viewer must not do twice, and shortcuts that must not show.
// Counts and pictures, never times: those depend on the machine. Build _site first.
import test from 'node:test';
import assert from 'node:assert/strict';
import {launch} from './browser.mjs';
import {city, probe, serve, until} from './perf.mjs';

const site = new URL('../_site', import.meta.url).pathname;
async function open(edit, work) {
    const server = await serve(site, edit), page = await launch({width: 480, height: 300, ratio: 1});
    try {
        await page.send('Page.addScriptToEvaluateOnNewDocument', {source: probe});
        await work(page, server.url);
        assert.deepEqual(page.errors, []);
    } finally {
        await page.close();
        server.close();
    }
}
const same = (path, text) => text;

test('the depth pass never changes the picture', async () => {
    const views = [[1600,1600,26,.52,1.05,.33], [2000,1100,54,.58,.54,1.25], [2050,1180,20,.58,.21,7], [2050,1180,20,3.7,.21,7]];
    const pictures = [];
    const depthPass = "use(depthProgram);\n  gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,4);gl.colorMask(false,false,false,false);";
    const without = (path, text) => {
        if (path !== '/index.html') return text;
        assert.equal(text.split(depthPass).length, 2, 'The depth pass moved. Update this test.');
        return text.replace(depthPass, () => depthPass+'gl.depthMask(false);').replace('gl.disable(gl.POLYGON_OFFSET_FILL);gl.colorMask(true,true,true,true);', now => now+'gl.depthMask(true);');
    };
    for (const edit of [same, without]) await open(edit, async (page, url) => {
        await city(page, url, 1);
        const shots = [];
        // A slow device draws a moving camera smaller, with a simpler shader.
        for (const view of views) for (const frame of ['false', 'true,.75']) shots.push(await page.run(`(perf.pose(${JSON.stringify(view)},12),perf.frame(${frame}),document.getElementById('city').toDataURL())`));
        // A replay with its towers scarred, pierced and falling.
        await page.run('perf.replay(1)');
        await until(page, 'perf.flying()', 'Craft');
        for (const t of [6, 12, 17, 24]) shots.push(await page.run(`(perf.replayAt(${t}),perf.frame(false),document.getElementById('city').toDataURL())`));
        pictures.push(shots);
    });
    pictures[0].forEach((picture, i) => assert.ok(picture === pictures[1][i], `picture ${i} differs`));
    assert.equal(new Set(pictures[0]).size, pictures[0].length, 'every view shows something else');
});

test('the stored noise draws the same smoke and fire', async () => {
    const pictures = [];
    const without = (path, text) => {
        if (path !== '/index.html') return text;
        assert.equal(text.split('patches:noisePatches()').length, 2, 'The noise moved. Update this test.');
        return text.replace('patches:noisePatches()', 'patches:null');
    };
    for (const edit of [same, without]) await open(edit, async (page, url) => {
        await city(page, url, 1);
        const shots = [];
        for (const seed of [1, 2]) {
            await page.run(`perf.replay(${seed})`);
            await until(page, 'perf.flying()', 'Craft');
            for (const t of [9, 14.3, 20, 25.5, 31]) shots.push(await page.run(`(perf.replayAt(${t}),perf.frame(false),document.getElementById('city').toDataURL())`));
        }
        pictures.push(shots);
    });
    pictures[0].forEach((picture, i) => assert.ok(picture === pictures[1][i], `picture ${i} differs`));
});

test('panning reuses the sun map', () => open(same, async (page, url) => {
    await city(page, url, 1);
    for (const [from, step, most] of [[[1500,1500,26,.52,1.05,.4], [12,6], 0], [[2000,1100,54,.58,.54,2.5], [5,2.5], 2]]) {
        const passes = await page.run(`(()=>{const v=${JSON.stringify(from)};perf.pose(v,12);perf.frame(true);glProbe.take();
            for(let i=0;i<24;i++){v[0]+=${step[0]};v[1]+=${step[1]};perf.pose(v,12);perf.frame(true)}
            return glProbe.take().shadowPasses??0})()`);
        assert.ok(passes <= most, `${passes} sun maps in 24 steps`);
    }
}));

test('a city behind the Back button frees its graphics memory and keeps its camera', () => open(same, async (page, url) => {
    await city(page, url, 1);
    await page.run(`perf.pose([1234,987,40,.5,.6,3],12);
        addEventListener('pagehide',()=>sessionStorage.lost=document.getElementById('city').getContext('webgl2').isContextLost())`);
    await city(page, url, 2);
    const lost = await page.run('sessionStorage.lost');
    // Without a page kept for Back there is nothing to free.
    if (lost === undefined) return;
    assert.equal(lost, 'true', 'the hidden city let go of its context');
    await page.run('void setTimeout(()=>history.back())');
    for (let i = 0; i < 300; i++) {
        await new Promise(done => setTimeout(done, 100));
        const state = await page.run(`window.battlePose&&window.perf&&!document.getElementById('city').getContext('webgl2').isContextLost()&&new URL(location.href).searchParams.get('map')==='1'?battlePose():null`).catch(() => null);
        if (!state) continue;
        assert.deepEqual(state.slice(0, 2), [1234, 987]);
        assert.equal(state[5], 3);
        return;
    }
    assert.fail('the first city did not come back');
}));

test('a tour behind the Back button goes on, and still knows where it began', () => open(same, async (page, url) => {
    const noCraft = async () => assert.deepEqual(await page.run("performance.getEntriesByType('resource').filter(r=>r.name.includes('/models/glb/')||r.name.endsWith('/models/effects.glb')).map(r=>r.name)"), [], 'a skyline shot does not load craft or their effects');
    await city(page, url, 1);
    await until(page, "!document.getElementById('demo').hidden", 'Demo');
    await page.run("perf.pose([1234,987,40,.5,.6,3],12);document.getElementById('demo').click()");
    await until(page, "document.body.classList.contains('touring')&&window.tour?.player.ready", 'Tour');
    await noCraft();
    await city(page, url, 2);
    await page.run('void setTimeout(()=>history.back())');
    const back = {errors: page.errors, run: test => page.run(test).catch(() => false)};
    const touring = "document.body.classList.contains('touring')&&window.tour?.player.ready&&new URL(location.href).searchParams.get('map')==='1'";
    await until(back, touring, 'Tour after Back');
    // Browsers may drop a hidden page at any time and load it again on Back.
    await page.run('window.old=true;void setTimeout(()=>location.reload())');
    await until(back, `!window.old&&${touring}`, 'Tour after a reload');
    await noCraft();
    // Leaving the tour returns to the camera it started from.
    await page.run("document.getElementById('tourLeave').click()");
    const [x, y, , , , zoom] = await page.run('battlePose()');
    assert.deepEqual([x, y, zoom], [1234, 987, 3]);
}));
