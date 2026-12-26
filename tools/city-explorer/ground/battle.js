// A deterministic firefight for the ground viewer. stage() bakes every shot,
// hit, blast, collapse and debris path from a map and a seed. sample() then
// evaluates that timeline at any time, so replays, scrubbing and reference
// frames all match exactly. Positions are world units: 24 per tile across,
// 20 per floor. Physical heights multiply z by RISE before measuring distance.
import {flying, firing, landing} from './looks.js';

export const RISE = 1.633;

// Original items from Equip Unit (UFODATA/PEQUIP.PCK sprite index) and
// UFOpaedia (XCOM3/UFOPAEDI/Wnn.PCX). Damage and radius are readable
// approximations for rendering, not the original weapon tables.
// How each looks in flight, as it goes off and where it lands is in looks.js,
// chosen by `kind` and `hit`.
export const weapons = {
    lawpistol:  {name:'Megapol Lawpistol',         icon:5,  plate:'W06', kind:'bullet',   color:[1,.8,.4],   burst:2, gap:.22, speed:1400, power:14, tracer:4, width:1.1, casing:.8},
    m4000:      {name:'Marsec M4000 Machine Gun',  icon:7,  plate:'W08', kind:'bullet',   color:[1,.62,.2],  burst:6, gap:.08, speed:1600, power:20, tracer:6, width:1.5, tip:[1,.97,.85], casing:1},
    sniper:     {name:'Megapol Laser Sniper Gun',  icon:9,  plate:'W10', kind:'laser',    color:[1,.78,.16], burst:1, gap:.5,  speed:0,    power:38, hit:'melt'},
    autocannon: {name:'Megapol Auto Cannon (HE)',  icon:11, plate:'W12', kind:'shell',    color:[1,.7,.3],   burst:3, gap:.28, speed:900,  power:62, radius:30, tracer:8, width:2.4, tip:[.62,.92,1], casing:1.7},
    plasma:     {name:'Megapol Plasma Gun',        icon:15, plate:'W16', kind:'plasma',   color:[.93,.95,1], burst:3, gap:.18, speed:700,  power:40, radius:14, core:[.95,.97,1], burn:[.75,.78,.85], charge:.12},
    launcher:   {name:'Marsec Heavy Launcher (HE)',icon:17, plate:'W19', kind:'missile',  color:[1,.55,.2],  burst:1, gap:1,   speed:420,  power:130, radius:62, ammo:19, size:1, flame:24, exhaust:[.6,.88,1]},
    toxigun:    {name:'Toxigun',                   icon:32, plate:'W33', kind:'toxin',    color:[.55,1,.2],  burst:5, gap:.1,  speed:500,  power:6, spark:[.5,1,.2], puff:[.35,.6,.15], hit:'toxin'},
    disruptor:  {name:'Disruptor Gun',             icon:40, plate:'W41', kind:'disruptor',color:[.72,.62,1], burst:2, gap:.35, speed:800,  power:70, radius:22, core:[.9,.88,1], burn:[1,.4,.8], charge:.18, hit:'rift'},
    devastator: {name:'Devastator Cannon',         icon:41, plate:'W42', kind:'devastator',color:[1,.3,.74],burst:2, gap:.45, speed:650,  power:95, radius:34, core:[1,.8,.95], burn:[1,.25,.65], brisk:.55, fume:.25, charge:.28, hit:'plume'},
    grenade:    {name:'Marsec High Explosive',     icon:4,  plate:'W05', kind:'thrown',   color:[1,.6,.25],  burst:1, gap:1,   speed:0,    power:120, radius:52, throw:true},
    dimension:  {name:'Dimension Missile Launcher',icon:46, plate:'W47', kind:'missile',  color:[.85,.35,1], burst:1, gap:1,   speed:300,  power:190, radius:84, ammo:47, size:1.1, flame:30, exhaust:[1,.45,.85], core:[.85,.6,1], burn:[.7,.3,1], soot:[.3,.2,.4], brisk:.8, fume:.6, implode:true},
    launcherIN: {name:'Marsec Heavy Launcher (Incendiary)',icon:17, plate:'W19', kind:'missile', color:[1,.55,.2], burst:1, gap:1, speed:420, power:0, radius:0, ammo:20, size:1, flame:24, exhaust:[.6,.88,1], soft:true, hit:'fire', spread:36}
};

// Armour colours follow the Equip Unit paper doll: unarmoured, Megapol,
// Marsec and Disruptor suits (UFODATA/ARMOUR.PCK, TACDATA/EQUIP.PAL).
export const suits = [[.42,.45,.5],[.55,.57,.6],[.72,.16,.12],[.16,.28,.78]];

export function random(seed) {
    let a = seed >>> 0;
    return () => {
        a = (a + 0x6d2b79f5) >>> 0;
        let t = a;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
}
const hash = (a, b) => random(Math.imul(a, 2654435761) ^ Math.imul(b + 1, 40503))();
const length = (a, b) => Math.hypot(a[0]-b[0], a[1]-b[1], (a[2]-b[2])*RISE);
const mix = (a, b, t) => a.map((v, i) => v + (b[i]-v)*t);

// Index tile parts by cell, then answer the solid queries shots need.
export function world(map) {
    const [W, H, D] = map.size, cells = new Map(), parts = [];
    const n = map.instances.length / 4;
    for (let i = 0; i < n; i++) {
        const x = map.instances[i*4], y = map.instances[i*4+1], z = map.instances[i*4+2], w = map.instances[i*4+3];
        const kind = w & 3, key = (z*H + y)*W + x;
        const center = kind===0 ? [(x+.5)*24,(y+.5)*24,z*20+1] : kind===1 ? [x*24,(y+.5)*24,z*20+10]
            : kind===2 ? [(x+.5)*24,y*24,z*20+10] : [(x+.5)*24,(y+.5)*24,z*20+9];
        // A mesh rebake can move draw slot i. Use the cell and part kind for
        // toughness and for every group that consumes the replay RNG.
        parts.push({i, x, y, z, kind, sprite: w >> 3, id: key*4+kind, center});
        if (!cells.has(key)) cells.set(key, []);
        cells.get(key).push(i);
    }
    const removed = new Set();
    const cell = (x, y, z) => x<0||y<0||z<0||x>=W||y>=H||z>=D ? null : cells.get((z*H+y)*W+x);
    const alive = (x, y, z, kind) => (cell(x, y, z) || []).find(i => !removed.has(i) && parts[i].kind === kind);
    return {W, H, D, parts, cells, cell, alive, removed};
}

// March a segment through the tile grid. Walls are planes at a cell's low
// x (kind 1) or y (kind 2) edge, floors sit at its base, features fill it.
export function trace(w, from, to) {
    const steps = Math.ceil(length(from, to) / 2);
    let prev = from;
    for (let s = 1; s <= steps; s++) {
        const p = mix(from, to, s/steps);
        const a = prev.map((v, i) => Math.floor(v / (i===2 ? 20 : 24)));
        const b = p.map((v, i) => Math.floor(v / (i===2 ? 20 : 24)));
        const checks = [];
        if (a[0] !== b[0]) { const e = Math.max(a[0], b[0]); checks.push([(e*24-prev[0])/(p[0]-prev[0]), 1, e, null]); }
        if (a[1] !== b[1]) { const e = Math.max(a[1], b[1]); checks.push([(e*24-prev[1])/(p[1]-prev[1]), 2, null, e]); }
        if (a[2] !== b[2]) { const e = Math.max(a[2], b[2]); checks.push([(e*20-prev[2])/(p[2]-prev[2]), 0, null, null, e]); }
        checks.sort((m, n) => m[0]-n[0]);
        for (const [t, kind, ex, ey, ez] of checks) {
            const q = mix(prev, p, t);
            const c = q.map((v, i) => Math.floor(v / (i===2 ? 20 : 24)));
            if (ex !== null) c[0] = ex;
            if (ey !== null) c[1] = ey;
            if (ez !== undefined) c[2] = ez;
            const hit = w.alive(c[0], c[1], c[2], kind);
            if (hit !== undefined) return {point: q, part: hit, normal: kind===0 ? [0,0,Math.sign(prev[2]-p[2])] : kind===1 ? [Math.sign(prev[0]-p[0]),0,0] : [0,Math.sign(prev[1]-p[1]),0]};
        }
        const f = w.alive(b[0], b[1], b[2], 3);
        if (f !== undefined && p[2] - b[2]*20 < 15) return {point: p, part: f, normal: mix(prev, p, 0).map((v, i) => (prev[i]-p[i]) / (length(prev, p) || 1))};
        prev = p;
    }
    return {point: to, part: null, normal: [0,0,1]};
}

// 0-1 BFS: lateral steps and hanging cost one, rising through a wall or
// feature is free. A cell falls only when its span grows past what the
// intact building already needed, so crude support rules never drop
// geometry before anything is hit.
export function spans(w) {
    const {W, H, D} = w, n = W*H*D, dist = new Float32Array(n).fill(Infinity);
    const occupied = new Uint8Array(n), structure = new Uint8Array(n);
    for (const [key, list] of w.cells) for (const i of list) {
        if (w.removed.has(i)) continue;
        occupied[key] = 1;
        if (w.parts[i].kind) structure[key] = 1;
    }
    const deque = [];
    for (let key = 0; key < W*H; key++) if (occupied[key]) { dist[key] = 0; deque.push(key); }
    for (let head = 0; head < deque.length; head++) {
        const key = deque[head], x = key % W, y = Math.floor(key / W) % H, z = Math.floor(key / (W*H));
        const next = [[x-1,y,z,1],[x+1,y,z,1],[x,y-1,z,1],[x,y+1,z,1],[x,y,z+1,structure[key]?0:1],[x,y,z-1,1]];
        for (const [a, b, c, cost] of next) {
            if (a<0||b<0||c<0||a>=W||b>=H||c>=D) continue;
            const k = (c*H+b)*W+a;
            if (!occupied[k] || dist[k] <= dist[key]+cost) continue;
            dist[k] = dist[key]+cost;
            deque.push(k);
        }
    }
    return dist;
}

// A cell with a floor and nothing on it or hanging just above it.
const standable = (w, x, y, z) => w.alive(x, y, z, 0) !== undefined && w.alive(x, y, z, 3) === undefined
    && !(z+1 < w.D && w.alive(x, y, z+1, 3) !== undefined);

// What the line-up needs to know about one floor of the intact building.
export function openFloor(map, level) {
    const w = world(map), z = level-1;
    return {
        width: w.W, height: w.H, z: z*20+2,
        // True when these cells are free and no wall runs between them.
        clear: cells => cells.every(([x, y]) => standable(w, x, y, z))
            && !cells.some(([x, y]) => cells.some(([a, b]) => a===x-1 && b===y && w.alive(x, y, z, 1) !== undefined
                || a===x && b===y-1 && w.alive(x, y, z, 2) !== undefined)),
        // True when no part of this floor hides the point from that direction.
        seen: (at, dir) => trace(w, at, at.map((v, i) => v + dir[i]*(z*20+19-at[2])/dir[2])).part === null
    };
}

// Choose standing cells and lines of fire through walls on one floor.
function deploy(w, level, rng) {
    const z = Math.min(Math.max(0, level-1), w.D-1);
    const stand = [];
    for (let y = 0; y < w.H; y++) for (let x = 0; x < w.W; x++) if (standable(w, x, y, z)) stand.push([x, y]);
    if (stand.length < 8) return null;
    const middle = [w.W/2, w.H/2];
    // Anchor the squad toward one end so shots cross the building.
    let best = null;
    for (let i = 0; i < 60; i++) {
        const c = stand[Math.floor(rng()*stand.length)];
        const score = Math.hypot(c[0]-middle[0], c[1]-middle[1]) - 3*rng();
        if (!best || score > best.score) best = {c, score};
    }
    const anchor = best.c;
    const squad = stand.filter(c => Math.hypot(c[0]-anchor[0], c[1]-anchor[1]) < 4.5)
        .sort((a, b) => hash(a[0]*97+a[1], 1) - hash(b[0]*97+b[1], 1)).slice(0, 4);
    const eye = c => [(c[0]+.5)*24, (c[1]+.5)*24, z*20+11];
    const targets = [];
    for (let i = 0; i < 400 && targets.length < 40; i++) {
        const c = stand[Math.floor(rng()*stand.length)];
        const d = Math.hypot(c[0]-anchor[0], c[1]-anchor[1]);
        if (d < 6 || d > 20) continue;
        const from = eye(squad[0]), to = eye(c);
        const hit = trace(w, from, to);
        const blocked = hit.part !== null && w.parts[hit.part].kind !== 0;
        targets.push({c, at: to, score: d*.15 + (blocked ? 4 : 0) + rng(), blocked});
    }
    targets.sort((a, b) => b.score - a.score);
    return {z, squad: squad.map(eye), targets};
}

// One readable sequence: small arms, energy weapons, then heavy ordnance.
const program = [
    ['m4000', 0], ['lawpistol', 1], ['sniper', 2], ['plasma', 3],
    ['toxigun', 1], ['disruptor', 2], ['autocannon', 0], ['devastator', 3],
    ['grenade', 1], ['launcher', 0], ['dimension', 2], ['launcherIN', 1]
];

// Sweep the stance (boot offset 1.9 + half-width 1.3) down the mesh.
const stanceRadius = 3.2;
// The highest contact lies on a clipped edge or uphill on the circle.
function featureTop(vertices, {start, count, effect}, px, py) {
    if (effect==='joined' || effect==='shaft') return -Infinity;
    let top = -Infinity;
    for (let j = start*8; j < (start+count)*8; j+=24) {
        const x = vertices[j], y = vertices[j+1];
        const bx = vertices[j+8]-x, by = vertices[j+9]-y;
        const cx = vertices[j+16]-x, cy = vertices[j+17]-y;
        const det = bx*cy-by*cx;
        if (!det) continue;
        const bz = vertices[j+10]-vertices[j+2], cz = vertices[j+18]-vertices[j+2];
        const gx = (bz*cy-cz*by)/det, gy = (cz*bx-bz*cx)/det;
        const reach = stanceRadius/(Math.hypot(gx,gy) || 1);
        const dx = px-x+reach*gx, dy = py-y+reach*gy;
        const u = (dx*cy-dy*cx)/det, v = (dy*bx-dx*by)/det;
        if (u>=-1e-6 && v>=-1e-6 && u+v<=1.000001)
            top = Math.max(top, vertices[j+2]+bz*u+cz*v);
        for (let a=j; a<j+24; a+=8) {
            const b = a===j+16 ? j : a+8;
            const ex = vertices[b]-vertices[a], ey = vertices[b+1]-vertices[a+1];
            const rx = px-vertices[a], ry = py-vertices[a+1];
            const len2 = ex*ex+ey*ey, disc = stanceRadius**2*len2-(rx*ey-ry*ex)**2;
            if (disc<0) continue;
            const mid = rx*ex+ry*ey, half = Math.sqrt(disc);
            const lo = Math.max(0,(mid-half)/len2), hi = Math.min(1,(mid+half)/len2);
            const dz = vertices[b+2]-vertices[a+2];
            if (lo<=hi) top = Math.max(top,vertices[a+2]+dz*(dz>0 ? hi : lo));
        }
    }
    return top;
}

export function stageFalls(unit, w, batches, vertices, loss) {
    const [x,y,z] = unit.at.map((p,i) => Math.floor(p/(i===2 ? 20 : 24)));
    const floor = w.cell(x,y,z).find(i => w.parts[i].kind===0);
    let t = loss.get(floor), feet = unit.at[2]-9;
    if (t===undefined) return [];
    const supports = [{height:0, until:Infinity}];
    // Playground placement can straddle a tile boundary, unlike a centred squad.
    for (let a=x-1; a<=x+1; a++) for (let b=y-1; b<=y+1; b++) {
        const px = unit.at[0]-24*a, py = unit.at[1]-24*b;
        if (Math.hypot(Math.max(0,-px,px-24),Math.max(0,-py,py-24))>stanceRadius) continue;
        for (let level=z; level>=0; level--) for (const i of w.cell(a,b,level) || []) {
            const {kind} = w.parts[i];
            if (i===floor || (kind!==0 && (level===z || kind!==3))) continue;
            const height = level*20 + (kind===0 ? 2 : featureTop(vertices,
                batches.find(batch => i>=batch.offset/8 && i<batch.offset/8+batch.copies),px,py));
            // A full-height prop can carry the original pose across the thin floor slab.
            if (height>0) supports.push({height:height>=feet-3 ? feet : height, until:loss.get(i) ?? Infinity});
        }
    }
    const falls = [];
    for (const {height, until} of supports.sort((a,b)=>b.height-a.height)) {
        // A support destroyed before contact never interrupts the same fall.
        if (until<=t+Math.sqrt((feet-height)/210)) continue;
        if (height<feet) falls.push({t, from:feet, to:height});
        if (until===Infinity) break;
        feet = height;
        t = until;
    }
    return falls;
}

function eyeHeight(unit, t) {
    let z = unit.at[2];
    for (const fall of unit.falls) {
        if (fall.t>t) break;
        z = 9 + Math.max(fall.to, fall.from-210*(t-fall.t)**2);
    }
    return z;
}

export function stage(map, {seed = 7, level = 2, atlas = null, vertices} = {}) {
    // Looks have their own numbers, so they never change what breaks.
    const rng = random(seed), looks = random(seed+1), w = world(map);
    const plan = deploy(w, level, rng);
    const timeline = {seed, level, duration: 0, units: [], shots: [], blasts: [], debris: [], removals: [], particles: [], beams: [], lights: [], scorch: [], hits: [], acts: []};
    if (!plan) return timeline;
    const baseline = spans(w);
    const colorOf = part => {
        if (!atlas) return [.5,.48,.44];
        const scale = atlas.width / 2048, id = w.parts[part].sprite;
        const bx = ((id % 32)*64 + 8 + 10 + Math.floor(rng()*28))*scale;
        const by = (Math.floor(id/32)*80 + 16 + 12 + Math.floor(rng()*40))*scale;
        for (let k = 0; k < 6; k++) {
            const o = (Math.floor(by + k*3*scale)*atlas.width + Math.floor(bx))*4;
            const rgb = [0,1,2].map(j => atlas.pixels[o+j]/255);
            // Reduced packs clear the alpha of a window's solid frame.
            if (atlas.pixels[o+3] > 128 || (scale < 1 && rgb.some(c => c > 0))) return rgb;
        }
        return [.45,.42,.38];
    };
    plan.squad.forEach((p, i) => timeline.units.push({at: p, suit: suits[(i+1) % 4], weapon: null, aims: []}));
    let t = .6, targetIndex = 0;
    const fallen = new Set();
    for (const [id, who] of program) {
        const weapon = weapons[id], unit = timeline.units[who % timeline.units.length];
        // Heavy ordnance prefers blocked lines so walls break open.
        // Skip lines a nearby pillar would stop point-blank.
        const clear = plan.targets.filter(x => {
            const hit = trace(w, unit.at, x.at);
            return length(unit.at, hit.point) > 60;
        });
        const pool = clear.filter(x => weapon.radius > 40 ? x.blocked : true);
        const list = pool.length ? pool : clear.length ? clear : plan.targets;
        const target = list[targetIndex++ % Math.max(1, list.length)];
        if (!target) break;
        unit.aims.push({t: t-.35, until: t + weapon.burst*weapon.gap + .6, to: target.at, weapon: id});
        for (let b = 0; b < weapon.burst; b++) {
            const fire = t + b*weapon.gap;
            const spread = weapon.kind==='laser' ? 0 : weapon.kind==='bullet' || weapon.kind==='toxin' ? 7 : 3;
            const aim = [target.at[0]+(rng()-.5)*spread*2, target.at[1]+(rng()-.5)*spread*2, target.at[2]+(rng()-.5)*spread];
            const dir = aim.map((v, i) => v - unit.at[i]), dl = Math.hypot(...dir) || 1;
            const muzzle = unit.at.map((v, i) => v + dir[i]/dl*(i===2 ? 0 : 9));
            const lob = weapon.throw;
            // Grenades arc over cover; everything else flies straight.
            let end = lob ? [aim[0], aim[1], plan.z*20+3] : aim.map((v, i) => muzzle[i] + (v-muzzle[i])*2.2);
            // Stop overshooting rounds at the map edge rather than in the void.
            let reach = 1;
            for (const [i, top] of [[0, w.W*24-1], [1, w.H*24-1]]) {
                const d = end[i]-muzzle[i];
                if (end[i] < 0) reach = Math.min(reach, -muzzle[i]/d);
                if (end[i] > top) reach = Math.min(reach, (top-muzzle[i])/d);
            }
            end = mix(muzzle, end, Math.max(0, reach));
            const hit = lob ? {point: end, part: w.alive(target.c[0], target.c[1], plan.z, 0) ?? null, normal: [0,0,1]} : trace(w, muzzle, end);
            const distance = length(muzzle, hit.point);
            const flight = lob ? 1.1 : weapon.speed ? distance / weapon.speed : .02;
            const impact = fire + flight;
            const offsets = [];
            timeline.shots.push({weapon: id, unit: timeline.units.indexOf(unit), fire, impact, from: muzzle, to: hit.point, lob: lob && 46, offsets});
            timeline.lights.push({t: fire, life: .09, at: muzzle, color: weapon.color, power: weapon.kind==='bullet' ? 1.4 : 2});
            firing(timeline, weapon, {fire, impact, from: muzzle, to: hit.point, feet: plan.z*20+2, rand: looks, offsets});
            impactAt(timeline, w, weapon, id, impact, hit, rng, colorOf, baseline, fallen, plan, muzzle);
        }
        t += weapon.burst*weapon.gap + (weapon.radius > 40 ? 2.2 : 1.1);
    }
    // Let the last fire burn out.
    timeline.duration = Math.max(t + 4, ...timeline.acts.map(a => a.t + a.life));
    timeline.removals.sort((a, b) => a.t - b.t);
    timeline.particles.sort((a, b) => a.t - b.t);
    const loss = new Map(timeline.removals.map(r => [r.part, r.t]));
    for (const u of timeline.units) {
        u.weapon = u.aims[0]?.weapon ?? 'm4000';
        u.falls = stageFalls(u, w, map.batches, vertices, loss);
    }
    // A fight may be staged before the character models have loaded.
    for (const s of timeline.shots) s.from[2] = eyeHeight(timeline.units[s.unit], s.fire);
    return timeline;
}

// Fit each release once, after falls and the firing poses are known. Lights,
// smoke and charge effects share the same array as the round's starting point.
export function fitReleases(timeline, muzzles) {
    for (const shot of timeline.shots) {
        const tip = muzzles(unitAt(timeline, shot.unit, shot.fire));
        if (!tip) continue;
        for (const at of shot.offsets) for (let i=0;i<3;i++) at[i] += tip[i]-shot.from[i];
        shot.from.splice(0,3,...tip);
    }
}

// The top of the first floor below a point.
export function floorUnder(w, [x, y, z]) {
    for (let level = Math.min(w.D-1, Math.floor(z/20)); level > 0; level--)
        if (w.alive(Math.floor(x/24), Math.floor(y/24), level, 0) !== undefined) return level*20+2;
    return 2;
}

// Gas and fire spread from in front of a surface and stop at the next wall,
// leaving `room` for their own size.
function spread(w, p, n, to, room = 2) {
    const from = p.map((v, i) => v + n[i]*2);
    const {point, part} = trace(w, from, to);
    return part === null ? to : mix(from, point, Math.max(0, 1 - room/(length(from, point) || 1)));
}

// The walls, floor and ceiling round a point. Each axis has the low and high
// stop, infinite where open, then how far each of them runs along the next two
// axes. Furniture is no wall: fire rolls round it.
function roomAt(w, from, reach) {
    const units = [24,24,20], home = from.map((v, i) => Math.floor(v/units[i])), none = [-Infinity, Infinity];
    const room = units.map((unit, i) => {
        const found = [-1,1].map(side => {
            const last = Math.floor((from[i] + side*reach) / unit);
            // A tile holds the wall or floor on its low side.
            for (let c = home[i]; c !== last; c += side) {
                const at = [...home];
                at[i] = side > 0 ? c+1 : c;
                if (w.alive(...at, (i+1)%3) !== undefined) return [at[i]*unit - side*2, runs(at, i)];
            }
            return [side*Infinity, [none, none]];
        });
        return [found[0][0], found[1][0], found[0][1], found[1][1]];
    });
    // Gaps such as doors count as wall when it goes on beyond them.
    function runs(at, i) {
        const far = Math.ceil(reach/24)+4, next = [(i+1)%3, (i+2)%3], ends = next.map(() => [Infinity, -Infinity]);
        const [us, vs] = next.map(k => k===2 ? 0 : far);
        for (let u = -us; u <= us; u++) for (let v = -vs; v <= vs; v++) {
            const c = [...at];
            c[next[0]] += u;
            c[next[1]] += v;
            if (w.alive(...c, (i+1)%3) !== undefined) [u, v].forEach((d, j) => { ends[j][0] = Math.min(ends[j][0], d); ends[j][1] = Math.max(ends[j][1], d); });
        }
        return next.map((k, j) => k===2 ? none : [ends[j][0] === -far ? -Infinity : (at[k]+ends[j][0])*24, ends[j][1] === far ? Infinity : (at[k]+ends[j][1]+1)*24]);
    }
    return Object.assign(room, {from});
}

// Where something that left the middle of the room for `to` comes to rest.
export function inside(room, to) {
    return to.map((v, i) => {
        const high = +(v > room.from[i]), stop = room[i][high], over = high ? v-stop : stop-v;
        if (!(over > 0)) return v;
        const k = (stop-room.from[i])/(v-room.from[i]);
        return room[i][2+high].every(([low, top], j) => {
            const n = (i+1+j)%3, at = room.from[n]+(to[n]-room.from[n])*k;
            return at >= low && at <= top;
        }) ? stop : v;
    });
}

export function impactAt(tl, w, weapon, id, t, hit, rng, colorOf, baseline, fallen, plan, from) {
    const p = hit.point, n = hit.normal, c = weapon.color;
    // Light from the surface itself would be stopped by it.
    const glow = p.map((v, i) => v + n[i]*5);
    tl.hits.push({t, at: p, weapon: id});
    if (weapon.hit) landing[weapon.hit]({tl, w: weapon, t, p, n, floor: floorUnder(w, p), rand: random(t*1000), clip: (to, room) => spread(w, p, n, to, room),
        under: at => floorUnder(w, at), room: at => roomAt(w, at, 48)});
    if (weapon.soft) return;
    const burst = (count, make) => { for (let i = 0; i < count; i++) { const q = make(i); if (q.alpha) tl.particles.push(q); } };
    const away = s => [n[0]*s + (rng()-.5)*s*1.6, n[1]*s + (rng()-.5)*s*1.6, Math.abs(n[2])*s + rng()*s*.8];
    if (!weapon.radius) {
        // Small arms: sparks, a dust puff, a scorch dot, light damage.
        tl.lights.push({t, life: .12, at: glow, color: c, power: 1.2});
        if (weapon.kind==='laser') tl.lights.push({t, life: .2, at: glow, color: c, power: 2, tail: from && from.map((v, i) => v-glow[i])});
        burst(weapon.kind==='toxin' ? 10 : 7, () => ({t, life: .35+rng()*.3, at: p, v: away(160), g: 380, size: [1.6, .6], color: weapon.spark ?? [1,.85,.5], alpha: 1, shape: 'spark', add: true}));
        burst(2, () => ({t, life: .9+rng()*.6, at: p, v: away(16), g: -6, size: [4, 11], color: weapon.puff ?? [.5,.47,.42], alpha: .55, shape: 'smoke'}));
        if (weapon.kind === 'laser') burst(4, () => ({t, life: .6, at: p, v: away(10), g: -8, size: [5, 12], color: [.42,.34,.27], alpha: .5, shape: 'smoke'}));
        tl.scorch.push({t, at: p.map((v, i) => v + n[i]*2), radius: 7, power: weapon.kind==='laser' ? .8 : .45});
        if (hit.part !== null) damage(tl, w, t, [hit.part], weapon.power * (1 + rng()), rng, colorOf, baseline, fallen, plan);
        return;
    }
    // Fire and smoke start above the floor, or it would slice them.
    const r = weapon.radius, big = r > 40, floor = Math.floor(p[2]/20)*20+2, first = tl.particles.length;
    tl.blasts.push({t, at: p, radius: r, weapon: id});
    tl.lights.push({t, life: big ? 1.4 : .7, at: [glow[0], glow[1], glow[2]+6], color: c, power: big ? 6 : 3.2});
    // `brisk` shortens the fire and `fume` thins out the smoke. Every particle is
    // still drawn from the numbers that decide damage, so looks change no outcome.
    const {core = [1,.95,.8], burn = [1,.55,.18], brisk = 1, fume = 1} = weapon;
    tl.particles.push({t, life: big ? .14 : .1, at: p, v: [0,0,0], g: 0, size: [r*.5, r], color: core, alpha: .7, shape: 'glow', add: true});
    tl.particles.push({t, life: big ? .5 : .32, at: [p[0], p[1], floor+1.2], v: [0,0,0], g: 0, size: [r*.2, r*2.1], color: c, alpha: .9, shape: 'ring', add: true});
    burst(big ? 26 : 12, () => ({t: t + rng()*.06, life: (.5+rng()*.5)*brisk, at: p.map((v, i) => v + (rng()-.5)*r*.35).map((v, i) => i===2 ? Math.max(floor, v) : v),
        v: [(rng()-.5)*r*4, (rng()-.5)*r*4, rng()*r*2.2], g: -40, drag: 3.2, size: [r*.25, r*.75], color: burn, alpha: .8, shape: 'fire', add: true}));
    burst(big ? 22 : 9, i => ({t: t + .12 + rng()*.25, life: 2.4+rng()*2.6, at: p.map((v, i) => v + (rng()-.5)*r*.5).map((v, i) => i===2 ? Math.max(floor, v) : v),
        v: [(rng()-.5)*r*1.2, (rng()-.5)*r*1.2, 8+rng()*r*.5], g: -10, drag: 1.4, size: [r*.25, r*.9], color: (weapon.soot ?? [.31,.29,.28]).map(v => v*(.5+hash(i, 7))), alpha: i < (big ? 22 : 9)*fume ? .8 : 0, thin: 1.6, hot: burn, shape: 'smoke'}));
    burst(big ? 46 : 20, () => ({t, life: .5+rng()*.8, at: p, v: [(rng()-.5)*520, (rng()-.5)*520, rng()*360], g: 420, size: [2, .8], color: [1,.8,.45], alpha: 1, shape: 'spark', add: true}));
    if (weapon.implode) burst(30, i => {
        const a = i/30*Math.PI*2, d = r*1.4;
        return {t: t - .5, life: .5, at: [p[0]+Math.cos(a)*d, p[1]+Math.sin(a)*d, p[2]+(rng()-.5)*20], v: [-Math.cos(a)*d*2, -Math.sin(a)*d*2, 0], g: 0, size: [3, 6], color: [.8,.5,1], alpha: 1, shape: 'glow', add: true};
    });
    // Dust from what breaks joins the same list but is not held by the room.
    const own = tl.particles.slice(first);
    tl.scorch.push({t, at: p.map((v, i) => v + n[i]*2), radius: r*1.3, power: 1});
    // Damage falls off with physical distance. Floor at ground level holds.
    const hitParts = [];
    for (const part of w.parts) {
        if (w.removed.has(part.i)) continue;
        const d = length(part.center, p);
        if (d < r) hitParts.push([part.i, weapon.power * (1 - Math.pow(d/r, 1.5))]);
    }
    hitParts.sort(([a],[b]) => w.parts[a].id - w.parts[b].id);
    for (const [i, dmg] of hitParts) damage(tl, w, t, [i], dmg, rng, colorOf, baseline, fallen, plan, true);
    collapse(tl, w, t, rng, colorOf, baseline, fallen);
    // Fire and smoke fill the space the blast leaves, not the rooms beyond it.
    const room = roomAt(w, p.map((v, i) => v + n[i]*2), r*1.5);
    for (const q of own) q.room = room;
}

function toughness(part) {
    const base = part.kind===0 ? 58 : part.kind===3 ? 30 : 46;
    return base * (.7 + .6*hash(part.id, 3));
}

function damage(tl, w, t, list, dmg, rng, colorOf, baseline, fallen, plan, explosive = false) {
    for (const i of list) {
        const part = w.parts[i];
        if (w.removed.has(i) || (part.z === 0 && part.kind === 0) || dmg < toughness(part)) continue;
        w.removed.add(i);
        tl.removals.push({t, part: i, cause: 'blast', explosive});
        shatter(tl, w, part, t, rng, colorOf, 4 + Math.floor(rng()*4), 1);
    }
}

function collapse(tl, w, t, rng, colorOf, baseline, fallen) {
    const now = spans(w);
    const falling = [];
    for (const [key, list] of w.cells) {
        if (fallen.has(key) || !(now[key] > Math.max(5, baseline[key]))) continue;
        for (const i of list) if (!w.removed.has(i)) falling.push(i);
        fallen.add(key);
    }
    falling.sort((a,b) => w.parts[a].id - w.parts[b].id);
    for (const i of falling) {
        const part = w.parts[i];
        w.removed.add(i);
        const delay = .25 + .05*part.z + rng()*.25;
        // `due` is when it gives way. It holds nothing up from then on.
        tl.removals.push({t: t+delay, part: i, cause: 'collapse', due: t});
        shatter(tl, w, part, t+delay, rng, colorOf, 3 + Math.floor(rng()*3), 1.6);
        tl.particles.push({t: t+delay+.4, life: 3+rng()*2, at: [part.center[0], part.center[1], part.z*20], v: [(rng()-.5)*20,(rng()-.5)*20,10], g: -5, drag: 1, size: [10, 30], color: [.42,.39,.35], alpha: .5, shape: 'smoke'});
    }
}

// Chunks keep the paint of the part that broke. Each falls to the highest
// floor still standing below it and rests there as rubble.
function shatter(tl, w, part, t, rng, colorOf, count, size) {
    for (let k = 0; k < count; k++) {
        const at = part.center.map((v, i) => v + (rng()-.5)*(i===2 ? 14 : part.kind===1 ? (i===0 ? 3 : 20) : part.kind===2 ? (i===1 ? 3 : 20) : 20));
        const v = [(rng()-.5)*140, (rng()-.5)*140, 20+rng()*120];
        let rest = 0;
        for (let z = Math.min(w.D-1, Math.floor(at[2]/20)); z >= 0; z--) {
            const x = Math.floor(at[0]/24), y = Math.floor(at[1]/24);
            const floor = w.alive(x, y, z, 0);
            if (floor !== undefined && z*20+2 <= at[2]) { rest = z*20 + 2; break; }
        }
        const g = 420, vz = v[2], dz = at[2] - rest;
        const land = (vz + Math.sqrt(vz*vz + 2*g*Math.max(0, dz))) / g;
        // The stable id, not the draw slot, which a mesh rebake can move.
        tl.debris.push({part: part.id, t, land, at, v, rest, g, size: [size*(1.2+rng()*2.6), size*(1+rng()*2.2), size*(.8+rng()*1.8)],
            spin: [(rng()-.5)*14, (rng()-.5)*14, (rng()-.5)*14], color: colorOf(part.i).map(c => c*(.75+.35*rng()))});
    }
}

// When the hand lets go, in seconds of the library's `throw` clip.
export const RELEASE = .572;

// Evaluate the timeline at time t. Everything is a pure function of t.
export function unitAt(tl, i, t) {
    const u = tl.units[i];
    const aim = u.aims.find(a => t >= a.t && t <= a.until) || u.aims.filter(a => a.t <= t).pop() || u.aims[0];
    const weapon = aim?.weapon ?? u.weapon;
    const ready = aim ? Math.max(0, Math.min(1, (t-aim.t)/.3, (aim.until+.3-t)/.3)) : 0;
    const turn = {from: u.aims[u.aims.indexOf(aim)-1]?.to ?? aim?.to, done: aim ? Math.min(1, Math.max(0, (t-aim.t)/.3)) : 1};
    let since = Infinity, swing = null, empty = false;
    for (const s of tl.shots) if (s.unit === i) {
        const {throw: thrown, kind} = s.gun ?? weapons[s.weapon], age = t - s.fire;
        if (age >= 0) { since = age; empty = Boolean(thrown) && s.weapon === weapon; }
        if ((thrown || kind === 'slash') && age > -RELEASE && age < .53) swing = age + RELEASE;
    }
    const at = [u.at[0], u.at[1], eyeHeight(u,t)];
    return {at, suit: u.suit, alien: u.alien, weapon, item: u.item ?? weapons[weapon], swing, empty, aim: aim ? aim.to : [at[0]+24, at[1], at[2]], recoil: Math.max(0,1-since/.12), ready, turn, since, time: t};
}

export function sample(tl, t, cut, muzzles) {
    const removed = new Set();
    for (const r of tl.removals) { if (r.t > t) break; removed.add(r.part); }
    const out = {t, removals: tl.removals, removed, sprites: [], beams: [], boxes: [], items: [], lights: [], fields: [], shake: 0, scorch: [], units: []};
    const visible = z => !cut || (z < cut[1] && z >= cut[0]);
    out.units = tl.units.map((_,i) => {
        const u = unitAt(tl,i,t);
        return {...u, visible:visible(u.at[2])};
    });
    // Bullets leave the barrel; flashes, charge and continuous beams ride it.
    const tips = new Map(), live = new Map();
    if (muzzles) for (const s of tl.shots) {
        if (t < s.fire-.4 || t > s.impact+.55 || s.weapon !== out.units[s.unit].weapon) continue;
        if (!tips.has(s.unit)) tips.set(s.unit, muzzles(out.units[s.unit]));
        live.set(s.from, tips.get(s.unit));
    }
    for (const p of tl.particles) {
        const age = t - p.t;
        if (age < 0) break;
        if (age > p.life) continue;
        const k = age / p.life, d = p.drag || 0;
        const travel = d ? (1 - Math.exp(-d*age)) / d : age;
        const free = p.at.map((v, i) => v + p.v[i]*travel - (i===2 ? .5*p.g*age*age : 0)), at = p.room ? inside(p.room, free) : free;
        // Smoke that began on a floor in view may rise above the cut.
        if (!visible(p.shape==='smoke' ? p.at[2] : at[2])) continue;
        // Blast smoke hangs longer, and glows from the fire inside it at first.
        const fade = p.shape==='smoke' ? Math.min(1, age*4) * (1-k)**(p.thin ?? 2) : (1-k);
        const color = p.shape==='fire' ? mix([1,.95,.7], p.color, Math.min(1, k*8)).map(v => v*(1-k*.6)) : p.hot ? mix(p.hot.map(v => v*.6), p.color, Math.min(1, age*1.4)) : p.color;
        if (p.shape === 'spark') {
            const vel = p.v.map((v, i) => v*(d ? Math.exp(-d*age) : 1) - (i===2 ? p.g*age : 0));
            out.beams.push({from: at, to: at.map((v, i) => v - vel[i]*.02), width: p.size[0]*(.55-.35*k), color, alpha: fade, style: 0});
        } else out.sprites.push({at, size: p.size[0] + (p.size[1]-p.size[0])*Math.sqrt(k), color, alpha: p.alpha*fade, shape: p.shape, add: !!p.add, room: p.room, seed: p.t*13.7 + p.at[0]});
    }
    for (const s of tl.shots) {
        const w = s.gun ?? weapons[s.weapon], age = t - s.fire;
        if (age < -0.001 || t > s.impact + .25) continue;
        const tip = live.get(s.from) ?? s.from;
        if (age < .07 && visible(tip[2]) && !w.throw && w.kind !== 'slash') out.sprites.push({at: tip, size: w.kind==='bullet' ? 10 : 16, color: w.color, alpha: 1-age/.07, shape: 'star', add: true, seed: s.fire*31});
        if (t > s.impact) {
            if (w.kind==='laser' && visible(tip[2]) && t < s.impact + .18) out.beams.push({from:tip, to: s.to, width: 2.5*(1-(t-s.impact)/.18), color: w.color, alpha: 1, style: 1});
            continue;
        }
        const from = ['laser','arc','web','psi'].includes(w.kind) ? tip : s.from;
        const k = Math.max(0,age) / Math.max(.001, s.impact - s.fire);
        let head = mix(from, s.to, k);
        if (s.lob) head[2] += Math.sin(k*Math.PI) * s.lob;
        if (!visible(head[2])) continue;
        const dir = s.to.map((v, i) => v - from[i]), dl = Math.hypot(...dir) || 1;
        // A trail must not start behind the muzzle.
        const tail = len => head.map((v, i) => v - dir[i]/dl*Math.min(len, k*dl));
        if (w.throw || w.ammo) out.items.push({icon: w.ammo ?? w.icon, at: head, dir, roll: w.throw ? age*13 : w.kind==='pod' ? age*7 : 0});
        flying[w.kind](out, {w, s, t, k, from, to: s.to, head, tail, step: dir.map(v => v/dl)});
        // Every round lights what it passes, back along its trail.
        if (w.speed) out.lights.push({at: head, color: w.color, power: 1.2, tail: tail(w.tracer ?? 44).map((v, i) => v-head[i])});
    }
    // Missile smoke trails are evaluated from the shot, not stored.
    for (const s of tl.shots) {
        const w = s.gun ?? weapons[s.weapon];
        if (w.kind !== 'missile' || t<s.fire || t>s.impact+2.2) continue;
        const from = s.from;
        // A short flight leaves fewer puffs, so they never stack up solid.
        const count = Math.max(4, Math.min(24, Math.round(length(from, s.to)/9)));
        for (let j = 0; j < count; j++) {
            const born = s.fire + (s.impact - s.fire) * j/count, age = t - born;
            if (age < 0 || age > 2.2) continue;
            const at = mix(from, s.to, j/count);
            const seen = visible(at[2]);
            at[2] += age*7;
            if (seen) out.sprites.push({at, size: (5 + age*9)*w.size, color: [.66,.65,.63], alpha: .36*(1-age/2.2)*Math.min(1, age*12), shape: 'smoke', add: false, seed: j + s.fire});
        }
    }
    for (const b of tl.debris) {
        const age = t - b.t;
        if (age < 0) continue;
        const a = Math.min(age, b.land);
        const at = [b.at[0]+b.v[0]*a, b.at[1]+b.v[1]*a, Math.max(b.rest, b.at[2]+b.v[2]*a-.5*b.g*a*a)];
        if (age > b.land) at[2] = b.rest + b.size[2]*.5;
        if (!visible(at[2])) continue;
        const spin = b.spin.map(s => s*a);
        out.boxes.push({part: b.part, at, half: b.size, euler: spin, color: b.color, glow: Math.max(0, 1-age*1.2)*.5});
    }
    for (const l of tl.lights) {
        const age = t - l.t;
        const at = live.get(l.at) ?? l.at;
        if (age < 0 || age > l.life || !visible(at[2])) continue;
        const k = age / l.life, rise = Math.min(.1, .04/l.life);
        out.lights.push({at, color: l.color, tail: l.tail, power: l.power * (k < rise ? k/rise : (1-k)*(1-k)*1.1)});
    }
    for (const bl of tl.blasts) {
        const age = t - bl.t;
        if (age >= 0 && age < .6 && visible(bl.at[2])) out.shake = Math.max(out.shake, bl.radius/80 * (1-age/.6));
    }
    for (const s of tl.scorch) {
        const age = t - s.t;
        if (age >= 0 && visible(s.at[2])) out.scorch.push({at: s.at, radius: s.radius, power: s.power, heat: Math.max(0, 1-age/3.5)});
    }
    for (const a of tl.acts) {
        const age = t - a.t;
        const at = live.get(a.at) ?? a.at;
        if (age >= 0 && age <= a.life && visible(at[2])) a.draw(age, out, at);
    }
    out.lights.sort((a, b) => b.power - a.power).splice(8);
    return out;
}
