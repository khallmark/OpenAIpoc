// How long a reload waits, by how long the tour played first, playing or paused.
// CHROMIUM=... node tourdrain.mjs CHECKOUT/tools/city-explorer play:2 play:20 pause:20 ...
import {pathToFileURL} from 'node:url';
const root = process.argv[2];
const {launch} = await import(pathToFileURL(`${root}/audit/browser.mjs`)), {city, probe, serve, until} = await import(pathToFileURL(`${root}/audit/perf.mjs`));
const pause = ms => new Promise(done => setTimeout(done, ms));
for (const arg of process.argv.slice(3)) {
  const [how, secs] = arg.split(':'), server = await serve(`${root}/_site`), page = await launch({width: 480, height: 300, ratio: 1});
  try {
    await page.send('Page.addScriptToEvaluateOnNewDocument', {source: probe+`;{let n=0;const r=requestAnimationFrame;window.frames=()=>n;const f=()=>{n++;r(f)};r(f)}`});
    await city(page, server.url, 1); await until(page, "!document.getElementById('demo').hidden", 'Demo');
    await page.run("document.getElementById('demo').click()");
    await until(page, "document.body.classList.contains('touring')&&window.tour?.player.ready", 'Tour');
    if (how === 'pause') await page.run('tour.pause()');
    const f0 = await page.run('frames()'); await pause(secs*1000);
    const s0 = Date.now(), f1 = await page.run('frames()'), jsWait = Date.now()-s0;
    // Wait until the renderer has really drawn what the page asked for.
    const s1 = Date.now(); if (how === 'sync') await page.run("(()=>{const g=document.getElementById('city').getContext('webgl2');g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4))})()"); const sync = Date.now()-s1;
    const shot = await page.run('tour.player.index+":"+Math.round(tour.player.tick)');
    await page.run('window.old=true;void setTimeout(()=>location.reload())');
    const r0 = Date.now(), t = () => ((Date.now()-r0)/1000).toFixed(1); let first, tour;
    while (Date.now()-r0 < 240000) {
      if (!first && await page.run('!window.old&&!!document.body').catch(() => false)) first = t();
      if (await page.run("!window.old&&document.body.classList.contains('touring')&&!!window.tour?.player.ready").catch(() => false)) { tour = t(); break; }
      await pause(100);
    }
    console.log(arg, `frames=${f1-f0} jsWait=${jsWait}ms sync=${sync}ms shot=${shot} firstAnswer=${first}s ready=${tour}s`, page.errors.join('|'));
  } catch (e) { console.log(arg, 'FAILED', e.message); }
  finally { await page.close(); server.close(); }
}
console.log('END');
