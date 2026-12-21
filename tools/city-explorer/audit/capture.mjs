// Photograph every ground map, tile model and city block from eight
// directions and from above. Run assemble.py and pages.mjs first; see README.
//   node audit/capture.mjs [maps] [tiles] [lit] [cities] [joins] [only=02POLICE] [city=3] [workers=6]
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {launch, out, serve} from './browser.mjs';
import {current, plan} from './plan.mjs';

const options = Object.fromEntries(process.argv.slice(2).map(a => a.includes('=') ? a.split('=') : [a, true]));
const unknown = Object.keys(options).filter(k => !['maps', 'tiles', 'lit', 'cities', 'joins', 'only', 'city', 'workers'].includes(k));
if (unknown.length) throw Error(`Unknown option: ${unknown.join(', ')}`);
mkdirSync(out, {recursive: true});

// Named kinds win. Otherwise only= means ground, city= means cities and
// joins means maps; with none of them, everything is captured.
const kinds = new Set(['maps', 'tiles', 'lit', 'cities'].filter(k => options[k]));
if (options.joins) kinds.add('maps');
if (options.city) kinds.add('cities');
if (options.only && !['maps', 'tiles', 'lit'].some(k => kinds.has(k))) for (const k of ['maps', 'tiles', 'lit']) kinds.add(k);
if (!kinds.size) for (const k of ['maps', 'tiles', 'lit', 'cities']) kinds.add(k);
const jobs = plan(), sheetsFor = new Set(jobs.flatMap(j => j.sheets));
const only = options.only?.split(','), cities = options.city?.split(',').map(Number);
const lost = (only ?? []).filter(id => !jobs.some(j => j.set === id));
if (lost.length) throw Error(`Unknown tileset: ${lost.join(', ')}`);
const wanted = jobs.filter(j => kinds.has(j.kind) && (j.kind === 'cities' ? !cities || cities.includes(j.number)
    : (!only || only.includes(j.set)) && (j.kind !== 'maps' || !options.joins || j.join)));
const server = await serve(out), checks = {maps: [], tiles: [], lit: []}, sheets = [], failures = [], failed = new Set(), started = Date.now();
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
                await visit('/audit/');
                const call = job.call ?? `captureTiles(${JSON.stringify(job.set)},${JSON.stringify(job.tiles)},${job.page})`;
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
const key = {maps: c => [c.id, c.key, c.label, c.level, c.turn].join('/'), tiles: c => `${c.id}/${c.record}`};
for (const kind of ['maps', 'tiles']) if (checks[kind].length) {
    const merged = new Map([...read(`${kind}.json`, []), ...checks[kind]].map(c => [key[kind](c), c]));
    writeFileSync(join(out, `${kind}.json`), JSON.stringify(current(jobs, kind, [...merged.values()])));
}
writeFileSync(join(out, 'sheets.json'), JSON.stringify([...new Set([...read('sheets.json', []), ...sheets])].filter(s => sheetsFor.has(s) && !failed.has(s)).sort(), null, 1));
console.log(`${sheets.length} sheets from ${wanted.length} jobs in ${Math.round((Date.now()-started)/1000)} s → ${out}`);
for (const f of failures) console.error(f);
if (failures.length) process.exit(1);
