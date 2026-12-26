// Repeat the "tour behind the Back button" steps and print what the page waits for after the reload.
// CHROMIUM=... node tourwait.mjs CHECKOUT/tools/city-explorer [times]
import {pathToFileURL} from 'node:url';
const root = process.argv[2], times = Number(process.argv[3] ?? 3);
const {launch} = await import(pathToFileURL(`${root}/audit/browser.mjs`)), {city, probe, serve, until} = await import(pathToFileURL(`${root}/audit/perf.mjs`));
const pause = ms => new Promise(done => setTimeout(done, ms));
const state = `(()=>{const g=n=>{try{return (0,eval)(n)}catch(e){return e.name}};const p=window.tour?.player;return JSON.stringify({old:!!window.old,q:location.search,
  loading:document.getElementById('loading')?.hidden?null:document.getElementById('loading')?.textContent,lost:document.getElementById('city')?.getContext('webgl2')?.isContextLost(),
  touring:document.body?.classList.contains('touring'),tour:!!window.tour,ready:p?.ready,playing:p?.playing,shot:p?.index,tick:p?.tick,perf:window.perf?.loaded,vis:document.visibilityState,age:Math.round(performance.now()),
  kept:sessionStorage.tour?1:0,files:performance.getEntriesByType('resource').length})})()`;
for (let n = 1; n <= times; n++) {
  const server = await serve(`${root}/_site`), page = await launch({width: 480, height: 300, ratio: 1}), t0 = Date.now(), at = () => ((Date.now()-t0)/1000).toFixed(1);
  const say = (...a) => console.log(`#${n}`, at(), ...a);
  try {
    await page.send('Page.addScriptToEvaluateOnNewDocument', {source: probe});
    await city(page, server.url, 1); await until(page, "!document.getElementById('demo').hidden", 'Demo'); say('city 1');
    await page.run("perf.pose([1234,987,40,.5,.6,3],12);document.getElementById('demo').click()");
    await until(page, "document.body.classList.contains('touring')&&window.tour?.player.ready", 'Tour'); say('touring');
    await city(page, server.url, 2); say('city 2');
    await page.run('void setTimeout(()=>history.back())');
    const back = {errors: page.errors, run: test => page.run(test).catch(() => false)};
    const touring = "document.body.classList.contains('touring')&&window.tour?.player.ready&&new URL(location.href).searchParams.get('map')==='1'";
    await until(back, touring, 'Tour after Back'); say('back', await page.run(state));
    await page.run('window.old=true;void setTimeout(()=>location.reload())');
    const r0 = Date.now(); let last = '', done = false;
    while (Date.now()-r0 < 200000) {
      const a = Date.now(), now = await page.run(state).catch(e => 'ERR '+e.message), took = Date.now()-a;
      const key = now.replace(/"(age|tick)":[\d.]+,?/g, '');
      if (key !== last || took > 3000) { say('poll', took+'ms', now); last = key; }
      if (await back.run(`!window.old&&${touring}`)) { done = true; break; }
      await pause(100);
    }
    say(done ? 'PASS' : 'STUCK', ((Date.now()-r0)/1000).toFixed(1)+'s after reload', await page.run(state).catch(e => e.message), page.errors.join(' | '));
  } catch (e) { say('FAILED', e.message, page.errors.join(' | ')); }
  finally { await page.close(); server.close(); }
}
