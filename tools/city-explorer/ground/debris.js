// Material breakage for the enhanced look. A fight is staged first, by battle.js.
// This reads its finished list of removed parts and replaces their plain boxes
// with what each was made of: boards, rubble over a bed of grit, cloth, bent metal.
// Storeys here are concrete with thin floorboards on top. A blast throws the light
// parts out, but the concrete mostly drops into the hole it leaves.
// Nothing here feeds back: it can't change what breaks, when, or who falls.
import {RISE, random, trace, world} from './battle.js';

const G = 420;
const range = text => text.split(' ').flatMap(r => {
    const [from, to = from] = r.split('-').map(Number);
    return Array.from({length: to-from+1}, (_, i) => from+i);
});

// What each sprite is made of, read from the artwork. `panel` is a plastered wall
// over timber wainscot, `fill` the solid blocks between storeys. Every other part
// of a listed tileset is a `fitting`: furniture, doors and machines.
const materials = Object.fromEntries(Object.entries({
    '02POLICE': {
        wood: '14 17-32 39 50-53 57 62-65',
        slab: '0-5 9-13 33-36 38 41-49 54-56 58-61 66-68',
        carpet: '6-8 37 40',
        wall: '75-77 89-93 106-107 116 121 124 138 146-147 159-165 177-178 187 192-193 195-196 201',
        panel: '94 96-99 102 125-127 135 167-170 174',
        fill: '416-419',
        metal: '74 78-88 120 137 148-158 191 194',
        glass: '108-111 128-130 134 179-182 401 403'
    }
}).map(([set, names]) => [set, new Map(Object.entries(names).flatMap(([name, ids]) => range(ids).map(id => [id, name])))]));

// Pieces wanted per part. A `robot` is any sprite in the `metal` list. They shrink together to stay inside the budget.
const wanted = {wood: 5, slab: 6, carpet: 6, wall: 6, panel: 6, fill: 10, metal: 4, glass: 6, fitting: 5, robot: 7};
const TIMBER = [.56,.41,.26], RUBBLE = [.36,.34,.31], PLASTER = [.55,.53,.47], DUST = [.47,.44,.40], STEEL = [.30,.31,.33], RUST = [.30,.17,.10];
// How much of each a blast throws clear. The rest goes down with the floor.
const thrown = {wood: .3, panel: .35, wall: .3, carpet: .1, slab: .08, fill: .06, metal: .45, glass: .6, fitting: .45, robot: .55};
const masonry = new Set(['slab', 'carpet', 'wall', 'fill']);
const mix = (a, b, k) => a.map((v, i) => v+(b[i]-v)*k);

// Seconds a heap takes to spread once something lands on it.
const SETTLE = .4;

// How many versions of each mesh there are, in the order shapes() lists them.
const pools = {board: 4, block: 4, clad: 3, grit: 2, sliver: 2, bed: 3, end: 3, side: 2, lip: 3, strip: 2, shard: 2, cloth: 2, tube: 3, casing: 3, joint: 2};
const first = {};
Object.entries(pools).reduce((n, [name, count]) => (first[name] = n, n+count), 0);
const pick = (name, rand) => first[name]+Math.floor(rand()*pools[name]);
// How the shader paints each: grit, wood grain, smooth, or shiny metal.
const GRIT = 0, WOOD = 1, SMOOTH = 2, METAL = 3;

// Column i is where the piece's own axis i points, in physical units.
function turned([a, b, c]) {
    const [ca, sa, cb, sb, cc, sc] = [Math.cos(a), Math.sin(a), Math.cos(b), Math.sin(b), Math.cos(c), Math.sin(c)];
    return [[cb*cc, cb*sc, -sb], [sa*sb*cc-ca*sc, sa*sb*sc+ca*cc, sa*cb], [ca*sb*cc+sa*sc, ca*sb*sc-sa*cc, ca*cb]];
}

// Cut a box in two across one axis.
function cut({lo, hi, ...rest}, axis, at) {
    const edge = lo[axis] + (hi[axis]-lo[axis])*at;
    return [{...rest, lo, hi: hi.with(axis, edge)}, {...rest, lo: lo.with(axis, edge), hi}];
}
const spanOf = ({lo, hi}, axis) => (hi[axis]-lo[axis])*(axis===2 ? RISE : 1);
// Keep breaking the largest piece across its longest side.
function crumble(pieces, count, rand) {
    while (pieces.length < count) {
        const size = p => spanOf(p, 0)*spanOf(p, 1)*spanOf(p, 2);
        const at = pieces.reduce((best, p, i) => size(p) > size(pieces[best]) ? i : best, 0), big = pieces[at];
        const axis = [0,1,2].reduce((best, i) => spanOf(big, i) > spanOf(big, best) ? i : best, 0);
        pieces.splice(at, 1, ...cut(big, axis, .27+.46*rand()));
    }
    return pieces;
}

// Cut one part into `count` pieces. Boards and blocks fill the space it stood in.
// `size` is the longest side a piece keeps once it has shattered on the floor.
// `boards` is the paint of a floor that was laid on this part.
function fracture(part, name, count, rand, boards) {
    const at = [part.x*24, part.y*24, part.z*20], face = part.kind===1 ? 0 : part.kind===2 ? 1 : 2;
    const box = (lo, hi, rest) => ({lo: lo.map((v, i) => v+at[i]), hi: hi.map((v, i) => v+at[i]), face, ...rest});
    const whole = part.kind===0 ? [24,24,2] : face===0 ? [3,24,20] : face===1 ? [24,3,20] : [24,24,20];
    const stone = (lo, hi, n, core, most) => crumble([box(lo, hi, {core, shape: 'block', look: GRIT})], n, rand)
        // Most of the mass ends up as small stones. Few large ones survive.
        .map(p => ({...p, size: 2.8+(most-2.8)*rand()**1.6}));
    // Loose bits too small to be worth a piece each travel as one handful.
    const crumbs = (shape, core, radius) => {
        const middle = whole.map(v => v/2), r = radius*(.7+.6*rand());
        return box(middle.map(v => v-.5), middle.map(v => v+.5), {shape, core, look: shape==='sliver' ? WOOD : GRIT, spread: [r, r*(.6+.4*rand()), 1.1+rand()]});
    };
    // Thin things: bars, sheets, scraps and shards, anywhere in the part.
    const thin = (n, shape, look, core, size) => Array.from({length: n}, () => {
        const [l, w, h] = size(), mid = whole.map(v => v*(.2+.6*rand()));
        return box(mid.map((v, i) => v-[l,w,h][i]/2/(i===2 ? RISE : 1)), mid.map((v, i) => v+[l,w,h][i]/2/(i===2 ? RISE : 1)), {shape, look, core, grain: 0});
    });
    if (count < 1) return [];
    if (name==='wood') {
        const solid = Math.max(1, count-1);
        const boards = [0,1,2,3,4,5].sort((a, b) => (a*5+part.id)%6-(b*5+part.id)%6).slice(0, solid).map(i => box([0,i*4+.1,1.5], [24,i*4+3.9,2], {grain: 0, core: TIMBER, shape: 'board', look: WOOD}));
        // Snapped across and split along the grain, never evenly.
        for (let i = 0; i < boards.length; i++) {
            if (rand() < .75) boards[i] = cut(boards[i], 0, .3+.55*rand())[rand() < .5 ? 0 : 1];
            if (rand() < .3) boards[i] = cut(boards[i], 1, .35+.4*rand())[rand() < .5 ? 0 : 1];
        }
        return count > 1 ? [...boards, crumbs('sliver', TIMBER, 7)] : boards;
    }
    if (name==='panel') {
        const along = 1-face, reach = v => face===0 ? [3,24,v] : [24,3,v], low = Math.max(1, Math.floor(count/2));
        const boards = Array.from({length: low}, (_, i) =>
            box([0,0,2+10*i/low].with(face, 2.1), reach(2+10*(i+.75)/low), {grain: along, core: TIMBER, shape: 'board', look: WOOD}));
        for (let i = 0; i < boards.length; i++) if (rand() < .7) boards[i] = cut(boards[i], along, .35+.5*rand())[rand() < .5 ? 0 : 1];
        const rest = count-low;
        return rest < 1 ? boards : [...boards, ...stone([0,0,12], reach(20), Math.max(1, rest-1), PLASTER, 8), ...(rest > 1 ? [crumbs('grit', PLASTER, 6)] : [])];
    }
    if (name==='metal') return thin(count, 'strip', SMOOTH, STEEL, () => rand() < .65 ? [7+13*rand(), .9, .9] : [5+7*rand(), 3+3*rand(), .5]);
    if (name==='glass') return thin(count, 'shard', SMOOTH, [.62,.76,.78], () => [2+5*rand(), 1.5+3*rand(), .3]);
    if (name==='fitting') return thin(count, 'strip', SMOOTH, STEEL, () => [3+8*rand()**1.5, 2+3.5*rand(), .5+.8*rand()]);
    // A robot comes apart at its joints: the body's casing first, then limbs, panels and
    // the collars that held them, over a handful of small bits.
    if (name==='robot') return [
        ['casing', () => [9+3*rand(), 7+2*rand(), 5]], ['tube', () => [10+4*rand(), 2.6, 2.6]], ['strip', () => [7+3*rand(), 5+2*rand(), .5]],
        ['joint', () => [5+rand(), 5+rand(), 1.8]], ['sliver'], ['tube', () => [7+3*rand(), 1.8, 1.8]], ['casing', () => [6+rand(), 5+rand(), 3.5]]
    ].slice(0, count).flatMap(([shape, size]) => size ? thin(1, shape, METAL, STEEL, size) : [{...crumbs(shape, STEEL, 7), look: METAL}]);
    // Carpet tears into limp scraps. The slab below it is ordinary rubble.
    const scraps = name==='carpet' ? thin(Math.min(2, count-1), 'cloth', SMOOTH, [.25,.28,.36], () => [6+6*rand(), 5+4*rand(), 1.6]) : [];
    const left = count-scraps.length, handfuls = left > 3 ? 2 : left > 1 ? 1 : 0, core = name==='wall' ? PLASTER : RUBBLE;
    // Some of the concrete comes down with its floorboards still on.
    const clad = boards ? Math.min(2, Math.floor((left-handfuls)/3)) : 0;
    const faced = crumble(clad ? [box([0,0,16.5], [24,24,20], {core: TIMBER, shape: 'clad', look: WOOD, paint: boards})] : [], clad, rand).map(p => ({...p, size: 8+7*rand()}));
    const blocks = stone([0,0,0], clad ? [24,24,16] : whole, left-handfuls-clad, core, name==='fill' ? 11 : 9).map(p => name==='carpet' ? {...p, paint: RUBBLE} : p);
    // Now and then a length of the steel that ran through the slab.
    const bars = name==='fill' && rand() < .6 ? thin(1, 'strip', SMOOTH, RUST, () => [9+11*rand(), .5, .5]).map(p => ({...p, paint: RUST})) : [];
    if (bars.length) blocks.pop();
    return [...bars, ...faced, ...blocks, ...scraps, ...Array.from({length: handfuls}, () => crumbs('grit', core, name==='fill' ? 9 : 7))];
}

// The average paint on the outer face of a piece, from the part's own sprite.
function paintOf(atlas, sprite, piece, at) {
    const scale = atlas.width/2048, sum = [0,0,0];
    let n = 0;
    for (const i of [.15,.5,.85]) for (const j of [.15,.5,.85]) {
        const p = [0,1,2].map(k => {
            const f = k===piece.face ? 1 : k===(piece.face+1)%3 ? i : j;
            return piece.lo[k]+(piece.hi[k]-piece.lo[k])*f-at[k];
        });
        const x = Math.floor((sprite%32*64+8+Math.min(47, 24+p[0]-p[1]))*scale);
        const y = Math.floor((Math.floor(sprite/32)*80+16+Math.max(0, 40+(p[0]+p[1])/2-2*p[2]))*scale);
        const o = 4*(y*atlas.width+x);
        if (!(atlas.pixels[o+3] > 128)) continue;
        for (let k = 0; k < 3; k++) sum[k] += atlas.pixels[o+k]/255;
        n++;
    }
    return n ? sum.map(v => v/n) : RUBBLE;
}

// `metal` lists the sprites that break into robot parts, with paints for each. They do
// so in every tileset. Where nobody has listed the rest, it keeps its boxes.
export function breakage(map, timeline, {set, atlas, limit = 1024, metal = new Map()}) {
    const known = materials[set], w = world(map), {parts} = w;
    const material = i => metal.has(parts[i].sprite) ? 'robot' : known?.get(parts[i].sprite) ?? 'fitting';
    const removals = known ? timeline.removals : timeline.removals.filter(r => material(r.part)==='robot');
    if (!known && !removals.length) return timeline;
    // Shell casings have no part and stay as they are.
    const ours = new Set(removals.map(r => parts[r.part].id)), plain = timeline.debris.filter(d => !ours.has(d.part));
    const loss = new Map(timeline.removals.map(r => [r.part, r.t]));
    const until = i => loss.get(i) ?? Infinity;
    const seeded = (part, salt) => random(Math.imul(part.id+1, 2654435761)+salt);
    const corner = part => [part.x*24, part.y*24, part.z*20];

    // The highest thing still there when a piece falling from z at time t arrives.
    function support(x, y, z, t) {
        const [cx, cy] = [Math.floor(x/24), Math.floor(y/24)];
        for (let level = Math.min(w.D-1, Math.floor(z/20)); level >= 0; level--) {
            const tops = (w.cell(cx, cy, level) || []).flatMap(i => parts[i].kind===0 ? [[level*20+2, i]]
                : material(i)==='fill' ? [[level*20+20, i]] : []).sort((a, b) => b[0]-a[0]);
            for (const [height, i] of tops)
                if (height <= z+.5 && until(i) > t+Math.sqrt(2*Math.max(0, z-height)/G)) return {height, until: until(i)};
        }
        return {height: 0, until: Infinity};
    }
    // How far a piece gets before a wall that is still standing stops it.
    function reach(from, to) {
        const level = [to[0], to[1], from[2]], hit = trace(w, from, level);
        if (hit.part===null) return to;
        const all = Math.hypot(to[0]-from[0], to[1]-from[1]) || 1;
        const k = Math.max(0, Math.hypot(hit.point[0]-from[0], hit.point[1]-from[1])-3)/all;
        return [from[0]+(to[0]-from[0])*k, from[1]+(to[1]-from[1])*k, to[2]];
    }
    // Rubble piles up. Each spot remembers how deep it ends up, in physical units,
    // and the heap that lifts what lies there as more of the building lands.
    const depth = new Map(), heaps = new Map(), spot = (x, y, height) => `${Math.floor(x/8)},${Math.floor(y/8)},${height}`;

    // Never draw more pieces than the boxes they replace.
    let budget = Math.min(limit, timeline.debris.length-plain.length);
    const pieces = [], add = p => { pieces.push(p); budget--; };

    // Fly, land and lie flat. If the floor below goes later, fall again.
    function tumble(legs, piece, half, from, turn, time, push, rand, fast) {
        const thin = half.indexOf(Math.min(...half));
        for (let n = 0; n < 5 && time < Infinity; n++) {
            const under = support(from[0], from[1], from[2], time);
            const guess = (push[2]+Math.sqrt(push[2]**2+2*G*Math.max(4, from[2]-under.height)))/G;
            let best = null;
            for (let k = 0; k < 4; k++) {
                const aim = reach(from, [from[0]+push[0]*guess+(rand()-.5)*k*9, from[1]+push[1]*guess+(rand()-.5)*k*9, 0]);
                aim[0] = Math.max(1, Math.min(w.W*24-1, aim[0]));
                aim[1] = Math.max(1, Math.min(w.H*24-1, aim[1]));
                const land = support(aim[0], aim[1], from[2], time), deep = depth.get(spot(aim[0], aim[1], land.height)) ?? 0;
                if (!best || deep+land.height*RISE < best.deep+best.land.height*RISE-1) best = {aim, land, deep};
            }
            const {aim, land, deep} = best, pile = Math.min(9, deep), yaw = turn[2]+(rand()-.5)*(fast ? 5 : 2.4);
            let flat = [0, 0, yaw], lift = 0;
            if (!piece.spread) {
                // Long pieces lean across what already lies there.
                const lean = piece.grain===0 && thin===2 ? Math.asin(Math.min(.5, (.6+pile)*rand()/Math.max(1, half[0]))) : 0;
                flat = [(thin===1 ? .5 : 0)*Math.PI+Math.PI*Math.round(rand()*2-1)+(rand()-.5)*.14,
                    thin===0 ? Math.PI/2 : lean*(rand()<.5 ? 1 : -1), yaw];
                // Chunks come to rest on whatever corner finds a gap.
                if (piece.grain===undefined) for (const k of [0,1]) flat[k] += (rand()-.5)*(.5+pile*.14);
                lift = half[thin]*.85+half[0]*Math.sin(lean)*.8;
            }
            const to = [aim[0], aim[1], land.height+(pile+lift)/RISE];
            const rise = Math.max(push[2], Math.sqrt(2*G*Math.max(0, to[2]-from[2]))+1);
            const life = (rise+Math.sqrt(Math.max(0, rise*rise+2*G*(from[2]-to[2]))))/G;
            const here = spot(aim[0], aim[1], land.height);
            legs.push({t: time, life, from, to, turn, spin: flat, heap: heaps.get(here)});
            if (!piece.spread) depth.set(here, deep+half[0]*half[1]*half[2]*8/64*.4);
            if (land.until===Infinity) break;
            from = to;
            turn = flat;
            time = Math.max(time+life, land.until);
            push = [(rand()-.5)*20, (rand()-.5)*20, 0];
        }
        return legs;
    }

    // Broken masonry leaves a heap, as deep as a 0.3 m slab makes when it lies loose.
    const beds = new Map();
    for (const {part: i, t} of removals) if (masonry.has(material(i))) {
        const part = parts[i], x = part.center[0], y = part.center[1], under = support(x, y, part.z*20, t);
        const key = `${part.x},${part.y},${under.height}`, land = t+Math.sqrt(2*Math.max(0, part.center[2]-under.height)/G);
        const bed = beds.get(key) ?? {i, part, x: part.x*24+12, y: part.y*24+12, under, falls: []};
        bed.falls.push([land, material(i)==='fill' ? 1 : .45]);
        beds.set(key, bed);
    }
    for (const {i, part, x, y, under, falls} of beds.values()) {
        if (budget < 1) break;
        falls.sort((a, b) => a[0]-b[0]);
        // When each part lands, and the share of the finished heap it adds.
        let mass = 0;
        const tall = falls.map(([, m]) => Math.min(10, 2.2+4.2*(mass += m))), height = tall.at(-1), t = falls[0][0];
        const piles = falls.map(([when], n) => [when, (tall[n]-(tall[n-1] ?? 0))/height]);
        const rand = seeded(part, 1), at = [x+(rand()-.5)*5, y+(rand()-.5)*5, under.height];
        for (const a of [-8,0,8]) for (const b of [-8,0,8]) {
            const here = spot(x+a, y+b, under.height), deep = height*(a || b ? .5 : .65);
            depth.set(here, deep);
            heaps.set(here, {lift: deep/RISE, piles});
        }
        const spin = [0, 0, rand()*6.3];
        // It sinks out of sight with the floor that carried it.
        add({part: i, material: 'bed', shape: pick('bed', rand), half: [17.5+3*rand(), 17.5+3*rand(), height], order: [0,1,2], flip: [1,1,1], look: GRIT,
            legs: [{t, life: 0, from: at, to: at, turn: spin, spin}], end: under.until, piles, scale: [.05, 1], hot: 0, paint: DUST, core: RUBBLE.map(v => v*.8), seed: rand()*50});
    }
    // A floor that still stands beside a new hole keeps a broken lip.
    for (const {part: i, t} of removals) for (const [axis, sign] of parts[i].kind ? [] : [[0,-1],[0,1],[1,-1],[1,1]]) {
        const part = parts[i], beside = (w.cell(part.x+(axis ? 0 : sign), part.y+(axis ? sign : 0), part.z) || []).find(n => parts[n].kind===0);
        if (budget < 1 || beside===undefined || until(beside) <= t) continue;
        const name = material(beside), timber = name==='wood';
        if (!timber && !masonry.has(name)) continue;
        const rand = seeded(part, 2+axis*2+(sign+1)/2), next = corner(parts[beside]), from = corner(part), turn = [0,0,0];
        const kind = timber ? axis===0 ? 'end' : 'side' : 'lip', deep = {end: 8, side: 6, lip: 6}[kind]*(.75+.5*rand());
        from[axis] += sign < 0 ? 0 : 24;
        from[1-axis] += 12;
        // Just under the surface it hangs from, so the two never fight.
        const thick = (w.cell(parts[beside].x, parts[beside].y, part.z-1) || []).some(n => material(n)==='fill') ? 3.5 : 1;
        from[2] += 1.96-thick;
        const half = axis ? [12, deep, thick*RISE] : [deep, 12, thick*RISE], legs = [{t, life: 0, from, to: from, turn, spin: turn}];
        add({part: i, material: 'lip', shape: pick(kind, rand), half, order: [axis, 1-axis, 2], flip: [-sign, rand()<.5 ? 1 : -1, 1], look: timber ? WOOD : GRIT, legs, end: until(beside),
            scale: [1, 1, t, 1], hot: 0, paint: paintOf(atlas, parts[beside].sprite, {lo: next, hi: next.map((v, k) => v+[24,24,2][k]), face: 2}, next),
            core: timber ? TIMBER : RUBBLE, seed: rand()*50});
    }

    const total = removals.reduce((n, r) => n+wanted[material(r.part)], 0), share = Math.min(1, budget/total);
    let spare = 0;
    for (let start = 0; start < timeline.removals.length;) {
        // Parts lost in the same instant go together, so none blocks another.
        const {t} = timeline.removals[start];
        let next = start;
        while (timeline.removals[next]?.t===t) w.removed.add(timeline.removals[next++].part);
        for (const {part: i, cause} of timeline.removals.slice(start, next)) {
            const name = material(i);
            if (!known && name!=='robot') continue;
            spare += wanted[name]*share;
            const count = Math.floor(spare+1e-9);
            spare -= count;
            if (!count) continue;
            const part = parts[i], rand = seeded(part, 0), origin = corner(part),
                over = name==='fill' ? (w.cell(part.x, part.y, part.z+1) || []).find(n => parts[n].kind===0 && material(n)==='wood') : undefined;
            const boards = over!==undefined && until(over) <= t ? paintOf(atlas, parts[over].sprite, {lo: corner(parts[over]), hi: corner(parts[over]).map((v, k) => v+[24,24,2][k]), face: 2}, corner(parts[over])) : null;
            const cutUp = fracture(part, name, count, rand, boards);
            const lo = [0,1,2].map(k => Math.min(...cutUp.map(p => p.lo[k]))), hi = [0,1,2].map(k => Math.max(...cutUp.map(p => p.hi[k])));
            const middle = mix(lo, hi, .5);
            const blast = cause==='blast' && (timeline.blasts.find(b => b.t===t) ?? timeline.hits.find(h => h.t===t));
            // An unsupported section drops in one piece, tipping a little.
            const under = support(middle[0], middle[1], lo[2], t);
            const drop = blast ? 0 : Math.sqrt(2*Math.max(0, lo[2]-under.height)/G);
            const tip = [(rand()-.5)*.5, (rand()-.5)*.5, 0], tipped = turned(tip);
            for (const piece of cutUp) {
                const cutHalf = piece.spread ?? [0,1,2].map(k => spanOf(piece, k)/2), begin = mix(piece.lo, piece.hi, .5);
                const keep = piece.size ? Math.min(1, piece.size/2/Math.max(...cutHalf)) : 1, half = cutHalf.map(v => v*keep);
                const thin = half.indexOf(Math.min(...half)), legs = [];
                let from = begin, turn = [0,0,0], push;
                if (blast) {
                    const away = begin.map((v, k) => (v-blast.at[k])*(k===2 ? RISE : 1)), far = Math.hypot(...away) || 1;
                    // Only light or small pieces fly. A floor slab is pushed down and gives way;
                    // a wall is pushed over.
                    const heavy = half[0]*half[1]*half[2] > 45, clear = rand() < thrown[name] && !heavy;
                    const speed = clear ? 40+95*rand() : part.kind===1 || part.kind===2 ? 18+30*rand() : 4+14*rand(), stray = clear ? 45 : 14;
                    push = [away[0]/far*speed+(rand()-.5)*stray, away[1]/far*speed+(rand()-.5)*stray, clear ? 30+65*rand() : 0];
                } else {
                    if (drop) {
                        const off = begin.map((v, k) => (v-middle[k])*(k===2 ? RISE : 1));
                        const to = [0,1,2].map(k => middle[k]+tipped.reduce((s, axis, n) => s+axis[k]*off[n], 0)/(k===2 ? RISE : 1));
                        to[2] = Math.max(under.height+half[thin]/RISE, to[2]-(lo[2]-under.height));
                        legs.push({t, life: drop, from, to, turn, spin: tip});
                        from = to;
                        turn = tip;
                    }
                    push = [(begin[0]-middle[0])*(.8+2*rand())+(rand()-.5)*30, (begin[1]-middle[1])*(.8+2*rand())+(rand()-.5)*30, 8+38*rand()];
                }
                tumble(legs, piece, half, from, turn, t+drop, push, rand, blast);
                // Mesh axes: long pieces run along x and lie on z, blocks keep their painted face on z.
                const up = piece.spread || piece.look===METAL || piece.shape==='strip' || piece.shape==='shard' || piece.shape==='cloth' ? 2 : piece.grain===undefined ? piece.face : thin;
                const along = piece.grain ?? (up+1)%3, side = 3-up-along;
                const own = metal.get(part.sprite), shiny = piece.look===METAL;
                const paint = shiny && own?.length ? own[Math.floor((.25+.75*rand())*own.length)] : piece.spread ? shiny ? STEEL : DUST : piece.paint ?? paintOf(atlas, part.sprite, piece, origin);
                add({part: i, material: name, shape: pick(piece.shape, rand), half: cutHalf, order: [along, side, up], flip: [1, (along+1)%3===side ? 1 : -1, 1], legs, look: piece.look,
                    // Handfuls spread out as they land. Sections fall whole, then shatter.
                    scale: piece.spread ? [.2, 1, t+drop, .4] : [1, keep, t+drop, .14],
                    hot: blast ? .3 : 0, paint: mix(paint, DUST, (.08+.22*rand())*(shiny ? .4 : 1)).map(((k) => v => v*k)(shiny ? .95+.2*rand() : .72+.3*rand())), core: piece.core.map(((k) => v => v*k)(.75+.3*rand())), seed: rand()*50});
            }
        }
        start = next;
    }
    return {...timeline, debris: plain, pieces};
}

// How much of a heap has built up at time t, from 0 to 1.
const grown = (piles, t) => piles.reduce((n, [when, share]) => n+share*Math.max(0, Math.min(1, (t-when)/SETTLE)), 0);

// Where every loose piece is at time t. A pure function of t, like sample().
export function loose(pieces, t, cut) {
    const out = [];
    for (const p of pieces) {
        if (t < p.legs[0].t || t >= p.end) continue;
        const leg = p.legs.findLast(l => l.t <= t), age = Math.min(leg.life, t-leg.t), k = leg.life ? age/leg.life : 1;
        const at = mix(leg.from, leg.to, k);
        at[2] += G/2*age*(leg.life-age);
        if (leg.heap) at[2] -= k*leg.heap.lift*(1-grown(leg.heap.piles, t));
        if (at[2] >= cut[1] || at[2] < cut[0]) continue;
        const [small, full, when, over] = p.scale, size = small+(full-small)*(p.piles ? grown(p.piles, t) : Math.max(0, Math.min(1, (t-when)/over)));
        const axes = turned(mix(leg.turn, leg.spin, k));
        const placed = p.order.map((axis, i) => axes[axis].map((v, n) => v*p.half[axis]*(p.piles && i<2 ? 1 : size)*p.flip[i]/(n===2 ? RISE : 1)));
        out.push({shape: p.shape, at, axes: placed, paint: p.paint, core: p.core, look: p.look, seed: p.seed,
            glow: p.hot*Math.max(0, 1-(t-p.legs[0].t)*1.4)});
    }
    return out;
}

// Unit meshes from -1 to 1: position, normal, and how much of the inside shows.
function mesh(build) {
    const out = [];
    build((a, b, c, d, inside) => {
        for (const [p, q, r] of [[a,b,c],[a,c,d]]) {
            const u = q.map((v, i) => v-p[i]), v = r.map((n, i) => n-p[i]);
            const n = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]], l = Math.hypot(...n) || 1;
            for (const s of [p,q,r]) out.push(...s, ...n.map(e => e/l), inside);
        }
    });
    return out;
}
// Torn wood from `root` to near `tip`, across y0 to y1. Neighbouring fibres break at
// about the same place, with a few long splinters, so it never looks like a comb.
function splinters(quad, rand, root, tip, y0, y1, strands) {
    const right = tip > root, face = (a, b, c, d, inside) => right ? quad(a, b, c, d, inside) : quad(d, c, b, a, inside);
    const edges = Array.from({length: strands+1}, (_, i) => i/strands+(i && i<strands ? (rand()-.5)*.9/strands : 0));
    let far = rand();
    for (let i = 0; i < strands; i++) {
        far = Math.max(.04, Math.min(.75, far+(rand()-.5)*.55));
        const out = root+(tip-root)*(rand()<.22 ? .75+.25*rand() : far), a = y0+(y1-y0)*edges[i], b = y0+(y1-y0)*edges[i+1];
        const m = a+(b-a)*(.2+.6*rand()), wide = (b-a)*(.08+.3*rand()), top = .2+.8*rand(), low = Math.max(-1, top-.3-.7*rand());
        face([root,a,1], [out,m-wide,top], [out,m+wide,top], [root,b,1], .35);
        face([root,b,-1], [out,m+wide,low], [out,m-wide,low], [root,a,-1], 1);
        face([root,a,-1], [out,m-wide,low], [out,m-wide,top], [root,a,1], .9);
        face([root,b,1], [out,m+wide,top], [out,m+wide,low], [root,b,-1], .9);
        face([out,m-wide,low], [out,m+wide,low], [out,m+wide,top], [out,m-wide,top], 1);
    }
}
function slats(quad, x0, x1, y0, y1) {
    quad([x0,y0,1], [x1,y0,1], [x1,y1,1], [x0,y1,1], 0);
    quad([x0,y1,-1], [x1,y1,-1], [x1,y0,-1], [x0,y0,-1], .5);
    quad([x0,y0,-1], [x1,y0,-1], [x1,y0,1], [x0,y0,1], .4);
    quad([x1,y1,-1], [x0,y1,-1], [x0,y1,1], [x1,y1,1], .4);
}
const board = seed => mesh(quad => {
    const rand = random(seed), left = -.55-.35*rand(), right = .55+.35*rand();
    slats(quad, left, right, -1, 1);
    splinters(quad, rand, right, 1, -1, 1, 4);
    splinters(quad, rand, left, -1, -1, 1, 4);
});
// Where floorboards snapped: six planks, each ending somewhere else.
// `layered` puts them on the broken concrete they were laid on, marked by inside = 2.
const layered = (build, seed) => mesh(quad => {
    const squash = (at, by) => ([x, y, z]) => [x, y, at+by*z];
    build((a, b, c, d, inside) => quad(...[a, b, c, d].map(squash(.9, .1)), inside), seed);
    slabEdge((a, b, c, d) => quad(...[a, b, c, d].map(squash(-.1, .9)).map(([x, y, z]) => [x*.8, y, z]), 2), seed+1);
});
const boardEnds = (quad, seed) => {
    const rand = random(seed);
    for (let i = 0; i < 6; i++) {
        const y0 = -1+i/3+.01, y1 = y0+.313, root = .02+.72*rand()**1.3;
        slats(quad, -.12, root, y0, y1);
        splinters(quad, rand, root, Math.min(1, root+.1+.3*rand()), y0, y1, 2);
    }
};
// Alongside a board only stretches of the next one hold on, split along the grain.
const boardSide = (quad, seed) => {
    const rand = random(seed);
    for (let y = -1+.15*rand(); y < .85;) {
        const end = Math.min(1, y+.25+.6*rand()), wide = .25+.75*rand(), a = y+.12*rand(), b = end-.16*rand();
        quad([-.1,y,1], [wide,a,.8], [wide*.7,b,.8], [-.1,end,1], .15);
        quad([-.1,y,-1], [wide,a,-.6], [wide,a,.8], [-.1,y,1], 1);
        quad([wide,a,-.6], [wide*.7,b,-.6], [wide*.7,b,.8], [wide,a,.8], 1);
        quad([wide*.7,b,-.6], [-.1,end,-1], [-.1,end,1], [wide*.7,b,.8], 1);
        y = end+.05+.35*rand();
    }
};
// A broken slab edge: jagged on top, and undercut below.
const slabEdge = (quad, seed) => {
    const rand = random(seed), n = 11, line = Array.from({length: n+1}, (_, i) => {
        const x = i===0 || i===n ? .12+.2*rand() : .08+.92*rand()**1.7;
        return {y: -1+2*(i+(i && i<n ? (rand()-.5)*.7 : 0))/n, x, low: x*(.3+.9*rand()), mid: x*(.8+.4*rand())};
    });
    for (let i = 0; i < n; i++) {
        const a = line[i], b = line[i+1];
        quad([-.1,a.y,1], [a.x,a.y,1], [b.x,b.y,1], [-.1,b.y,1], .1);
        quad([a.mid,a.y,.1], [b.mid,b.y,.1], [b.x,b.y,1], [a.x,a.y,1], .9);
        quad([a.low,a.y,-1], [b.low,b.y,-1], [b.mid,b.y,.1], [a.mid,a.y,.1], 1);
    }
};
// Small loose bits lying around a point, denser in the middle.
const handful = (seed, count, long) => mesh(quad => {
    const rand = random(seed);
    for (let i = 0; i < count; i++) {
        const a = rand()*2*Math.PI, r = rand()**.8, x = Math.cos(a)*r, y = Math.sin(a)*r, turn = rand()*Math.PI;
        const l = long ? .1+.3*rand() : .05+.13*rand()**2, wide = long ? .012+.03*rand() : l*(.5+.5*rand()), h = long ? .25+.3*rand() : .3+.7*rand()*l/.18, shade = rand();
        const p = (u, v, z) => [x+(u*Math.cos(turn)*l-v*Math.sin(turn)*wide), y+(u*Math.sin(turn)*l+v*Math.cos(turn)*wide), z];
        const base = [p(-1,-.6,0), p(.7,-1,0), p(1,.5,0), p(-.5,1,0)], top = [p(-.6,-.4,h), p(.5,-.6,h*.8), p(.6,.3,h*.9), p(-.4,.6,h*.7)];
        quad(...top, shade);
        for (let k = 0; k < 4; k++) quad(base[k], base[(k+1)%4], top[(k+1)%4], top[k], shade);
    }
});
// What a broken slab leaves: stones of every size heaped on fines, most of them
// small. Lengths are in units for a heap 19 wide and 7 high.
const heap = seed => mesh(quad => {
    const rand = random(seed), n = 9, lobes = [rand()*6, rand()*6];
    const height = (x, y) => {
        const a = Math.atan2(y, x), edge = .86+.1*Math.sin(3*a+lobes[0])+.06*Math.sin(5*a+lobes[1]);
        return Math.max(0, 1-(Math.hypot(x, y)/edge)**3);
    };
    const grid = Array.from({length: n+1}, (_, i) => Array.from({length: n+1}, (_, j) => {
        const x = 2*(i+(rand()-.5)*.6)/n-1, y = 2*(j+(rand()-.5)*.6)/n-1, h = height(x, y);
        return [x, y, h ? h*(.42+.2*rand()) : -.1];
    }));
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) quad(grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1], 1);
    for (let i = 0; i < 150; i++) {
        const a = rand()*2*Math.PI, d = Math.sqrt(rand())*1.02, x = Math.cos(a)*d, y = Math.sin(a)*d;
        const size = .45+2.7*rand()**3.2, axes = turned([rand()*6.3, rand()*6.3, rand()*6.3]), shape = [size, size*(.55+.4*rand()), size*(.4+.4*rand())];
        const z = height(x, y)*(.42+.4*rand())+size*.35/7, shade = .15+.8*rand();
        const at = [0,1,2,3,4,5,6,7].map(c => {
            const p = [c&1 ? 1 : -1, c&2 ? 1 : -1, c&4 ? 1 : -1].map((v, k) => v*shape[k]*(.62+.38*rand()));
            const q = [0,1,2].map(k => axes[0][k]*p[0]+axes[1][k]*p[1]+axes[2][k]*p[2]);
            return [x+q[0]/19, y+q[1]/19, z+q[2]/7];
        });
        for (const [p, q, u, v] of [[1,3,7,5],[0,4,6,2],[2,6,7,3],[0,1,5,4],[4,5,7,6],[0,2,3,1]]) quad(at[p], at[q], at[u], at[v], shade);
    }
});
// Sheet metal and bars, kinked where they gave way.
const strip = seed => mesh(quad => {
    const rand = random(seed), bends = [[-1,0], [-.45+.3*rand(),.4+rand()*1.6], [.25+.3*rand(),-.2+rand()], [1,rand()*1.8]];
    for (let i = 0; i < 3; i++) {
        const [a, u] = bends[i], [b, v] = bends[i+1];
        quad([a,-1,u+1], [b,-1,v+1], [b,1,v+1], [a,1,u+1], 0);
        quad([a,1,u-1], [b,1,v-1], [b,-1,v-1], [a,-1,u-1], .6);
        quad([a,-1,u-1], [b,-1,v-1], [b,-1,v+1], [a,-1,u+1], .3);
        quad([b,1,v-1], [a,1,u-1], [a,1,u+1], [b,1,v+1], .3);
    }
    quad([1,-1,bends[3][1]-1], [1,1,bends[3][1]-1], [1,1,bends[3][1]+1], [1,-1,bends[3][1]+1], 1);
    quad([-1,1,-1], [-1,-1,-1], [-1,-1,1], [-1,1,1], 1);
});
// A length of a limb, with a collar where it was jointed and a torn end
// that shows the hollow inside.
const tube = seed => mesh(quad => {
    const rand = random(seed), n = 12, bend = .25*(rand()-.5);
    const ring = (x, r, rough = 0) => Array.from({length: n}, (_, i) => {
        const a = (i+.5)/n*2*Math.PI;
        return [x-rough*rand(), Math.cos(a)*r, Math.sin(a)*r+bend*x*x];
    });
    const torn = ring(1, .72, .45), inner = torn.map(([x, y, z]) => [x-.02, y*.78, z*.78]);
    const rings = [ring(-1, .6), ring(-1, 1), ring(-.72, 1), ring(-.72, .72), torn], deep = ring(.1, .5);
    const join = (a, b, inside) => a.forEach((p, i) => quad(p, b[i], b[(i+1)%n], a[(i+1)%n], inside));
    rings.slice(1).forEach((r, k) => join(r, rings[k], k===1 ? .5 : 0));
    join(inner, torn, 1);
    join(deep, inner, 1);
    for (let i = 1; i < n-1; i++) {
        quad(rings[0][0], rings[0][i+1], rings[0][i], rings[0][i], .8);
        quad(deep[0], deep[i], deep[i+1], deep[i+1], 1);
    }
});
// Half of a rounded shell, split along its seam, with a ragged edge.
const casing = seed => mesh(quad => {
    const rand = random(seed), n = 14, m = 6, point = (i, j) => {
        const a = Math.PI*i/n, x = 2*j/m-1, wide = Math.sqrt(1-.6*x*x);
        return [x, Math.cos(a)*wide, 2*Math.sin(a)*wide-1];
    };
    const outer = Array.from({length: n+1}, (_, i) => Array.from({length: m+1}, (_, j) => point(i, j)));
    for (const row of [outer[0], outer[n]]) for (const p of row) p[2] += .5*rand();
    const inner = outer.map(row => row.map(([x, y, z]) => [x*.93, y*.86, (z+1)*.86-1]));
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) {
        quad(outer[i][j], outer[i+1][j], outer[i+1][j+1], outer[i][j+1], 0);
        quad(inner[i][j], inner[i][j+1], inner[i+1][j+1], inner[i+1][j], 1);
    }
    for (let j = 0; j < m; j++) {
        quad(inner[0][j], outer[0][j], outer[0][j+1], inner[0][j+1], .7);
        quad(outer[n][j], inner[n][j], inner[n][j+1], outer[n][j+1], .7);
    }
    for (let i = 0; i < n; i++) {
        quad(outer[i][0], inner[i][0], inner[i+1][0], outer[i+1][0], .7);
        quad(inner[i][m], outer[i][m], outer[i+1][m], inner[i+1][m], .7);
    }
});
// A collar with teeth round it, open in the middle.
const joint = seed => mesh(quad => {
    const n = 16, ring = (r, z, teeth) => Array.from({length: n}, (_, i) => {
        const a = (i+seed)/n*2*Math.PI, far = teeth && i&2 ? r*.8 : r;
        return [Math.cos(a)*far, Math.sin(a)*far, z];
    });
    const [top, low, hole, under] = [ring(1, 1, true), ring(1, -1, true), ring(.45, 1), ring(.45, -1)];
    for (let i = 0; i < n; i++) {
        const j = (i+1)%n;
        quad(low[i], low[j], top[j], top[i], .3);
        quad(top[i], top[j], hole[j], hole[i], 0);
        quad(hole[i], hole[j], under[j], under[i], 1);
        quad(under[i], under[j], low[j], low[i], .5);
    }
});
const shard = seed => mesh(quad => {
    const rand = random(seed), p = [[-1,-.7+.5*rand()], [.2+.6*rand(),-1], [1,.1+.5*rand()], [-.4+.4*rand(),1]];
    quad(...p.map(([x, y]) => [x,y,1]), 0);
    quad(...[...p].reverse().map(([x, y]) => [x,y,-1]), .2);
    for (let i = 0; i < 4; i++) { const a = p[i], b = p[(i+1)%4]; quad([...a,-1], [...b,-1], [...b,1], [...a,1], .8); }
});
// A limp scrap that follows the bumps below it, with a torn outline.
const cloth = seed => mesh(quad => {
    const rand = random(seed), n = 5, grid = Array.from({length: n+1}, (_, i) => Array.from({length: n+1}, (_, j) => {
        const pull = i===0 || j===0 || i===n || j===n ? .72+.28*rand() : 1, x = (2*i/n-1)*pull, y = (2*j/n-1)*pull;
        return [x, y, -.6+.9*Math.sin(x*2.3+seed)*Math.sin(y*2.9+seed*2)+.5*rand()];
    }));
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) quad(grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1], 0);
});
// A block with two dressed faces, on z, and broken sides. Few, large facets keep
// it angular: rounder shapes read as pebbles.
const rock = (quad, seed) => {
    const rand = random(seed), n = 7, ring = [], heights = [-1, -.15+.4*rand(), 1];
    // Walk the outline of a square, pulling some points in to break it.
    for (let i = 0; i < n; i++) {
        const a = (i+.15+.7*rand())/n*2*Math.PI, square = 1/Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a)));
        ring.push([Math.cos(a)*square, Math.sin(a)*square]);
    }
    const level = heights.map((z, k) => ring.map(([x, y]) => {
        const pull = k===1 ? 1-.1*rand() : .74+.26*rand();
        return [x*pull, y*pull, k===1 ? z+(rand()-.5)*.5 : z*(1-.22*rand()*rand())];
    }));
    for (let i = 0; i < n; i++) {
        const j = (i+1)%n;
        for (const k of [0,1]) quad(level[k][i], level[k][j], level[k+1][j], level[k+1][i], 1);
        quad([0,0,1], level[2][i], level[2][j], [0,0,1], 0);
        quad([0,0,-1], level[0][j], level[0][i], [0,0,-1], .4);
    }
};
const block = seed => mesh(quad => rock(quad, seed));
// The same, with a few boards on top that end at different places.
const clad = seed => mesh(quad => {
    const rand = random(seed);
    rock((a, b, c, d) => quad(...[a, b, c, d].map(([x, y, z]) => [x, y, z*.84-.16]), 2), seed);
    for (let i = 0; i < 4; i++) {
        const y0 = -.86+i*.43+.015, y1 = y0+.4, x0 = -.45-.35*rand(), x1 = .45+.35*rand();
        const lift = (a, b, c, d, inside) => quad(...[a, b, c, d].map(([x, y, z]) => [x, y, .84+.16*z]), inside);
        slats(lift, x0, x1, y0, y1);
        splinters(lift, rand, x1, Math.min(1.15, x1+.4), y0, y1, 3);
        splinters(lift, rand, x0, Math.max(-1.15, x0-.4), y0, y1, 3);
    }
});
const builders = {board, block, clad, grit: seed => handful(seed, 15, false), sliver: seed => handful(seed, 11, true), bed: heap,
    end: seed => layered(boardEnds, seed), side: seed => layered(boardSide, seed), lip: seed => mesh(quad => slabEdge(quad, seed)), strip, shard, cloth, tube, casing, joint};
export const shapes = () => Object.entries(pools).flatMap(([name, count]) => Array.from({length: count}, (_, i) => builders[name](5+i*18)));
