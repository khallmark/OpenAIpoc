// How dark and how speckled are the sides that the original camera never drew?
//   node audit/backs.mjs                     the whole library, by kind of tile
//   node audit/backs.mjs list=40             the darkest backs too
//   node audit/backs.mjs only=39INCUB out=backs.json model=OTHER/ground/model.js
// It reads the paint from the atlas along each face, so it needs no browser. A seen
// side is one that faces the original camera; undersides are left out.
import {readFileSync, writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {gunzipSync} from 'node:zlib';
import {pathToFileURL} from 'node:url';
import {BACK, backsOf} from '../ground/backs.js';

export const luma = (p, i) => .3*p[i]+.59*p[i+1]+.11*p[i+2];

// Light, dark share and speckle of the seen and the unseen sides of one mesh.
export function sides({vertices, atlas}, {start, count}, id, back=id) {
    const at = (x, y) => 4*(Math.max(0, Math.min(atlas.width-1, Math.floor(x)))+
        atlas.width*Math.max(0, Math.min(atlas.height-1, Math.floor(y))));
    const seen = {area: 0, light: 0, dark: 0, speckle: 0}, unseen = {...seen};
    for (let i = start*8; i < (start+count)*8; i += 24) {
        const [a, b, c] = [0, 8, 16].map(n => vertices.subarray(i+n, i+n+8));
        if (a[6] < 0 || a[7] > 127.5 || a[5] < -.3) continue;
        // Tops are always seen, and would hide how the sides compare.
        if (a[5] > .7) continue;
        const e = [0, 1, 2].map(k => (b[k]-a[k])*(k === 2 ? 1.633 : 1)), f = [0, 1, 2].map(k => (c[k]-a[k])*(k === 2 ? 1.633 : 1));
        const area = Math.hypot(e[1]*f[2]-e[2]*f[1], e[2]*f[0]-e[0]*f[2], e[0]*f[1]-e[1]*f[0])/2;
        const side = a[3]+a[4]+.8165*a[5] > 0 ? seen : unseen;
        const steps = Math.max(1, Math.ceil(Math.sqrt(area)/1.5)), share = area/(steps*steps);
        for (let j = 0; j < steps; j++) for (let k = 0; k < 2*(steps-j)-1; k++) {
            const odd = k & 1, s = ((k >> 1)+(odd ? 2/3 : 1/3))/steps, t = (j+(odd ? 2/3 : 1/3))/steps;
            const mix = n => a[n]+(b[n]-a[n])*s+(c[n]-a[n])*t;
            const n = a[6] >= BACK ? back : id, x = n%32*64+8+mix(6)%BACK, y = (n >> 5)*80+16+mix(7), here = luma(atlas.pixels, at(x, y));
            side.area += share;
            side.light += share*here;
            if (here < 24) side.dark += share;
            side.speckle += share*(Math.abs(here-luma(atlas.pixels, at(x+1, y)))+Math.abs(here-luma(atlas.pixels, at(x, y+1))))/2;
        }
    }
    for (const s of [seen, unseen]) if (s.area) for (const k of ['light', 'dark', 'speckle']) s[k] /= s.area;
    return {seen, unseen};
}

export function library(only) {
    const root = new URL('../build/ground-explorer/', import.meta.url);
    const {sets, palette} = JSON.parse(readFileSync(new URL('catalog.json', root)));
    return {palette, sets: sets.filter(s => !only || only.includes(s.id)).map(s =>
        ({id: s.id, open: () => ({...JSON.parse(gunzipSync(readFileSync(new URL(`${s.id}.gz`, root)))), set: s})}))};
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
    const options = Object.fromEntries(process.argv.slice(2).map(s => s.split('=')));
    const {prepare} = await import(options.model ? pathToFileURL(resolve(options.model)) : '../ground/model.js');
    const {palette, sets} = library(options.only?.split(',')), rows = new Map();
    for (const {id, open} of sets) {
        const pack = open(), made = prepare(pack, palette), uses = new Map(), backs = new Map(backsOf(made.atlas));
        for (const [key, {records}] of Object.entries(pack.sectors)) if (!key.startsWith('cap'))
            for (const c of records) uses.set(c & 1023, (uses.get(c & 1023) ?? 0)+1);
        for (const [record, [sprite, shape, , tag]] of Object.entries(pack.parts)) {
            const mesh = pack.meshes[shape], count = uses.get(Number(record)) ?? 0;
            if (rows.has(tag)) { rows.get(tag).count += count; continue; }
            if (!mesh.count || mesh.glass || mesh.field) continue;
            const {seen, unseen} = sides(made, mesh, mesh.texture?.sprite ?? sprite, backs.get(mesh.texture?.sprite ?? sprite));
            if (seen.area && unseen.area) rows.set(tag, {tag, set: id, count, seen, unseen});
        }
    }
    const list = [...rows.values()];
    const line = (name, rows) => {
        const mean = (side, key) => rows.reduce((n, r) => n+r[side][key]*r[side].area, 0)/rows.reduce((n, r) => n+r[side].area, 0);
        const worse = rows.filter(r => r.unseen.light < .75*r.seen.light).length;
        const black = rows.filter(r => r.unseen.dark > .5).length;
        console.log(`${name.padEnd(16)}${String(rows.length).padStart(6)}`, ...['light', 'dark', 'speckle'].flatMap(k => ['seen', 'unseen'].map(s =>
            (k === 'dark' ? `${(100*mean(s, k)).toFixed(1)}%` : mean(s, k).toFixed(1)).padStart(9))), String(worse).padStart(9), String(black).padStart(9));
    };
    console.log(`${'kind'.padEnd(16)} tiles     light    behind      dark    behind   speckle    behind   dimmer*   black**`);
    for (const [name, kind] of [['floors', 'G'], ['walls', 'LR'], ['objects', 'F'], ['all', 'GLRF']]) {
        const some = list.filter(r => kind.includes(r.tag[2]));
        if (some.length) line(name, some);
    }
    for (const [name, low, high] of [['alien objects', 39, 48], ['UFO objects', 51, 58]]) {
        const some = list.filter(r => r.tag[2] === 'F' && Number(r.tag.slice(0, 2)) >= low && Number(r.tag.slice(0, 2)) <= high);
        if (some.length) line(name, some);
    }
    console.log('* backs under three quarters of the light of the seen sides  ** backs more than half black');
    if (options.list) for (const r of list.toSorted((a, b) => b.unseen.dark*b.count-a.unseen.dark*a.count).slice(0, Number(options.list)))
        console.log(r.tag.padEnd(8), r.set.padEnd(9), `×${r.count}`.padEnd(8), `light ${r.seen.light.toFixed(0)} → ${r.unseen.light.toFixed(0)}`.padEnd(18), `dark ${(100*r.seen.dark).toFixed(0)}% → ${(100*r.unseen.dark).toFixed(0)}%`);
    if (options.out) writeFileSync(options.out, JSON.stringify(list));
}
