// Material breakage for the enhanced look. A fight is staged first, by battle.js.
// This reads its finished list of removed parts and replaces their plain boxes
// with what each was made of: boards, rubble over a bed of grit, cloth, bent metal.
// Storeys here are concrete with thin floorboards on top. A blast throws the light
// parts out, but the concrete mostly drops into the hole it leaves.
// Nothing here feeds back: it can't change what breaks, when, or who falls.
import {RISE, random, trace, world} from './battle.js';
import {names} from '../materials/index.js';
import {packed} from './packed.js';
import {breaksOf, unpack} from './props.js';
import {heapsOf} from './remains.js';
import {surfaces} from './surfaces.js';

const G = 420;
const range = text => text.split(' ').flatMap(r => {
    const [from, to = from] = r.split('-').map(Number);
    return Array.from({length: to-from+1}, (_, i) => from+i);
});

// What each sprite of the Police Station is made of, read from the full-size artwork:
// the reduced atlas hides the holes in a grating. Boards run along x, or along y where
// `streaked`. `panel` is plaster over timber wainscot, `rail` a plastered wall with one
// wooden rail, `fill` the steel frame between storeys, which breaks as the concrete
// round it. Every other part there is a `fitting`: furniture, doors and machines.
const materials = Object.fromEntries(Object.entries({
    '02POLICE': {
        wood: '14 39 50-53 57 62-65',
        streaked: '17-32',
        slab: '0-5 9-12 33-36 38 41-49 54-56 58-61 66-68',
        carpet: '40',
        wall: '75-77 89-93 99 106-107 110-111 116 121 124 130 134 138 146-147 159-165 177-178 181-182 187 192-193 195-196 201',
        panel: '94 96-98 126 167-170',
        rail: '102 125 127 135 174',
        fill: '416-419',
        metal: '6-8 13 37 74 78-88 120 137 148-158 191 194',
        glass: '108-109 128-129 179-180 401 403'
    }
}).map(([set, names]) => [set, new Map(Object.entries(names).flatMap(([name, ids]) => range(ids).map(id => [id, name])))]));

// How each material of ../materials breaks as a floor, a wall and a prop. What is
// not listed breaks as concrete under its paint, or as a fitting where it is a prop.
const breaking = {
    wood: ['wood', 'planks', 'timber'], crosswood: ['streaked', 'planks', 'timber'],
    steel: ['metal', 'metal', 'frame'], chrome: ['metal', 'metal', 'frame'], gold: ['metal', 'metal', 'frame'],
    glass: ['glass', 'glass', 'glass'], fabric: ['carpet', 'drape', 'drape'], leather: ['carpet', 'drape', 'drape'],
    stone: ['slab', 'wall', 'block'], marble: ['slab', 'wall', 'block'], glaze: ['slab', 'wall', 'block'],
    foliage: ['turf', 'leaf', 'leaf'], leaf: ['turf', 'leaf', 'leaf'],
    tissue: ['flesh', 'flesh', 'flesh'], flesh: ['flesh', 'flesh', 'flesh'], fungus: ['flesh', 'flesh', 'flesh'],
    chitin: ['shell', 'shell', 'shell'], bone: ['shell', 'shell', 'shell'], crystal: ['shell', 'shell', 'shell']
};
// The buildings of the Alien Dimension grew. So did what stands in them.
const alien = set => set >= '39' && set < '49';
// The same for every sprite of a tileset, from the list that lights it.
function broken(set) {
    if (materials[set]) return materials[set];
    return materials[set] = new Map([...breaksOf(set), ...unpack(packed[set.slice(0,2)] ?? '').map(([sprite, tag]) => {
        const {main, blocks} = surfaces.get(tag) ?? {main: 0, blocks: new Map()}, form = 'GLRF'.indexOf(tag[2]);
        // Panelling with plaster above it. See ../materials/wood.js.
        const plastered = [...blocks.values()].includes(names.indexOf('paint'));
        const how = breaking[names[main]]?.[[0,1,1,2][form]] ?? ['slab', 'wall', 'wall', 'fitting'][form];
        return [sprite, how==='planks' && plastered ? 'panel' : how];
    })]);
}

// Pieces wanted per part. A `robot` is any sprite in the `metal` list. They shrink together to stay inside the budget.
const wanted = {wood: 5, streaked: 5, slab: 6, carpet: 6, wall: 6, panel: 6, rail: 6, fill: 10, metal: 4, glass: 6, fitting: 5, robot: 7,
    planks: 6, timber: 5, frame: 5, drape: 4, block: 6, turf: 5, leaf: 5, flesh: 5, shell: 6};
// Paint for faces that have none of their own.
const RUBBLE = [.36,.34,.31], DUST = [.47,.44,.40], RUST = [.30,.17,.10], STEEL = [.30,.31,.33], PANE = [.72,.86,.88];
// How much of each a blast throws clear. The rest goes down with the floor.
const thrown = {wood: .3, streaked: .3, panel: .35, rail: .3, wall: .3, carpet: .1, slab: .08, fill: .06, metal: .45, glass: .6, fitting: .45, robot: .55,
    planks: .35, timber: .4, frame: .4, drape: .4, block: .15, turf: .2, leaf: .6, flesh: .3, shell: .4};
const timber = new Set(['wood', 'streaked']), masonry = new Set(['slab', 'carpet', 'wall', 'rail', 'fill']);
// How much each mirrors the lamps.
const shiny = {robot: 1, glass: 1, flesh: .5, shell: .4, frame: .4};
// What is the same all through. It holds no dust, and leaves handfuls of itself.
const living = new Set(['leaf', 'flesh', 'shell', 'drape']);
// Where the rail on a wall starts and ends.
const RAIL = [11.2, 14.25];
const mix = (a, b, k) => a.map((v, i) => v+(b[i]-v)*k);

// Seconds a heap takes to spread once something lands on it.
const SETTLE = .4;

// How many versions of each piece ../models/glb/debris.glb holds, named kind_n.
export const versions = {board: 4, block: 4, plaster: 4, clad: 3, grit: 2, crumb: 2, sliver: 2, bed: 3, end: 3, side: 2, lip: 3, strip: 2, rod: 2, shard: 2, cloth: 2, tube: 3, casing: 3, joint: 2, scrap: 2};
// Those that run along x and lie on z.
const lying = new Set(['strip', 'rod', 'shard', 'cloth', 'tube', 'casing', 'joint']);
const pick = (name, rand) => `${name}_${Math.floor(rand()*versions[name])}`;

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
    const stone = (lo, hi, n, shape, most) => crumble([box(lo, hi, {shape})], n, rand)
        // Most of the mass ends up as small stones. Few large ones survive.
        .map(p => ({...p, size: 2.8+(most-2.8)*rand()**1.6}));
    // Loose bits too small to be worth a piece each travel as one handful.
    const crumbs = (shape, radius) => {
        const middle = whole.map(v => v/2), r = radius*(.7+.6*rand());
        return box(middle.map(v => v-.5), middle.map(v => v+.5), {shape, spread: [r, r*(.6+.4*rand()), 1.1+rand()]});
    };
    // Thin things: bars, sheets, scraps and shards, anywhere in the part.
    const thin = (n, shape, size) => Array.from({length: n}, () => {
        const [l, w, h] = size(), mid = whole.map(v => v*(.2+.6*rand()));
        return box(mid.map((v, i) => v-[l,w,h][i]/2/(i===2 ? RISE : 1)), mid.map((v, i) => v+[l,w,h][i]/2/(i===2 ? RISE : 1)), {shape, grain: 0});
    });
    if (count < 1) return [];
    if (timber.has(name)) {
        const solid = Math.max(1, count-1), grain = name==='wood' ? 0 : 1, across = 1-grain;
        // Three planks to a tile, as painted. Most split along the grain, never evenly.
        const planks = [0,1,2].sort((a, b) => (a*2+part.id)%3-(b*2+part.id)%3).map(i =>
            box([0,0,1.5].with(across, i*8+.1), [24,24,2].with(across, i*8+7.9), {grain, shape: 'board'}));
        const boards = [];
        for (let i = 0; i < 3 && boards.length < solid; i++)
            boards.push(...(rand() < .75 ? cut(planks[i], across, .35+.3*rand()) : [planks[i]]).slice(0, solid-boards.length));
        for (let i = 0; i < boards.length; i++) if (rand() < .75) boards[i] = cut(boards[i], grain, .3+.55*rand())[rand() < .5 ? 0 : 1];
        return count > 1 ? [...boards, crumbs('sliver', 7)] : boards;
    }
    if (name==='panel' || name==='rail') {
        const along = 1-face, reach = v => face===0 ? [3,24,v] : [24,3,v];
        const low = name==='rail' ? 1 : Math.max(1, Math.floor(count/2)), from = name==='rail' ? RAIL[0] : 2, high = RAIL[1]-from;
        const boards = Array.from({length: low}, (_, i) =>
            box([0,0,from+high*i/low].with(face, 2.1), reach(from+high*(i+.75)/low), {grain: along, shape: 'board'}));
        for (let i = 0; i < boards.length; i++) if (rand() < .7) boards[i] = cut(boards[i], along, .35+.5*rand())[rand() < .5 ? 0 : 1];
        const rest = count-low, loose = rest > 1 ? 1 : 0, below = name==='rail' ? Math.floor((rest-loose)*2/3) : 0;
        return [...boards, ...(below ? stone([0,0,0], reach(RAIL[0]), below, 'plaster', 8) : []),
            ...(rest-loose-below > 0 ? stone([0,0,RAIL[1]], reach(20), rest-loose-below, 'plaster', 8) : []), ...(loose ? [crumbs('crumb', 6)] : [])];
    }
    // A grating or plate floor buckles into sheets, with a few bars torn loose.
    if (name==='metal' && part.kind===0) return thin(count, 'strip', () => rand() < .3 ? [8+12*rand(), .9, .9] : [8+8*rand(), 5+5*rand(), .5]);
    if (name==='metal') return thin(count, 'strip', () => rand() < .65 ? [7+13*rand(), .9, .9] : [5+7*rand(), 3+3*rand(), .5]);
    if (name==='planks') {
        // Upright boards, most of them snapped once.
        const along = 1-face, solid = Math.max(1, count-1);
        const boards = Array.from({length: solid}, (_, i) => box([0,0,0].with(along, 24*i/solid+.2), whole.with(along, 24*(i+1)/solid-.2), {grain: 2, shape: 'board'}));
        for (let i = 0; i < solid; i++) if (rand() < .8) boards[i] = cut(boards[i], 2, .3+.5*rand())[rand() < .5 ? 0 : 1];
        return count > 1 ? [...boards, crumbs('sliver', 6)] : boards;
    }
    if (name==='timber') return [...thin(Math.max(1, count-1), 'board', () => [6+11*rand(), 1.8+2.6*rand(), .9]), ...(count > 1 ? [crumbs('sliver', 6)] : [])];
    if (name==='frame') return thin(count, 'strip', () => rand() < .4 ? [7+11*rand(), 1, 1] : [5+6*rand(), 3+4*rand(), .6])
        .map((p, i) => i%3===1 ? {...p, shape: 'tube'} : p);
    if (name==='drape') return thin(count, 'cloth', () => [5+7*rand(), 4+5*rand(), 1.4]);
    // Leaves and twigs. A cut hedge falls as handfuls.
    if (name==='leaf') return [...thin(Math.ceil(count/2), 'cloth', () => [2.5+3.5*rand(), 2+2.5*rand(), 1]), ...Array.from({length: Math.floor(count/2)}, () => crumbs('sliver', 6))];
    // Tissue tears into limp slabs, shell and bone into thick shards.
    if (name==='flesh') return thin(count, 'cloth', () => [6+7*rand(), 5+5*rand(), 2.6+1.6*rand()]);
    if (name==='shell') return [...stone([0,0,0], whole, Math.max(1, count-1), 'plaster', 9), ...(count > 1 ? [crumbs('crumb', 6)] : [])];
    if (name==='block') return [...stone([4,4,0], [20,20,16], Math.max(1, count-1), 'block', 9), ...(count > 1 ? [crumbs('grit', 7)] : [])];
    if (name==='glass') return thin(count, 'shard', () => [4+8*rand(), 3+6*rand(), .3]);
    if (name==='fitting') return thin(count, 'strip', () => [3+8*rand()**1.5, 2+3.5*rand(), .5+.8*rand()]);
    // A robot comes apart at its joints: the body's casing first, then limbs, panels and
    // the collars that held them, over a handful of small bits.
    if (name==='robot') return [
        ['casing', () => [9+3*rand(), 7+2*rand(), 5]], ['tube', () => [10+4*rand(), 2.6, 2.6]], ['strip', () => [7+3*rand(), 5+2*rand(), .5]],
        ['joint', () => [5+rand(), 5+rand(), 1.8]], ['scrap'], ['tube', () => [7+3*rand(), 1.8, 1.8]], ['casing', () => [6+rand(), 5+rand(), 3.5]]
    ].slice(0, count).flatMap(([shape, size]) => size ? thin(1, shape, size) : [crumbs(shape, 7)]);
    // Carpet tears into limp scraps. The slab below it is ordinary rubble.
    const scraps = name==='carpet' ? thin(Math.min(2, count-1), 'cloth', () => [6+6*rand(), 5+4*rand(), 1.6]) : [];
    const left = count-scraps.length, handfuls = left > 3 ? 2 : left > 1 ? 1 : 0, plastered = name==='wall';
    // Some of the concrete comes down with its floorboards still on.
    const clad = boards ? Math.min(2, Math.floor((left-handfuls)/3)) : 0;
    const faced = crumble(clad ? [box([0,0,16.5], [24,24,20], {shape: 'clad', paint: boards})] : [], clad, rand).map(p => ({...p, size: 8+7*rand()}));
    const blocks = stone([0,0,0], clad ? [24,24,16] : whole, left-handfuls-clad, plastered ? 'plaster' : 'block', name==='fill' ? 11 : 9).map(p => name==='carpet' ? {...p, paint: RUBBLE} : p);
    // Now and then a length of the steel that ran through the slab.
    const bars = name==='fill' && rand() < .6 ? thin(1, 'rod', () => [9+11*rand(), .5, .5]).map(p => ({...p, paint: RUST})) : [];
    if (bars.length) blocks.pop();
    return [...bars, ...faced, ...blocks, ...scraps, ...Array.from({length: handfuls}, () => crumbs(plastered ? 'crumb' : 'grit', name==='fill' ? 9 : 7))];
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

// `metal` lists the sprites that break into robot parts, with paints for each.
export function breakage(map, timeline, {set, atlas, limit = 1024, metal = new Map()}) {
    const known = broken(set), rest = alien(set) ? 'flesh' : 'fitting', w = world(map), {parts} = w, {removals} = timeline;
    const material = i => metal.has(parts[i].sprite) ? 'robot' : known.get(parts[i].sprite) ?? rest;
    // Shell casings have no part and stay as they are.
    const ours = new Set(removals.map(r => parts[r.part].id)), plain = timeline.debris.filter(d => !ours.has(d.part));
    const loss = new Map(removals.map(r => [r.part, r.t]));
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
                // A scrap has no underside, so it turns right over and lands with its pile up.
                const over = piece.shape==='cloth' ? 2*Math.PI : Math.PI;
                flat = [(thin===1 ? .5 : 0)*Math.PI+over*Math.round(rand()*2-1)+(rand()-.5)*.14,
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

    // What came loose breaks where it lands. Until then the renderer draws it whole.
    const landed = removals.map(({part, cause, explosive, t, hit = t, drops = 0}) => ({part, cause, explosive, t: hit, drops})).sort((a, b) => a.t-b.t);

    // Broken masonry leaves a heap, as deep as a 0.3 m slab makes when it lies loose.
    // Most tilesets have the original's heaps instead, which only lift what lands on them.
    // See remains.js.
    const beds = new Map(), heaped = heapsOf(set.slice(0,2))[3];
    for (const {part: i, cause, explosive, t, drops} of landed) if (heaped ? cause==='collapse' || explosive : masonry.has(material(i))) {
        const part = parts[i], x = part.center[0], y = part.center[1], under = support(x, y, part.z*20-drops, t);
        const key = `${part.x},${part.y},${under.height}`, land = t+Math.sqrt(2*Math.max(0, part.center[2]-drops-under.height)/G);
        const bed = beds.get(key) ?? {i, part, x: part.x*24+12, y: part.y*24+12, under, falls: []};
        bed.falls.push([land, material(i)==='fill' ? 1 : .45]);
        beds.set(key, bed);
    }
    for (const {i, part, x, y, under, falls} of beds.values()) {
        if (budget < 1) break;
        falls.sort((a, b) => a[0]-b[0]);
        // When each part lands, and the share of the finished heap it adds.
        let mass = 0;
        const tall = falls.map(([, m]) => Math.min(heaped ? 7 : 10, 2.2+4.2*(mass += m))), height = tall.at(-1), t = falls[0][0];
        const piles = falls.map(([when], n) => [when, (tall[n]-(tall[n-1] ?? 0))/height]);
        const rand = seeded(part, 1), at = [x+(rand()-.5)*5, y+(rand()-.5)*5, under.height];
        for (const a of [-8,0,8]) for (const b of [-8,0,8]) {
            const here = spot(x+a, y+b, under.height), deep = height*(a || b ? .5 : .65);
            depth.set(here, deep);
            heaps.set(here, {lift: deep/RISE, piles});
        }
        if (heaped) continue;
        const spin = [0, 0, rand()*6.3];
        // It sinks out of sight with the floor that carried it.
        add({part: i, material: 'bed', shape: pick('bed', rand), half: [17.5+3*rand(), 17.5+3*rand(), height], order: [0,1,2], flip: [1,1,1],
            legs: [{t, life: 0, from: at, to: at, turn: spin, spin}], end: under.until, piles, scale: [.05, 1], hot: 0, paint: DUST, shade: .8});
    }
    // A floor that still stands beside a new hole keeps a broken lip.
    for (const {part: i, t} of removals) for (const [axis, sign] of parts[i].kind ? [] : [[0,-1],[0,1],[1,-1],[1,1]]) {
        const part = parts[i], beside = (w.cell(part.x+(axis ? 0 : sign), part.y+(axis ? sign : 0), part.z) || []).find(n => parts[n].kind===0);
        if (budget < 1 || beside===undefined || until(beside) <= t) continue;
        const name = material(beside), boarded = timber.has(name);
        if (!boarded && !masonry.has(name)) continue;
        const rand = seeded(part, 2+axis*2+(sign+1)/2), next = corner(parts[beside]), from = corner(part), turn = [0,0,0];
        const kind = boarded ? axis===(name==='wood' ? 0 : 1) ? 'end' : 'side' : 'lip', deep = {end: 8, side: 6, lip: 6}[kind]*(.75+.5*rand());
        from[axis] += sign < 0 ? 0 : 24;
        from[1-axis] += 12;
        // Just under the surface it hangs from, so the two never fight.
        const thick = (w.cell(parts[beside].x, parts[beside].y, part.z-1) || []).some(n => material(n)==='fill') ? 3.5 : 1;
        from[2] += 1.96-thick;
        const half = axis ? [12, deep, thick*RISE] : [deep, 12, thick*RISE], legs = [{t, life: 0, from, to: from, turn, spin: turn}];
        add({part: i, material: 'lip', shape: pick(kind, rand), half, order: [axis, 1-axis, 2], flip: [-sign, rand()<.5 ? 1 : -1, 1], legs, end: until(beside),
            scale: [1, 1, t, 1], hot: 0, paint: paintOf(atlas, parts[beside].sprite, {lo: next, hi: next.map((v, k) => v+[24,24,2][k]), face: 2}, next),
            shade: 1, sooty: boarded || name==='carpet'});
    }

    const total = removals.reduce((n, r) => n+wanted[material(r.part)], 0), share = Math.min(1, budget/total);
    let spare = 0;
    for (let start = 0, gone = 0; start < landed.length;) {
        // Parts lost in the same instant go together, so none blocks another.
        const {t} = landed[start];
        let next = start;
        while (landed[next]?.t===t) next++;
        while (removals[gone]?.t<=t) w.removed.add(removals[gone++].part);
        for (const {part: i, cause, drops} of landed.slice(start, next)) {
            const name = material(i);
            spare += wanted[name]*share;
            const count = Math.floor(spare+1e-9);
            spare -= count;
            if (!count) continue;
            const part = parts[i], rand = seeded(part, 0), origin = corner(part), down = v => v.with(2, v[2]-drops),
                over = name==='fill' ? (w.cell(part.x, part.y, part.z+1) || []).find(n => parts[n].kind===0 && timber.has(material(n))) : undefined;
            const boards = over!==undefined && until(over) <= t ? paintOf(atlas, parts[over].sprite, {lo: corner(parts[over]), hi: corner(parts[over]).map((v, k) => v+[24,24,2][k]), face: 2}, corner(parts[over])) : null;
            const cutUp = fracture(part, name, count, rand, boards);
            const middle = down([0,1,2].map(k => (Math.min(...cutUp.map(p => p.lo[k]))+Math.max(...cutUp.map(p => p.hi[k])))/2));
            const blast = cause==='blast' && (timeline.blasts.find(b => b.t===t) ?? timeline.hits.find(h => h.t===t));
            for (const piece of cutUp) {
                const cutHalf = piece.spread ?? [0,1,2].map(k => spanOf(piece, k)/2), begin = down(mix(piece.lo, piece.hi, .5));
                const keep = piece.size ? Math.min(1, piece.size/2/Math.max(...cutHalf)) : 1, half = cutHalf.map(v => v*keep);
                const thin = half.indexOf(Math.min(...half)), legs = [];
                let push;
                if (blast) {
                    const away = begin.map((v, k) => (v-blast.at[k])*(k===2 ? RISE : 1)), far = Math.hypot(...away) || 1;
                    // Only light or small pieces fly. A floor slab is pushed down and gives way;
                    // a wall is pushed over.
                    const heavy = half[0]*half[1]*half[2] > 45, clear = rand() < thrown[name] && !heavy;
                    const speed = clear ? 40+95*rand() : part.kind===1 || part.kind===2 ? 18+30*rand() : 4+14*rand(), stray = clear ? 45 : 14;
                    push = [away[0]/far*speed+(rand()-.5)*stray, away[1]/far*speed+(rand()-.5)*stray, clear ? 30+65*rand() : 0];
                } else {
                    push = [(begin[0]-middle[0])*(.8+2*rand())+(rand()-.5)*30, (begin[1]-middle[1])*(.8+2*rand())+(rand()-.5)*30, 8+38*rand()];
                }
                tumble(legs, piece, half, begin, [0,0,0], t, push, rand, blast);
                // Mesh axes: long pieces run along x and lie on z, blocks keep their painted face on z.
                const up = piece.spread || lying.has(piece.shape) ? 2 : piece.grain===undefined ? piece.face : thin;
                const along = piece.grain ?? (up+1)%3, side = 3-up-along;
                const robot = name==='robot', own = metal.get(part.sprite), dusty = robot ? .4 : living.has(name) ? .15 : 1;
                const paint = robot ? own.length ? own[Math.floor((.25+.75*rand())*own.length)] : STEEL : piece.spread && !living.has(name) ? DUST : piece.paint ?? paintOf(atlas, part.sprite, piece, origin);
                add({part: i, material: name, through: living.has(name), shape: pick(piece.shape, rand), half: cutHalf, order: [along, side, up], flip: [1, (along+1)%3===side ? 1 : -1, 1], legs,
                    // Handfuls spread out as they land. Sections fall whole, then shatter.
                    scale: piece.spread ? [.2, 1, t, .4] : [1, keep, t, .14],
                    hot: blast ? .3 : 0, paint: mix(name==='glass' ? mix(paint, PANE, .4) : paint, DUST, (.08+.22*rand())*dusty).map(((k) => v => v*k)(robot ? .95+.2*rand() : .72+.3*rand())), shade: .75+.15*(rand()+rand())});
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
        out.push({shape: p.shape, at, axes: placed, paint: p.paint, shade: p.shade, sooty: p.sooty, through: p.through, shine: shiny[p.material] ?? 0,
            glow: p.hot*Math.max(0, 1-(t-p.legs[0].t)*1.4)});
    }
    return out;
}
