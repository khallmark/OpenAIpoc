// Photograph every ground map, tile model and city block from eight
// directions and from above. Run assemble.py and pages.mjs first; see README.
//   node audit/capture.mjs [maps] [tiles] [lit] [cities] [joins] [only=02POLICE] [workers=6]
import {createHash} from 'node:crypto';
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {gunzipSync} from 'node:zlib';
import {choices, prepare} from '../ground/model.js';
import {launch, root, serve} from './browser.mjs';

const options = Object.fromEntries(process.argv.slice(2).map(a => a.includes('=') ? a.split('=') : [a, true]));
const all = !['maps','tiles','lit','cities'].some(k => options[k]);
const out = join(root, 'build/audit'), data = join(root, 'build/ground-explorer');
mkdirSync(out, {recursive: true});

// Maps wider than this are split, so a tile never falls below a few pixels.
const LARGEST = 36, BLOCK = 28;
function blocks([w, h]) {
    if (Math.max(w, h) <= LARGEST) return [[null, 'whole']];
    const nx = Math.ceil(w/BLOCK), ny = Math.ceil(h/BLOCK), list = [];
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++)
        list.push([[Math.floor(i*w/nx), Math.floor(j*h/ny), Math.floor((i+1)*w/nx), Math.floor((j+1)*h/ny)], `${i}.${j}`]);
    return list;
}

function plan() {
    const {sets, palette} = JSON.parse(readFileSync(join(data, 'catalog.json')));
    const jobs = [], seen = new Map();
    for (const set of sets.filter(s => !options.only || options.only.split(',').includes(s.id))) {
        const pack = JSON.parse(gunzipSync(readFileSync(join(data, `${set.id}.gz`))));
        pack.set = set;
        const views = choices(pack), used = new Map();
        for (const [key, {records}] of Object.entries(pack.sectors)) {
            if (key.startsWith('cap')) continue;
            const cells = new Uint32Array(Uint8Array.from(Buffer.from(records, 'base64')).buffer);
            for (const cell of cells) used.set(cell & 1023, (used.get(cell & 1023) ?? 0)+1);
        }
        for (const {key} of views) {
            const parts = key.startsWith('plan') ? pack.layouts[Number(key.slice(4))].length : 0;
            const size = key.startsWith('plan') ? pack.chunk.map((n, i) => n*pack.size[i]) : pack.sectors[key].size;
            // Assembled maps repeat their sectors, but only they show the joins.
            // The base plans reuse one set of rooms, so the first two stand for all.
            const repeat = pack.facilities && parts > 1 && !['plan0','plan1'].includes(key);
            for (const [box, label] of parts > 1 ? [[null, 'whole'], ...(repeat ? [] : blocks(size).filter(b => b[0]))] : blocks(size))
                jobs.push({kind: 'maps', set: set.id, cost: size[2], call: `captureMap(${JSON.stringify([set.id, key, box, label]).slice(1, -1)})`});
        }
        // One relit sheet per tileset, on its first sector.
        const first = views.find(v => !v.key.startsWith('plan')) ?? views[0];
        const [box, label] = blocks(first.key.startsWith('plan') ? pack.chunk.map((n, i) => n*pack.size[i]) : pack.sectors[first.key].size)[0];
        jobs.push({kind: 'lit', set: set.id, cost: 3, call: `captureLit(${JSON.stringify([set.id, first.key, box, label]).slice(1, -1)})`});
        const {vertices} = prepare(pack, palette), fresh = [];
        for (const [record, count] of [...used].sort((a, b) => a[0]-b[0])) {
            const [, shape, , tag] = pack.parts[record], mesh = pack.meshes[shape];
            const id = `${tag}:${record >> 8}:${createHash('md5').update(vertices.subarray(mesh.start*8, (mesh.start+mesh.count)*8)).digest('hex')}`;
            if (seen.has(id)) {
                seen.get(id).count += count;
                seen.get(id).sets.push(set.id);
            } else {
                const tile = {record, tag, count, sets: [set.id]};
                seen.set(id, tile);
                fresh.push(tile);
            }
        }
        for (let i = 0; i < fresh.length; i += 34) jobs.push({kind: 'tiles', set: set.id, cost: 4, page: i/34+1, tiles: fresh.slice(i, i+34)});
    }
    return jobs;
}

const keep = j => !options.joins || /"plan\d+",\[/.test(j.call);
const wanted = (all || options.maps || options.tiles || options.lit ? plan() : []).filter(j => (all || options[j.kind]) && (j.kind !== 'maps' || keep(j)));
if (all || options.cities) for (const n of String(options.city ?? "1,2,3,4,5").split(",").map(Number)) wanted.push({kind: 'cities', number: n});
const server = await serve(out), checks = {maps: [], tiles: [], lit: []}, sheets = [], failures = [], started = Date.now();
const sets = [...new Set(wanted.filter(j => j.set).map(j => j.set))];
// Keep a tileset on one page, since decoding it costs more than one sheet.
const queue = [...wanted.filter(j => j.kind === 'cities').map(j => [j]), ...sets.map(id => wanted.filter(j => j.set === id))
    .sort((a, b) => b.reduce((n, j) => n+j.cost, 0)-a.reduce((n, j) => n+j.cost, 0))];
async function work() {
    let page, home;
    const visit = async (url, size) => {
        if (home === url) return;
        await page?.close();
        page = await launch(size);
        await page.go(server.url+url);
        home = url;
    };
    while (queue.length) for (const job of queue.shift()) {
        try {
            if (job.kind === 'cities') {
                await visit(`/_site/?bench&map=${job.number}&view=1600,1600,40,0.78,0.52,1`, {width: 484, height: 400});
                for (let i = 0; i < 200 && !await page.run('Boolean(window.renderStudy)'); i++) await new Promise(r => setTimeout(r, 100));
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
            home = null;
        }
        if (page?.errors.length) failures.push(...page.errors.splice(0).map(e => `${job.kind} ${job.set ?? job.number}: ${e}`));
    }
    await page?.close();
}
await Promise.all(Array.from({length: Number(options.workers ?? 6)}, work));
server.close();
// A partial run refreshes its own entries and keeps the rest.
const read = (name, empty) => existsSync(join(out, name)) ? JSON.parse(readFileSync(join(out, name))) : empty;
const key = {maps: c => [c.id, c.key, c.label, c.level, c.turn].join('/'), tiles: c => `${c.id}/${c.record}`};
for (const kind of ['maps', 'tiles']) if (checks[kind].length) {
    const merged = new Map([...read(`${kind}.json`, []), ...checks[kind]].map(c => [key[kind](c), c]));
    writeFileSync(join(out, `${kind}.json`), JSON.stringify([...merged.values()]));
}
writeFileSync(join(out, 'sheets.json'), JSON.stringify([...new Set([...read('sheets.json', []), ...sheets])].sort(), null, 1));
console.log(`${sheets.length} sheets from ${wanted.length} jobs in ${Math.round((Date.now()-started)/1000)} s → ${out}`);
for (const f of failures) console.error(f);
if (failures.length) process.exit(1);
