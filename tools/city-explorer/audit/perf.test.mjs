// Work the viewer must not do twice, and shortcuts that must not show.
// Counts and pictures, never times: those depend on the machine. Build _site first.
import test from 'node:test';
import assert from 'node:assert/strict';
import {launch} from './browser.mjs';
import {city, probe, serve} from './perf.mjs';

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
    const depthPass = '// A blast cuts holes in walls that this pass knows nothing about.\n  drawRuns(';
    const without = (path, text) => {
        if (path !== '/index.html') return text;
        assert.equal(text.split(depthPass).length, 2, 'The depth pass moved. Update this test.');
        return text.replace(depthPass, () => '0&&drawRuns(');
    };
    for (const edit of [same, without]) await open(edit, async (page, url) => {
        await city(page, url, 1);
        const shots = [];
        // A slow device draws a moving camera smaller, with a simpler shader.
        for (const view of views) for (const frame of ['false', 'true,.75']) shots.push(await page.run(`(perf.pose(${JSON.stringify(view)},12),perf.frame(${frame}),document.getElementById('city').toDataURL())`));
        // A replay with its towers scarred, pierced and falling.
        await page.run('perf.replay(1)');
        for (const t of [6, 12, 17, 24]) shots.push(await page.run(`(perf.replayAt(${t}),perf.frame(false),document.getElementById('city').toDataURL())`));
        pictures.push(shots);
    });
    pictures[0].forEach((picture, i) => assert.ok(picture === pictures[1][i], `picture ${i} differs`));
    assert.equal(new Set(pictures[0]).size, pictures[0].length, 'every view shows something else');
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
