// The complete list of views an audit must contain. capture.mjs photographs
// from it, and assign.mjs checks the result against it.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {gunzipSync} from 'node:zlib';
import {choices, prepare, scene} from '../ground/model.js';
import {collect} from './models.js';
import {root} from './browser.mjs';

const data = join(root, 'build/ground-explorer');
export const CITIES = [1, 2, 3, 4, 5], BLOCKS = 5;

// Maps wider than this are split, so a tile never falls below a few pixels.
const LARGEST = 36, BLOCK = 28;
function blocks([w, h]) {
    if (Math.max(w, h) <= LARGEST) return [[null, 'whole']];
    const nx = Math.ceil(w/BLOCK), ny = Math.ceil(h/BLOCK), list = [];
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++)
        list.push([[Math.floor(i*w/nx), Math.floor(j*h/ny), Math.floor((i+1)*w/nx), Math.floor((j+1)*h/ny)], `${i}.${j}`]);
    return list;
}

// Sheet names and rows per sheet match captureMap in ground.js.
const ROWS = {a: 7, b: 5};
function mapSheets(id, key, label, floors) {
    const names = [];
    for (const mesh of ['', '-mesh']) for (const part of ['a', 'b'])
        for (let page = 0; page*ROWS[part] < floors; page++)
            names.push(`maps/${id}/${key}${label === 'whole' ? '' : '-'+label}-${part}${page || ''}${mesh}.jpg`);
    return names;
}

// Every library model on the maps with the sprites it stands for, under the first
// tileset that has it. captureModels in ground.js draws them.
export const MODELS = 48;
const roomsOf = pack => Object.keys(pack.sectors).filter(key => !key.startsWith('cap')).map(key => [key, scene(pack, key)]);
function open(set) {
    const pack = JSON.parse(gunzipSync(readFileSync(join(data, `${set.id}.gz`))));
    pack.set = set;
    return pack;
}
/** The library models on the maps of one tileset. */
export function modelled(id) {
    const {sets, palette} = JSON.parse(readFileSync(join(data, 'catalog.json'))), set = sets.find(s => s.id === id);
    if (!set) throw Error(`Unknown tileset: ${id}`);
    const pack = open(set);
    prepare(pack, palette);
    return collect(new Map(), pack, roomsOf(pack));
}

const args = (...list) => JSON.stringify(list).slice(1, -1);

// Always covers every tileset: a tile model belongs to the first tileset that
// uses it, and its count is the total over all of them. The plain look has no
// library models to show.
export function plan(look='enhanced') {
    const {sets, palette} = JSON.parse(readFileSync(join(data, 'catalog.json')));
    const jobs = [], seen = new Map(), models = new Map();
    for (const set of sets) {
        const pack = open(set);
        const views = choices(pack), used = new Map(), {vertices} = prepare(pack, palette);
        for (const [key, {records}] of Object.entries(pack.sectors))
            if (!key.startsWith('cap')) for (const cell of records) used.set(cell & 1023, (used.get(cell & 1023) ?? 0)+1);
        const sizeOf = key => key.startsWith('plan') ? pack.chunk.map((n, i) => n*pack.size[i]) : pack.sectors[key].size;
        for (const {key} of views) {
            const parts = key.startsWith('plan') ? pack.layouts[Number(key.slice(4))].length : 0;
            const floors = [...new Set(scene(pack, key).batches.map(b => b.z+1))].sort((a, b) => a-b);
            // Assembled maps repeat their sectors, but only they show the joins.
            // The base plans reuse one set of rooms, so the first two stand for all.
            const repeat = pack.facilities && parts > 1 && !['plan0', 'plan1'].includes(key);
            const list = parts > 1 ? [[null, 'whole'], ...(repeat ? [] : blocks(sizeOf(key)).filter(b => b[0]))] : blocks(sizeOf(key));
            for (const [box, label] of list) jobs.push({kind: 'maps', set: set.id, cost: sizeOf(key)[2], join: parts > 1 && Boolean(box),
                views: floors.map(level => [set.id, key, label, level].join('/')),
                sheets: mapSheets(set.id, key, label, floors.length), call: `captureMap(${args(set.id, key, box, label)})`});
        }
        // One relit sheet per tileset, on its first sector.
        const {key} = views.find(v => !v.key.startsWith('plan')) ?? views[0], [box, label] = blocks(sizeOf(key))[0];
        jobs.push({kind: 'lit', set: set.id, cost: 3, sheets: [`lit/${set.id}/${key}${label === 'whole' ? '' : '-'+label}.jpg`],
            call: `captureLit(${args(set.id, key, box, label)})`});
        const fresh = [];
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
        for (let i = 0; i < fresh.length; i += 34) jobs.push({kind: 'tiles', set: set.id, cost: 4, page: i/34+1, tiles: fresh.slice(i, i+34),
            sheets: [`tiles/${set.id}/${String(i/34+1).padStart(2, '0')}.jpg`]});
        if (look === 'enhanced') collect(models, pack, roomsOf(pack));
    }
    // The last tileset has to be read before the counts are complete.
    for (const [id, entries] of Map.groupBy(models.values(), e => e.sets[0]))
        for (let i = 0; i < entries.length; i += MODELS) jobs.push({kind: 'models', set: id, cost: 4, page: i/MODELS+1, models: entries.slice(i, i+MODELS),
            sheets: [`models/${id}/${String(i/MODELS+1).padStart(2, '0')}.jpg`]});
    for (const number of CITIES) jobs.push({kind: 'cities', number,
        sheets: Array.from({length: BLOCKS**2}, (_, i) => `cities/${number}/${i%BLOCKS}-${Math.floor(i/BLOCKS)}.jpg`)});
    return jobs;
}

// Entries of maps.json, tiles.json and models.json that the plan still asks for. Tile
// counts always come from the plan, since they span all tilesets.
export function current(jobs, kind, checks) {
    if (kind === 'maps') {
        const views = new Set(jobs.flatMap(j => j.views ?? []));
        return checks.filter(c => views.has([c.id, c.key, c.label, c.level].join('/')));
    }
    if (kind === 'models') {
        const planned = new Map(jobs.flatMap(j => (j.models ?? []).map((m, i) => [`${j.set}/${j.page}/${i+1}`, m.model])));
        return checks.filter(c => planned.get(`${c.id}/${c.page}/${c.n}`) === c.model);
    }
    const tiles = new Map(jobs.flatMap(j => (j.tiles ?? []).map(t => [`${j.set}/${t.record}`, t])));
    return checks.filter(c => tiles.has(`${c.id}/${c.record}`)).map(c => {
        const {count, sets} = tiles.get(`${c.id}/${c.record}`);
        return {...c, count, sets};
    });
}
