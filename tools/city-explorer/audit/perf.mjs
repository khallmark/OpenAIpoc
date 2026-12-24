// Repeatable performance runs of the built City and Battlescape pages.
//
//   node audit/perf.mjs SITE [out=FILE] [only=a,b] [runs=3] [frames=1] [ratio=1] [shots=DIR]
//
// Every scenario uses a fixed map, seed, camera path, viewport and clock, and
// draws each frame directly instead of waiting for the display. Times come from
// a page without the probe, counters from a second page with it.
import {execFileSync} from 'node:child_process';
import {mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {createServer} from 'node:http';
import {extname, join, normalize, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';
import {launch} from './browser.mjs';

const options = Object.fromEntries(process.argv.slice(3).map(a => a.split('=')));
const runs = Number(options.runs ?? 3), only = options.only?.split(',');
// frames=.25 draws a quarter of each path, for software rendering.
const share = Number(options.frames ?? 1), ratio = Number(options.ratio ?? 1);
export const probe = readFileSync(fileURLToPath(new URL('probe.js', import.meta.url)), 'utf8');
const width = 1280, height = 720;
// The craft in Fly choose routes at random. Give every run the same choices.
const seeded = `{let n=1;reseed=()=>{n=1};Math.random=()=>{n=n+0x6d2b79f5|0;let t=Math.imul(n^n>>>15,1|n);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}`;

// These run inside each page's own scope, where its camera and draw live.
const timed = `(work) => { const a=performance.now(); work(); const b=performance.now();
  gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4)); return [b-a, performance.now()-b]; }`;
const cityHook = `window.perf={
  pose(v,hour){clearTimeout(settle);cancelAnimationFrame(animation);queued=fit=false;[X,Y,Z,angle,tilt,s]=v;if(hour!==undefined)sunHour=hour},
  frame(moving,scale=1){clearTimeout(settle);queued=false;return (${timed})(()=>draw(moving,scale))},
  replay(seed,cam='close'){openBattle(seed,0,cam,false)},replayAt(t){battleT=t;queued=false},
  fly(){$('fly').click();pause(false);cancelAnimationFrame(animation);quality=1},flying:()=>!!fleet&&!arriving,
  restart(){cancelAnimationFrame(animation);reseed();battle=encounter(height,downtown);rider=battle.bike;clock=0;ride()},
  flyOn(dt){cancelAnimationFrame(animation);battle.advance(dt,null,false);clock=battle.ticks/144;ride()}};
// The land outside the walls arrives after the city. Older builds have none.
(typeof sceneryLoaded==='undefined'?Promise.resolve():sceneryLoaded).then(()=>{perf.loaded=true});
if(url.searchParams.has('bench'))`;
const groundHook = `{const gl=canvas.getContext('webgl2');window.perf={ready:()=>!!units&&!!map,
  arm(seed,level){fight.seed=seed;floor(level);clearFight();arm();return fight.timeline.duration},
  focus,timeline:()=>fight.timeline,scene:()=>map,turn(yaw){camera.yaw=iso.yaw+yaw},map(id){location.hash=id},name:()=>pack?.set.id,
  // Sample the fight, prepare and submit the frame, then wait for it.
  frame(t){const a=performance.now();
    if(fight.timeline){fight.time=t;camera.fx=sample(fight.timeline,t,[camera.solo?(camera.level-1)*20:-Infinity,camera.level*20],units?.muzzles)}
    const b=performance.now();return [b-a,...(${timed})(()=>gpu.draw(camera,t*1000))]}}}
    if(location.search.includes('bench'))`;

// `edit(path, text)` may change a page on its way out, for a comparison.
export function serve(site, edit = (path, text) => text) {
    site = resolve(site);
    const types = {'.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json', '.svg':'image/svg+xml'};
    const server = createServer((request, response) => {
        try {
            let path = decodeURIComponent(new URL(request.url, 'http://x').pathname);
            if (path.endsWith('/')) path += 'index.html';
            const file = normalize(join(site, path));
            if (!file.startsWith(site+sep)) throw Object.assign(Error('Outside'), {code: 'ENOENT'});
            let body = readFileSync(file);
            const splice = path === '/index.html' ? ["if(url.searchParams.has('bench'))", cityHook] :
                path === '/ground/viewer.js' ? ["if(location.search.includes('bench'))", groundHook] : null;
            if (splice) {
                const page = body.toString();
                if (page.split(splice[0]).length !== 2) throw Error(`${path} has no single bench hook.`);
                body = edit(path, page.replace(splice[0], () => splice[1]));
            }
            response.setHeader('content-type', types[extname(file)] ?? 'application/octet-stream');
            response.end(body);
        } catch (e) {
            response.statusCode = e.code === 'ENOENT' ? 404 : 500;
            response.end(e.message);
        }
    });
    return new Promise(done => server.listen(0, '127.0.0.1', () => done({url: `http://127.0.0.1:${server.address().port}`, close: () => server.close()})));
}

const pause = ms => new Promise(done => setTimeout(done, ms));
export async function until(page, test, what, limit=120000) {
    for (const end = Date.now()+limit; Date.now() < end; await pause(100)) if (await page.run(`Boolean(${test})`)) return;
    throw Error(`${what} did not become ready. ${page.errors.splice(0).join(' ')}`);
}
export const city = (page, url, map, extra='') => page.go(`${url}/?bench&map=${map}${extra}`).then(() => until(page, 'window.perf?.loaded', `City ${map}`));
async function ground(page, url, hash) {
    await page.go(`${url}/ground/?bench#${hash}`);
    await until(page, 'window.perf?.ready()', `Ground ${hash}`);
    // Let late models and materials arrive before the first timed frame.
    await pause(1500);
}

// A scenario prepares a page, then returns the source of a function that draws
// frame i and gives its times.
const rad = Math.PI/180, hours = {noon: 12, night: 21};
const pan = (from, step, hour) => async (page, url) => {
    await city(page, url, 5);
    return {frames: 120, body: `perf.pose([${from[0]}+i*${step[0]},${from[1]}+i*${step[1]},${from.slice(2).join()}],${hour});return perf.frame(true)`};
};
const still = (view, hour) => async (page, url) => {
    await city(page, url, 5);
    return {frames: 60, body: `perf.pose([${view.join()}],${hour});return perf.frame(false)`};
};
const overhead = [1600, 1600, 26, 30*rad, 60*rad, .33], district = [2000, 1100, 54, 33*rad, 31*rad, 1.25], street = [2050, 1180, 20, 33*rad, 12*rad, 7];
const fight = (hash, seed, from, step, frames, setup='') => async (page, url) => {
    await ground(page, url, hash);
    await page.run(`perf.arm(${seed},${hash.split("/")[2]});${setup}`);
    return {frames, body: `return perf.frame(${from}+i*${step})`};
};
// Eight launcher blasts at one moment, 1.2 s on: their smoke overlaps. The walls
// stay whole, so this holds only the cost of the effects.
const blasts = zoom => async (page, url) => {
    await ground(page, url, '02/plan0/2');
    await page.run(`(async()=>{perf.arm(7,2);const {world,spans,impactAt,random}=await import('/ground/battle.js'),{arsenal}=await import('/ground/arsenal.js');
        const t=perf.timeline(),at=t.blasts.find(b=>b.weapon==='launcher').at,map=perf.scene();
        for(const k of ['removals','debris','scorch','shots','hits','acts','blasts','particles','lights'])t[k].length=0;
        t.duration=40;const w=world(map);
        for(const [x,y] of [[0,0],[-20,10],[-30,35],[-40,-10],[-45,45],[-60,20],[-10,70],[-70,45]])
            impactAt(t,w,{...arsenal.launcher,power:0},'launcher',5,{point:[at[0]+x,at[1]+y,at[2]],normal:[0,0,1],part:null},random(7),()=>[.5,.5,.5],spans(w),new Set(),{z:1});
        t.particles.sort((a,b)=>a.t-b.t);t.scorch.length=0;perf.focus(at,${zoom})})()`);
    return {frames: 60, body: 'return perf.frame(6.2+i*.001)'};
};
// Turning the whole building redraws every still part.
const orbit = hash => async (page, url) => {
    await ground(page, url, hash);
    return {frames: 120, body: 'perf.turn(i*.02);return perf.frame(i/30)'};
};
// One moment of the city replay, seen from the crash site.
const moment = t => async (page, url) => {
    await city(page, url, 1);
    await page.run("perf.replay(1,'crash')");
    await until(page, 'perf.flying()', 'Craft');
    return {frames: 60, body: `perf.replayAt(${t}+i*.001);return perf.frame(false)`};
};
const scenarios = {
    'city-overhead-still': still(overhead, hours.noon),
    'city-district-still': still(district, hours.noon),
    'city-street-still': still(street, hours.noon),
    'city-street-night': still(street, hours.night),
    // The same street with named surface materials, where a build has them.
    'city-street-enhanced': async (page, url) => {
        await city(page, url, 5, '&look=enhanced');
        await until(page, "document.querySelector('#looks [data-look=enhanced]')?.getAttribute('aria-pressed')!=='false'", 'Enhanced');
        return {frames: 60, body: `perf.pose([${street.join()}],${hours.noon});return perf.frame(false)`};
    },
    'city-overhead-pan': pan(overhead, [12, 6], hours.noon),
    'city-district-pan': pan(district, [10, 5], hours.noon),
    'city-street-pan': pan(street, [4, 2], hours.noon),
    'city-street-pan-night': pan(street, [4, 2], hours.night),
    // One move from the whole city down to the street.
    'city-descent': async (page, url) => {
        await city(page, url, 5);
        return {frames: 120, body: `const from=[${overhead.join()}],to=[${street.join()}],k=i/119,e=k*k*(3-2*k);
            perf.pose(from.map((v,n)=>n===5?v*(to[n]/v)**e:v+(to[n]-v)*e),${hours.noon});return perf.frame(true)`};
    },
    'city-flight': async (page, url) => {
        await city(page, url, 5);
        await page.run('perf.fly()');
        await until(page, 'perf.flying()', 'Craft');
        await page.run('perf.restart()');
        return {frames: 180, body: 'perf.flyOn(1/30);return perf.frame(true)'};
    },
    'city-replay': async (page, url) => {
        await city(page, url, 1);
        await page.run('perf.replay(1)');
        await until(page, 'perf.flying()', 'Craft');
        return {frames: 120, body: 'perf.replayAt(8+i*.1);return perf.frame(true)'};
    },
    // Many lights at once: the missile fight, then the crash one tenth after impact.
    'city-missiles': moment(14.3),
    'city-crash': moment(25.1),
    'ground-idle': async (page, url) => {
        await ground(page, url, '02/plan0/2');
        return {frames: 60, body: 'return perf.frame(i/30)'};
    },
    'ground-orbit': orbit('02/plan0/2/enhanced'),
    // Sections with the most copies of the heavier 3D props.
    'props-robots': orbit('27/10/3/enhanced'),
    'props-statues': orbit('35/03/2/enhanced'),
    'props-cars': orbit('12/13/1/enhanced'),
    'props-bed': orbit('14/plan0/1/enhanced'),
    'props-hospital': orbit('03/07/4/enhanced'),
    'ground-blasts-tactical': blasts(6),
    'ground-blasts-close': blasts(18),
    'ground-fight': fight('02/plan0/2', 7, 2, .1, 120),
    // Seed 42 brings the Police Station down at 22 to 26 s.
    'ground-collapse': fight('02/plan0/2/enhanced', 42, 21, 1/30, 180),
    // The floor-wide view with several shooters, in the enhanced look.
    'ground-enhanced': fight('02/14/5/enhanced', 7, 1, .1, 60),
    'ground-settled': fight('02/plan0/2/enhanced', 42, 26, .02, 60, 'perf.focus([410,827,8],3.2);'),
};

// Megabytes held by each kind of browser process.
function memory(root) {
    const rows = execFileSync('ps', ['-axo', 'pid=,ppid=,rss=,args='], {maxBuffer: 1<<26}).toString().trim().split('\n')
        .map(line => line.trim().match(/^(\d+)\s+(\d+)\s+(\d+)\s+(.*)$/)).filter(Boolean);
    const family = new Set([root]), sum = {};
    for (let grown = true; grown;) {
        grown = false;
        for (const [, pid, parent] of rows) if (family.has(+parent) && !family.has(+pid)) { family.add(+pid); grown = true; }
    }
    for (const [, pid, , rss, args] of rows) if (family.has(+pid)) {
        const kind = args.match(/--type=([\w-]+)/)?.[1] ?? 'browser';
        let size = rss/1024;
        // Resident size leaves out the graphics memory of a Mac process.
        if (process.platform === 'darwin') try {
            const [, n, unit] = execFileSync('footprint', [pid]).toString().match(/Footprint: ([\d.]+) (KB|MB|GB)/);
            size = n*{KB: 1/1024, MB: 1, GB: 1024}[unit];
        } catch {}
        if (kind === 'renderer' || kind === 'gpu-process') sum[kind] = Math.round((sum[kind] ?? 0)+size);
    }
    return sum;
}
// Repeated map changes in one tab. Cities load a new page each time; ground maps
// replace each other inside one page.
async function switches(server) {
    const result = {};
    for (const kind of ['city', 'ground']) {
        const page = await launch({width, height, ratio}), steps = [];
        try {
            await page.send('Page.addScriptToEvaluateOnNewDocument', {source: seeded});
            await page.send('Page.addScriptToEvaluateOnNewDocument', {source: probe});
            const maps = kind === 'city' ? [1, 2, 3, 4, 5, 1, 2, 3, 4, 5] : ['02/plan0/2', '14/plan0/2', '23/01/3', '11/11/3', '37/plan0/4', '02/plan0/2', '14/plan0/2', '23/01/3', '11/11/3', '37/plan0/4'];
            if (kind === 'ground') await ground(page, server.url, maps[0]);
            for (const map of maps) {
                const start = Date.now();
                if (kind === 'city') await city(page, server.url, map);
                else {
                    await page.run(`perf.map('${map}')`);
                    await until(page, `perf.name()?.startsWith('${map.slice(0, 2)}')&&document.getElementById('message').hidden`, `Ground ${map}`);
                }
                const ms = Date.now()-start;
                await pause(3000);
                steps.push({map, ms, ...memory(page.pid), live: await page.run('glProbe.live()')});
                console.log(kind, JSON.stringify(steps.at(-1)));
            }
        } finally {
            await page.close();
        }
        result[kind] = steps;
    }
    return result;
}

const at = (sorted, q) => sorted[Math.min(sorted.length-1, Math.floor(q*sorted.length))];
const round = v => Math.round(v*100)/100;
function summary(frames) {
    const parts = frames[0].length === 3 ? ['simulate', 'submit', 'finish'] : ['submit', 'finish'];
    const total = frames.map(f => f.reduce((a, b) => a+b)).sort((a, b) => a-b);
    const result = {median: round(at(total, .5)), p95: round(at(total, .95)), max: round(total.at(-1))};
    parts.forEach((name, k) => {
        const list = frames.map(f => f[k]).sort((a, b) => a-b);
        result[name] = [.5, .95].map(q => round(at(list, q)));
    });
    return result;
}

async function main() {
    const site = resolve(process.argv[2] ?? '_site'), server = await serve(site), results = {};
    let renderer;
    try {
        if (!only || only.includes('switches')) results.switches = await switches(server);
        for (const [name, prepare] of Object.entries(scenarios)) {
            if (only && !only.includes(name)) continue;
            const frames = [], loads = [], stalls = [];
            let counters, live;
            for (let run = 0; run <= runs; run++) {
                const page = await launch({width, height, ratio});
                try {
                    const counting = run === runs;
                    await page.send('Page.addScriptToEvaluateOnNewDocument', {source: seeded});
                    if (counting) await page.send('Page.addScriptToEvaluateOnNewDocument', {source: probe});
                    const start = Date.now(), {frames: length, body} = await prepare(page, server.url), count = Math.ceil(length*share);
                    if (!counting) loads.push(Date.now()-start);
                    // Graphics cards and compilers need a few frames to reach their speed.
                    await page.run(`window.step=i=>{${body}};for(let i=0;i<${Math.ceil(20*share)};i++)step(0);0`);
                    if (counting) {
                        counters = await page.run(`(()=>{const all=[];for(let i=0;i<${count};i++){glProbe.take();step(i);all.push(glProbe.take())}
                            const sum={};for(const c of all)for(const k in c)sum[k]=(sum[k]??0)+c[k];
                            const worst=Math.max(...all.map(c=>c.uploadBytes??0));
                            return {perFrame:Object.fromEntries(Object.entries(sum).map(([k,v])=>[k,Math.round(v/all.length*100)/100])),shadowPasses:sum.shadowPasses??0,worstUploadBytes:worst}})()`);
                        live = await page.run('glProbe.live()');
                        if (options.shots) for (const i of [0, count>>1, count-1]) {
                            // The canvas keeps its picture only within the task that drew it.
                            const data = await page.run(`(step(${i}),document.querySelector('canvas#city,main canvas,canvas').toDataURL('image/png'))`);
                            mkdirSync(options.shots, {recursive: true});
                            writeFileSync(join(options.shots, `${name}-${i}.png`), Buffer.from(data.split(',')[1], 'base64'));
                        }
                    } else {
                        const all = await page.run(`(()=>{const all=[];for(let i=0;i<${count};i++)all.push(step(i));return all})()`);
                        frames.push(...all);
                        const totals = all.map(f => f.reduce((a, b) => a+b)), middle = at([...totals].sort((a, b) => a-b), .5);
                        stalls.push(totals.filter(t => t > 1.5*middle).length);
                    }
                    renderer ??= await page.run("(()=>{const gl=document.createElement('canvas').getContext('webgl2');return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)})()");
                    if (page.errors.length) throw Error(`${name}: ${page.errors.join('\n')}`);
                } finally {
                    await page.close();
                }
            }
            results[name] = {...summary(frames), readyMs: at(loads.sort((a, b) => a-b), .5), stalls, counters, live};
            console.log(name.padEnd(24), JSON.stringify({...results[name], counters: undefined, live: undefined}));
            console.log(' '.repeat(24), JSON.stringify(counters));
        }
    } finally {
        server.close();
    }
    if (options.out) writeFileSync(options.out, JSON.stringify({site, when: new Date().toISOString(), renderer, width, height, ratio, runs, results}, null, 1));
}
if (import.meta.main) await main();
