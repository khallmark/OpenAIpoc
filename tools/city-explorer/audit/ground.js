// Browser half of the ground audit. It drives the viewer's own model and
// renderer modules, so a capture shows exactly what the viewer draws. The look
// is in the address: enhanced puts the library models on the map, as the Enhanced
// look of the viewer and the native game do. plain shows the tiles' own shapes.
import {prepare, choices, scene} from '../ground/model.js';
import {renderer} from '../ground/renderer.js';
import {inks, modelsOf, objects, propModels} from '../ground/props.js';
import {loadModels} from '../ground/library.js';
import {surfaceMap} from '../ground/surfaces.js';
import {placements} from './models.js';

const DATA = '/build/ground-explorer/';
const DEG = Math.PI/180, PITCH = 30*DEG;
export const TURNS = [0, 45, 90, 135, 180, 225, 270, 315];
// Nothing in the game palette is close to this, so it always means "no surface".
const EMPTY = '#ff00ff';
const RATIO = 2;
const look = new URLSearchParams(location.search).get('look') ?? 'enhanced';
if (!['enhanced', 'plain'].includes(look)) throw Error(`Unknown look: ${look}`);

const canvas = document.querySelector('canvas');
const gpu = renderer(canvas);
// The enhanced look repaints the glass in the pictures, which would show on the
// sprites too. So they have a renderer of their own, with the game's pictures.
const art = look === 'plain' ? {canvas, gpu} : {canvas: document.body.appendChild(document.createElement('canvas'))};
if (!art.gpu) art.gpu = renderer(art.canvas);
const probe = new OffscreenCanvas(1, 1), pixels = probe.getContext('2d', {willReadFrequently: true});
let catalog, pack, prepared, props, map;

export async function open(id) {
    catalog ??= await (await fetch(DATA+'catalog.json')).json();
    if (pack?.set.id === id) return;
    const set = catalog.sets.find(s => s.id === id);
    const body = (await fetch(`${DATA}${id}.gz`)).body.pipeThrough(new DecompressionStream('gzip'));
    const next = await new Response(body).json();
    next.set = set;
    next.views = choices(next);
    prepared = prepare(next, catalog.palette);
    pack = props = null;
    if (look === 'enhanced') {
        const {failed} = await loadModels(modelsOf(id), inks);
        // An empty place on a sheet would pass for a fault of the model.
        if (failed.length) throw Error(`${id}: could not load ${failed.join(', ')}`);
        props = propModels(prepared, look);
        const {vertices, coat, coats} = props;
        gpu.setAtlas({...prepared, vertices, coat, coats, surfaces: surfaceMap(prepared)});
        art.gpu.setAtlas(prepared);
        art.map = null;
    } else gpu.setAtlas(prepared);
    pack = next;
}

// Puts the props of this look on a map of scene().
const dress = plain => props ? props.scene(plain) : plain;
function show(dressed) {
    map = dressed;
    gpu.setMap(map);
}
// A tile that its object doesn't reach draws nothing, but its floor is there.
const floorsOf = ({batches, empty=[]}) => [...new Set([...batches, ...empty].map(b => b.z+1))].sort((a, b) => a-b);

function resize(canvas, w, h) {
    if (canvas.clientWidth === w && canvas.clientHeight === h) return;
    canvas.style.width = `${w}px`;
    canvas.style.height = `${h}px`;
}

// Centre and scale a box of tiles seen from any angle.
function camera({w, h, yaw, pitch, box, level, mode='model', solo=false, scale=1, relit}) {
    const [x0, y0, x1, y1] = box, cos = Math.cos(yaw), sin = Math.sin(yaw);
    const dx = (x1-x0)*24*Math.SQRT2, dy = (y1-y0)*24*Math.SQRT2, rise = 2.30940108*Math.cos(pitch);
    const low = solo ? level-1 : 0;
    const wide = dx*Math.abs(sin)+dy*Math.abs(cos);
    const tall = (dx*Math.abs(cos)+dy*Math.abs(sin))*Math.sin(pitch)+(level-low)*20*rise;
    const zoom = Math.min((w-8)/wide, (h-8)/tall)*scale;
    const u = ((x0+x1)/2-map.size[0]/2)*24*Math.SQRT2, v = ((y0+y1)/2-map.size[1]/2)*24*Math.SQRT2;
    const up = ((low+level)/2-map.size[2]/2)*20*rise-(u*cos+v*sin)*Math.sin(pitch);
    return {yaw, pitch, zoom, x: -(u*sin-v*cos)*zoom, y: up*zoom, level, solo, walls: true, mode, split: .5,
        lit: Boolean(relit), profile: relit, spill: relit ? 1 : 0, glow: 1, pass: 0, rain: false, storm: false};
}

function shoot(view) {
    const on = view.mode === 'classic' ? art : {canvas, gpu};
    // Most views are not sprites, so their map waits until one is.
    if (on.gpu !== gpu && on.map !== map) on.gpu.setMap(on.map = map);
    resize(on.canvas, view.w, view.h);
    on.gpu.draw(camera(view), null);
    return on.canvas;
}

function read(view) {
    const canvas = shoot(view);
    if (probe.width !== canvas.width || probe.height !== canvas.height) {
        probe.width = canvas.width;
        probe.height = canvas.height;
    }
    pixels.clearRect(0, 0, probe.width, probe.height);
    pixels.drawImage(canvas, 0, 0);
    return pixels.getImageData(0, 0, probe.width, probe.height).data;
}

const black = (p, i) => p[i+3] > 250 && p[i]+p[i+1]+p[i+2] < 12;

// Faults a program can see. Shares are of the visible surface, in percent.
function measure(view, spritePixels) {
    const a = read(view);
    const width = probe.width, height = probe.height;
    let solid = 0, dark = 0;
    for (let i = 0; i < a.length; i += 4) if (a[i+3] > 250) {
        solid++;
        if (black(a, i)) dark++;
    }
    // Tiny gaps that are fully enclosed by surface are seams, not doorways.
    let specks = 0;
    for (let y = 3; y < height-3; y++) for (let x = 3; x < width-3; x++) {
        const i = 4*(y*width+x);
        if (a[i+3] > 200) continue;
        if (a[i-9] > 250 && a[i+15] > 250 && a[i+3-12*width] > 250 && a[i+3+12*width] > 250) specks++;
    }
    // Isolated dark dots: much darker than all four neighbours a little away.
    // This is what shadow dither painted on a floor looks like.
    let dots = 0;
    const tone = i => a[i]+a[i+1]+a[i+2], step = 12, line = 12*width;
    for (let y = 3; y < height-3; y++) for (let x = 3; x < width-3; x++) {
        const i = 4*(y*width+x);
        if (a[i+3] < 251) continue;
        const limit = tone(i)*2+60;
        if (tone(i-step) > limit && tone(i+step) > limit && tone(i-line) > limit && tone(i+line) > limit) dots++;
    }
    // A hair's turn must not change the picture unless faces share a plane.
    const b = read({...view, yaw: view.yaw+.0004});
    let flicker = 0;
    for (let i = 0; i < a.length; i += 4) {
        if (Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])+Math.abs(a[i+3]-b[i+3]) > 90) flicker++;
    }
    const share = n => solid ? +(100*n/solid).toFixed(3) : 0;
    const result = {black: share(dark), specks: share(specks), dots: share(dots), flicker: share(flicker)};
    if (spritePixels) {
        let missing = 0, extra = 0, both = 0, error = 0, inkedBlack = 0, art = 0;
        const frame = () => [Infinity, Infinity, -1, -1], drawn = frame(), painted = frame();
        const grow = (box, i) => {
            const x = i/4%width, y = Math.floor(i/4/width);
            box.splice(0, 4, Math.min(box[0], x), Math.min(box[1], y), Math.max(box[2], x), Math.max(box[3], y));
        };
        for (let i = 0; i < a.length; i += 4) {
            const here = a[i+3] > 128, there = spritePixels[i+3] > 128;
            // Black pixels in the art are mostly dithered ground shadow, which
            // the 3D view casts for itself. Do not count them as lost surface.
            if (there && black(spritePixels, i)) {
                inkedBlack++;
                art++;
                continue;
            }
            if (there) art++;
            if (here) grow(drawn, i);
            if (there) grow(painted, i);
            if (here && there) {
                both++;
                error += Math.abs(a[i]-spritePixels[i])+Math.abs(a[i+1]-spritePixels[i+1])+Math.abs(a[i+2]-spritePixels[i+2]);
            } else if (there) missing++;
            else if (here) extra++;
        }
        const part = n => art ? +(100*n/art).toFixed(1) : 0;
        Object.assign(result, {missing: part(missing), extra: part(extra), colour: both ? +(error/both/3).toFixed(1) : 0,
            spriteBlack: part(inkedBlack)});
        // Size of the surface in percent of the sprite's.
        const size = k => art > inkedBlack && solid ? Math.round(100*(drawn[k+2]-drawn[k]+1)/(painted[k+2]-painted[k]+1)) : 0;
        Object.assign(result, {wide: size(0), tall: size(1)});
    }
    return result;
}

function sheet(width, height) {
    const c = new OffscreenCanvas(width, height), g = c.getContext('2d');
    g.fillStyle = '#15181c';
    g.fillRect(0, 0, width, height);
    g.imageSmoothingQuality = 'high';
    return {c, g, text(s, x, y, size=13, color='#fff') {
        g.font = `${size}px Menlo, monospace`;
        g.fillStyle = color;
        g.fillText(s, x, y);
    }, cell(view, x, y) {
        g.fillStyle = EMPTY;
        g.fillRect(x, y, view.w, view.h);
        g.drawImage(shoot(view), x, y, view.w, view.h);
    }, async save(name) {
        const blob = await c.convertToBlob({type: 'image/jpeg', quality: .9});
        const response = await fetch(`/save/${name}`, {method: 'POST', body: blob});
        if (!response.ok) throw Error(`Could not save ${name}`);
        return name;
    }};
}

// One block of one map. Sheet "a" has the four corner views, the plan and
// the original sprites for every floor; sheet "b" has the four side views.
export async function captureMap(id, key, box, label, modes=['model','mesh']) {
    await open(id);
    show(dress(scene(pack, key)));
    const floors = floorsOf(map);
    const area = box ?? [0, 0, map.size[0], map.size[1]];
    const saved = [], checks = [];
    const tilted = turn => ({yaw: turn*DEG, pitch: PITCH});
    const top = {yaw: 90*DEG, pitch: 90*DEG};
    for (const level of floors) {
        const base = {w: 320, h: 230, box: area, level};
        const sprites = read({...base, ...tilted(45), mode: 'classic'}).slice();
        for (const turn of TURNS) checks.push({id, key, label, level, turn, ...measure({...base, ...tilted(turn)}, turn === 45 ? sprites : null)});
        checks.push({id, key, label, level, turn: 'top', ...measure({...base, ...top})});
    }
    for (const mode of modes) for (const part of ['a','b']) {
        const angles = part === 'a' ? [45, 135, 225, 315, 'top'] : [0, 90, 180, 270];
        const columns = part === 'a' ? ['sprites', ...angles] : angles;
        const w = part === 'a' ? 326 : 480, perSheet = part === 'a' ? 7 : 5, h = part === 'a' ? 250 : 350;
        for (let page = 0; page*perSheet < floors.length; page++) {
            const rows = floors.slice(page*perSheet, (page+1)*perSheet);
            const out = sheet(columns.length*(w+4), 24+rows.length*(h+22));
            out.text(`${pack.set.title} ${id} · map ${key} · ${label} · ${look} · ${mode} · tiles ${area.join(',')}`, 6, 17, 14);
            rows.forEach((level, r) => columns.forEach((angle, i) => {
                const x = i*(w+4), y = 24+r*(h+22);
                const view = {w, h, box: area, level, mode, ...(angle === 'top' ? top : tilted(angle))};
                if (angle === 'sprites') Object.assign(view, tilted(45), {mode: 'classic'});
                out.cell(view, x, y+18);
                out.text(`floor ${level} · ${typeof angle === 'number' ? angle+'°' : angle}`, x+4, y+13);
            }));
            saved.push(await out.save(`maps/${id}/${key}${label === 'whole' ? '' : '-'+label}-${part}${page || ''}${mode === 'mesh' ? '-mesh' : ''}.jpg`));
        }
    }
    return {saved, checks};
}

// A few tiles on their own, packed the way scene() packs them. A cell is
// [x, y, z, record], in drawing order.
function few(size, cells) {
    const classic = [], instances = [], batches = cells.flatMap(([x, y, z, record], i) => {
        const [sprite, shape, transparent] = pack.parts[record], kind = record >> 8;
        const mesh = pack.meshes[shape];
        const own = sprite*8+transparent*4+kind;
        classic.push(x, y, z, own);
        instances.push(x, y, z, mesh.texture ? mesh.texture.sprite*8+kind : mesh.field ? own | 4 : own);
        return [mesh, ...mesh.collar === undefined ? [] : [pack.meshes[mesh.collar]]].map(m => ({z, ...m, offset: 8*i, copies: 1}));
    });
    return {size, batches, classic: new Uint16Array(classic), instances: new Uint16Array(instances)};
}
const boxOf = ([w, h, level]) => ({box: [0, 0, w, h], level});

// Shows one tile and returns where it stands. In the enhanced look a tile of a
// larger object draws its part of the model only among the object's other
// tiles, so they stand around it, out of sight.
function showTile(record) {
    const [, , , tag] = pack.parts[record], alone = few([1, 1, 1], [[0, 0, 0, record]]);
    if (props && record >> 8 === 3 && !placements(pack.set.id, alone).length) for (const {tiles, span} of objects) {
        const mine = tiles.findIndex(t => t.tags.includes(tag));
        if (mine < 0) continue;
        const cells = tiles.map(({origin, tags}, i) => [...origin, i === mine ? record :
            Number(Object.keys(pack.parts).find(r => r >> 8 === 3 && tags.includes(pack.parts[r][3])) ?? NaN)]);
        if (cells.some(([, , , r], i) => Number.isNaN(r) && !tiles[i].optional)) continue;
        const there = cells.filter(([, , , r]) => !Number.isNaN(r)), slot = there.indexOf(cells[mine]);
        const full = few(span, there), found = placements(pack.set.id, full).find(p => p.tiles.some(t => t.slot === slot));
        if (!found) continue;
        const shown = dress(full);
        for (const list of [shown.classic, shown.instances]) for (let i = 0; i < there.length; i++) if (i !== slot) list[4*i+2] = 60000;
        show(shown);
        const [x, y, z] = tiles[mine].origin;
        return {model: found.model, box: [x, y, x+1, y+1], level: z+1, solo: true};
    }
    show(dress(alone));
    return {model: props ? placements(pack.set.id, alone)[0]?.model : undefined, ...boxOf(map.size)};
}

// Every distinct tile model beside its sprite, from all eight directions.
export async function captureTiles(id, tiles, page) {
    await open(id);
    const saved = [], checks = [], size = 92, high = 100, across = 2;
    const columns = ['sprite', ...TURNS, 'top'], wide = columns.length*(size+2)+14;
    const out = sheet(wide*across, 22+Math.ceil(tiles.length/across)*(high+15));
    out.text(`${pack.set.title} ${id} · tiles, page ${page} · ${look} · sprite, then 3D from 0° to 315° in 45° steps, then top`, 6, 16, 14);
    tiles.forEach(({record, tag, count, sets}, n) => {
        const {model, ...place} = showTile(record);
        const x = (n%across)*wide, y = 22+Math.floor(n/across)*(high+15);
        const base = {w: size, h: high, ...place};
        const sprites = read({...base, yaw: 45*DEG, pitch: PITCH, mode: 'classic'}).slice();
        const result = measure({...base, yaw: 45*DEG, pitch: PITCH}, sprites);
        checks.push({id, tag, record, count, sets, model, flat: !pack.meshes[pack.parts[record][1]].count, ...result});
        out.text(`${tag}  ×${count}${checks.at(-1).flat ? '  flat' : ''}`, x+3, y+11, 11);
        columns.forEach((angle, i) => {
            const view = {...base, yaw: (angle === 'top' ? 90 : angle === 'sprite' ? 45 : angle)*DEG, pitch: angle === 'top' ? 90*DEG : PITCH};
            if (angle === 'sprite') view.mode = 'classic';
            out.cell(view, x+i*(size+2), y+14);
        });
    });
    saved.push(await out.save(`tiles/${id}/${String(page).padStart(2, '0')}.jpg`));
    return {saved, checks};
}

// Every library model beside the sprites it stands for, from the four corners.
export async function captureModels(id, entries, page, {size=110, across=4, name=`models/${id}/${String(page).padStart(2, '0')}.jpg`}={}) {
    await open(id);
    const checks = [], angles = [45, 135, 225, 315];
    const wide = (angles.length+1)*(size+2)+12, high = size+16;
    const out = sheet(wide*across, 22+Math.ceil(entries.length/across)*high);
    out.text(`${pack.set.title} ${id} · library models, page ${page} · ${look} · sprites, then 3D from 45°, 135°, 225° and 315°`, 6, 16, 14);
    entries.forEach(({model, tags, span, cells, count}, n) => {
        show(dress(few(span, cells)));
        const x = (n%across)*wide, y = 22+Math.floor(n/across)*high;
        const base = {w: size, h: size, ...boxOf(span), pitch: PITCH};
        const sprites = read({...base, yaw: 45*DEG, mode: 'classic'}).slice();
        // A model that fits its sprites better after a turn may face the wrong way.
        const [front, ...turned] = angles.map(angle => measure({...base, yaw: angle*DEG}, sprites)), off = m => m.missing+m.extra+m.colour;
        const better = turned.map((m, i) => ({turn: angles[i+1]-45, gain: +(off(front)-off(m)).toFixed(1)})).sort((a, b) => b.gain-a.gain)[0];
        checks.push({id, model, tags, count, page, n: n+1, ...front, ...(better.gain > 0 && {better})});
        const label = `${n+1} ${tags[0]}${tags.length > 1 ? `+${tags.length-1}` : ''} ${model}`;
        out.text(label.slice(0, 82), x+3, y+11, 11);
        ['sprite', ...angles].forEach((angle, i) => out.cell({...base, yaw: (angle === 'sprite' ? 45 : angle)*DEG,
            ...(angle === 'sprite' && {mode: 'classic'})}, x+i*(size+2), y+14));
    });
    return {saved: [await out.save(name)], checks};
}

// Close-up for a reviewer. With a pixel, name the tile drawn there.
export async function closeUp(id, key, {floor, yaw=45, pitch=30, at, span=8, mode='model', solo=false, lit=0, width=1200, height=850, pick, name}) {
    await open(id);
    const full = dress(scene(pack, key));
    show(full);
    const level = floor ?? floorsOf(map).at(-1);
    const box = at ? [at[0]-span/2, at[1]-span/2, at[0]+span/2, at[1]+span/2] : [0, 0, map.size[0], map.size[1]];
    const view = {w: width, h: height, box, level, mode, solo, relit: lit ? climate(id) : undefined, yaw: yaw*DEG, pitch: pitch*DEG};
    const out = sheet(width, height);
    out.cell(view, 0, 0);
    const result = {look, file: await out.save(name)};
    if (pick) {
        const [px, py] = pick, i = 4*(Math.round(py*RATIO)*Math.round(width*RATIO)+Math.round(px*RATIO));
        const colour = () => [...read(view).slice(i, i+4)];
        // Sprites are listed in drawing order, 3D parts by model.
        const flat = mode === 'classic', parts = flat ? full.classic : full.instances;
        const cells = Array.from({length: parts.length/4}, (_, j) => 4*j);
        const before = colour();
        const draw = keep => {
            const some = parts.slice();
            for (const j of cells) if (!keep(j)) some[j+2] = 60000;
            show({...full, [flat ? 'classic' : 'instances']: some});
            return colour();
        };
        // Halve the map until every tile that covers the pixel by itself is
        // known. Drawn together, away from other tiles' shadows, they show the
        // colour of the front one. Similar tiles stacked under each other are
        // told apart by distance to the camera.
        const covers = some => {
            const keep = new Set(some), [r, g, b, a] = draw(j => keep.has(j));
            return a > 8 && [r, g, b];
        };
        const found = [], search = some => {
            const seen = some.length > 0 && covers(some);
            if (!seen) return;
            if (some.length === 1) found.push({at: some[0], own: seen});
            else for (const half of [some.slice(0, some.length >> 1), some.slice(some.length >> 1)]) search(half);
        };
        search(cells.filter(j => parts[j+2] < level));
        const near = ({at}) => {
            const [x, y, z] = parts.subarray(at, at+3);
            if (flat) return at;
            return 24*(x*Math.cos(view.yaw)+y*Math.sin(view.yaw))*Math.cos(view.pitch)+20*z*Math.sin(view.pitch);
        };
        const together = covers(found.map(f => f.at)) || [];
        for (const f of found) f.off = Math.max(...f.own.map((v, k) => Math.abs(v-together[k])));
        const best = Math.min(...found.map(f => f.off));
        const front = found.filter(f => f.off <= best+3).sort((a, b) => near(b)-near(a))[0];
        const names = new Map(Object.entries(pack.parts).map(([r, p]) => [p[0]*4+(r >> 8), p[3]]));
        if (!front) result.pick = null;
        else {
            const [x, y, z, drawn] = parts.subarray(front.at, front.at+4);
            // Some shapes borrow a picture that no tile has. The sprite there names the tile.
            const twin = names.has((drawn >> 3)*4+(drawn & 3)) ? undefined : cells.find(j => [x, y, z].every((v, k) => full.classic[j+k] === v) && (full.classic[j+3] & 3) === (drawn & 3));
            const value = twin === undefined ? drawn : full.classic[twin+3];
            result.pick = {tile: [x, y, z+1], tag: names.get((value >> 3)*4+(value & 3)) ?? `sprite ${value >> 3}`, layer: 'GLRF'[value & 3],
                model: props && !flat ? placements(id, full).find(p => p.tiles.some(t => t.slot === front.at/4))?.model : undefined};
        }
        result.colour = before;
    }
    return result;
}

// The viewer's own lighting for this kind of building, without weather.
function climate(id) {
    const n = Number(id.slice(0, 2));
    return n === 37 ? 'base' : n >= 39 && n <= 48 ? 'alien' : n >= 51 ? 'ufo' : n === 11 || n === 28 ? 'city' : 'interior';
}
export async function captureLit(id, key, box, label) {
    await open(id);
    show(dress(scene(pack, key)));
    const floors = floorsOf(map).slice(0, 5);
    const w = 480, h = 330, out = sheet(4*(w+4), 24+floors.length*(h+22));
    out.text(`${pack.set.title} ${id} · map ${key} · ${label} · ${look} · relit (${climate(id)})`, 6, 17, 14);
    floors.forEach((level, r) => [45, 135, 225, 315].forEach((turn, i) => {
        const x = i*(w+4), y = 24+r*(h+22);
        out.cell({w, h, box: box ?? [0, 0, map.size[0], map.size[1]], level, yaw: turn*DEG, pitch: PITCH, relit: climate(id)}, x, y+18);
        out.text(`floor ${level} · ${turn}°`, x+4, y+13);
    }));
    return {saved: [await out.save(`lit/${id}/${key}${label === 'whole' ? '' : '-'+label}.jpg`)], checks: []};
}

// What is on show at a readable size: painted above, unpainted below.
function portrait(title, place) {
    const w = 300, h = 300, out = sheet(5*(w+4), 4*(h+20));
    ['sprite', ...TURNS, 'top'].forEach((angle, i) => ['model', 'mesh'].forEach((mode, row) => {
        const x = (i%5)*(w+4), y = (Math.floor(i/5)+2*row)*(h+20);
        const view = {w, h, ...place, mode: angle === 'sprite' ? 'classic' : mode,
            yaw: (angle === 'top' ? 90 : angle === 'sprite' ? 45 : angle)*DEG, pitch: angle === 'top' ? 90*DEG : PITCH};
        out.cell(view, x, y+18);
        out.text(`${title} ${angle === 'sprite' ? '' : mode} ${typeof angle === 'number' ? angle+'°' : angle}`.slice(-46), x+4, y+13, 11);
    }));
    return out;
}

// A library model with all the tiles it stands for. See modelled() in plan.mjs.
export async function model(id, {model, tags, span, cells}, name) {
    await open(id);
    show(dress(few(span, cells)));
    return {look, file: await portrait(tags[0], boxOf(span)).save(name), model, tags};
}

// One tile model.
// Some names cover several sprites: the most used one is shown, the others
// are listed, and TAG@RECORD opens one of them.
export async function tile(id, wanted, name) {
    await open(id);
    const [tag, chosen] = wanted.split('@'), uses = new Map();
    for (const r of Object.keys(pack.parts)) if (pack.parts[r][3] === tag) uses.set(Number(r), 0);
    if (!uses.size) throw Error(`${id} has no tile ${tag}`);
    for (const {records} of Object.values(pack.sectors)) for (const c of records) {
        const r = c & 1023;
        if (uses.has(r)) uses.set(r, uses.get(r)+1);
    }
    const variants = [...uses].sort((a, b) => b[1]-a[1]).map(([r]) => r);
    const record = chosen ? Number(chosen) : variants[0];
    if (!uses.has(record)) throw Error(`${tag} has no record ${chosen}; try ${variants.join(', ')}`);
    const {model, ...place} = showTile(record), out = portrait(tag, place);
    // Up to three places to see it with its neighbours.
    const places = [];
    for (const [map, {records, size: [w, h]}] of Object.entries(pack.sectors)) {
        const cell = map.startsWith('cap') ? undefined : records.find(c => (c & 1023) === record);
        if (cell === undefined || places.length === 3) continue;
        const i = cell >>> 10;
        places.push({map, at: [i%w, Math.floor(i/w)%h], floor: Math.floor(i/(w*h))+1});
    }
    return {look, file: await out.save(name), model, record, variants, places};
}

// Faults side by side on a real map: sprites, 3D from the same angle, 3D
// from behind, and unpainted. Each row centres on the first place in use.
export async function evidence(rows, name) {
    const w = 470, h = 330, out = sheet(4*(w+4), rows.length*(h+24));
    for (const [n, {label, id, tag}] of rows.entries()) {
        await open(id);
        const wanted = new Set(Object.keys(pack.parts).filter(r => pack.parts[r][3] === tag).map(Number));
        let place;
        for (const [key, {records, size: [sw, sh]}] of Object.entries(pack.sectors)) {
            const cell = key.startsWith('cap') ? undefined : records.find(c => wanted.has(c & 1023));
            if (cell === undefined) continue;
            const i = cell >>> 10;
            place = {key, x: i%sw+.5, y: Math.floor(i/sw)%sh+.5, level: Math.floor(i/(sw*sh))+1};
            break;
        }
        const y = n*(h+24);
        if (!place) { out.text(`${label} · ${tag} is not placed in ${id}`, 6, y+16, 14); continue; }
        show(dress(scene(pack, place.key)));
        const span = 2.6, box = [place.x-span, place.y-span, place.x+span, place.y+span];
        out.text(`${label} · ${id} ${tag} · map ${place.key} floor ${place.level} at ${Math.floor(place.x)},${Math.floor(place.y)} · ${look} · sprites, 3D 45°, 3D 225°, mesh 45°`, 6, y+16, 14);
        [['classic', 45], ['model', 45], ['model', 225], ['mesh', 45]].forEach(([mode, turn], i) =>
            out.cell({w, h, box, level: place.level, mode, yaw: turn*DEG, pitch: PITCH}, i*(w+4), y+22));
    }
    return out.save(name);
}

window.audit = {evidence, tile, captureLit, captureMap, captureModels, captureTiles, closeUp, model};
