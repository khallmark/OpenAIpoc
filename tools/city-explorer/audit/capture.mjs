// Photograph every ground map, tile model, library model and city block from eight
// directions and from above. Run assemble.py and pages.mjs first; see README.
//   node audit/capture.mjs [look=plain] [maps] [tiles] [models] [lit] [cities] [joins] [only=02POLICE] [city=3] [workers=6]
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {launch, lookIn, lookOf, out as base, serve} from './browser.mjs';
import {current, plan} from './plan.mjs';

const options = Object.fromEntries(process.argv.slice(2).map(a => a.includes('=') ? a.split('=') : [a, true]));
const unknown = Object.keys(options).filter(k => !['maps', 'tiles', 'models', 'lit', 'cities', 'joins', 'only', 'city', 'workers', 'look'].includes(k));
if (unknown.length) throw Error(`Unknown option: ${unknown.join(', ')}`);
// The looks never share a folder, so no list mixes their scores.
const look = lookOf(options.look), out = look === 'plain' ? join(base, 'plain') : base, address = `/audit/?look=${look}`;
if (look === 'plain' && options.models) throw Error('The plain look has no library models.');
mkdirSync(out, {recursive: true});

// Named kinds win. Otherwise only= means ground, city= means cities and
// joins means maps; with none of them, everything is captured.
const ground = ['maps', 'tiles', ...(look === 'plain' ? [] : ['models']), 'lit'];
const kinds = new Set([...ground, 'cities'].filter(k => options[k]));
if (options.joins) kinds.add('maps');
if (options.city) kinds.add('cities');
if (options.only && !ground.some(k => kinds.has(k))) for (const k of ground) kinds.add(k);
if (!kinds.size) for (const k of [...ground, 'cities']) kinds.add(k);
const jobs = plan(look), sheetsFor = new Set(jobs.flatMap(j => j.sheets));
const only = options.only?.split(','), cities = options.city?.split(',').map(Number);
const lost = (only ?? []).filter(id => !jobs.some(j => j.set === id));
if (lost.length) throw Error(`Unknown tileset: ${lost.join(', ')}`);
const wanted = jobs.filter(j => kinds.has(j.kind) && (j.kind === 'cities' ? !cities || cities.includes(j.number)
    : (!only || only.includes(j.set)) && (j.kind !== 'maps' || !options.joins || j.join)));
const server = await serve(out), checks = {maps: [], tiles: [], models: [], lit: []}, sheets = [], failures = [], failed = new Set(), started = Date.now();
const sets = [...new Set(wanted.filter(j => j.set).map(j => j.set))];
// Keep a tileset on one page, since decoding it costs more than one sheet.
const queue = [...wanted.filter(j => j.kind === 'cities').map(j => [j]), ...sets.map(id => wanted.filter(j => j.set === id))
    .sort((a, b) => b.reduce((n, j) => n+j.cost, 0)-a.reduce((n, j) => n+j.cost, 0))];
async function work() {
    let page, home;
    const visit = async (place, size) => {
        if (home === place) return;
        await page?.close();
        page = null;
        page = await launch(size);
        await (typeof place === 'number' ? page.city(server.url, place) : page.go(server.url+place));
        home = place;
    };
    while (queue.length) for (const job of queue.shift()) {
        try {
            if (job.kind === 'cities') {
                await visit(job.number, {width: 484, height: 400});
                for (let y = 0; y < 5; y++) for (let x = 0; x < 5; x++) sheets.push(await page.run(`auditCity(${job.number},${x},${y})`));
            } else {
                await visit(address);
                const call = job.call ?? `${job.models ? 'captureModels' : 'captureTiles'}(${JSON.stringify(job.set)},${JSON.stringify(job.models ?? job.tiles)},${job.page})`;
                const {saved, checks: found} = await page.run(`audit.${call}`);
                sheets.push(...saved);
                checks[job.kind].push(...found);
            }
        } catch (e) {
            failures.push(`${job.kind} ${job.set ?? job.number}: ${e.message}`);
            for (const s of job.sheets) failed.add(s);
            home = null;
        }
        if (page?.errors.length) failures.push(...page.errors.splice(0).map(e => `${job.kind} ${job.set ?? job.number}: ${e}`));
    }
    await page?.close();
}
await Promise.all(Array.from({length: Number(options.workers ?? 6)}, work));
server.close();
// A partial run refreshes its own entries, keeps the rest and drops what the
// plan no longer contains or what just failed.
const read = (name, empty) => existsSync(join(out, name)) ? JSON.parse(readFileSync(join(out, name))) : empty;
const kept = lookIn(out) === look ? read : (name, empty) => empty;
const key = {models: c => `${c.id}/${c.page}/${c.n}`, maps: c => [c.id, c.key, c.label, c.level, c.turn].join('/'), tiles: c => `${c.id}/${c.record}`};
for (const kind of ['maps', 'tiles', 'models']) if (checks[kind].length) {
    const merged = new Map([...kept(`${kind}.json`, []), ...checks[kind]].map(c => [key[kind](c), c]));
    writeFileSync(join(out, `${kind}.json`), JSON.stringify(current(jobs, kind, [...merged.values()])));
}
writeFileSync(join(out, 'sheets.json'), JSON.stringify([...new Set([...kept('sheets.json', []), ...sheets])].filter(s => sheetsFor.has(s) && !failed.has(s)).sort(), null, 1));
writeFileSync(join(out, 'look.json'), JSON.stringify(look));
console.log(`${sheets.length} ${look} sheets from ${wanted.length} jobs in ${Math.round((Date.now()-started)/1000)} s → ${out}`);
for (const f of failures) console.error(f);
if (failures.length) process.exit(1);
