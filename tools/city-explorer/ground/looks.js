// How each kind of weapon and device looks at work in the battlescape.
//
// flying[kind](out, c)   draws a round between muzzle and target,
// firing(tl, shot, c)    adds what the weapon itself does as it goes off,
// landing[hit](c)        adds what the round leaves behind,
// working[device](c)     shows a device in use.
//
// The last three push "acts" on the timeline: {t, life, at, draw(age, out)}.
// An act is a pure function of its age, so any moment can be drawn again.
// Nothing here draws from the random numbers that decide damage.
//
// Colours follow the original art where it has a sprite: the trails in TACP.EXE
// and the hit and gas frames of TACDATA/PTANG.PCK. Its stun gas is green and
// its alien gas purple. It draws no working look for most devices, so those
// are this project's own.
import {RISE, inside} from './battle.js';
import {LOOKS, fieldLight} from '../fields.js';
import {draft} from './burning.js';

const TAU = Math.PI*2;
const clamp = x => Math.max(0, Math.min(1, x));
const smooth = x => { x = clamp(x); return x*x*(3-2*x); };
const mix = (a, b, k) => a.map((v, i) => v + (b[i]-v)*k);
const add = (a, b, k = 1) => a.map((v, i) => v + b[i]*k);
const length = v => Math.hypot(v[0], v[1], v[2]*RISE);
// Repeatable noise from 0 to 1.
const noise = (a, b = 0) => { const s = Math.sin(a*127.1 + b*311.7)*43758.5453; return s - Math.floor(s); };

const sprite = (out, at, size, color, alpha, shape, rest) =>
    alpha > .004 && out.sprites.push({at: rest?.room ? inside(rest.room, at) : at, size, color, alpha, shape, add: true, seed: 0, ...rest});
const beam = (out, from, to, width, color, alpha = 1, style = 1) =>
    alpha > .004 && out.beams.push({from, to, width, color, alpha, style});
// Acts outlive the shot, so the viewer keeps their light apart from its own.
const light = (out, at, color, power, radius = 80, rest) => power > .01 && out.lights.push({at, color, power, radius, act: true, ...rest});
// A shell of ../fields.js round a point, with its light and that of its blows.
// `hits` are { way, t }: a direction with equal axes, and when it was struck.
function shell(out, look, at, radius, {t, power = 1, open = 1, hits = [], shine = 1, ...rest}) {
    const struck = hits.filter(h => h.t <= t && t-h.t < 2).map(h => ({way: h.way, age: t-h.t}));
    const field = {look, time: t, power, open, hits: struck, place: [radius,0,0,0, 0,radius,0,0, 0,0,radius/RISE,0, ...at,1], ...rest};
    out.fields.push(field);
    const glow = fieldLight(field);
    // The whole shell shines, so its light has no hard shadows. A blow is a point.
    if (glow.rest.power*shine > .01) out.lights.push({at, color: look.color, power: glow.rest.power*shine, radius: radius*4.2, act: true, size: radius*.8});
    for (const b of glow.blows) light(out, at.map((v, i) => v+b.way[i]*radius*1.12/(i === 2 ? RISE : 1)), b.color, b.power, radius*5);
}
const act = (tl, t, life, at, draw) => tl.acts.push({t, life, at, draw});

// Two directions across a line, in map units.
function sides(dir) {
    const flat = Math.hypot(dir[0], dir[1]) || 1;
    return [[-dir[1]/flat, dir[0]/flat, 0], [0, 0, 1/RISE]];
}

// Lightning from a to b that jumps to a new path thirty times a second.
function lightning(out, a, b, color, {width = .9, reach = 3, alpha = 1, seed = 0, steps = 7}) {
    const way = b.map((v, i) => v-a[i]), [u, v] = sides(way), far = length(way);
    // A short arc has fewer kinks, or it would knot up.
    steps = Math.min(steps, Math.max(2, Math.ceil(far/3)));
    reach *= Math.min(1, far/18);
    let from = a;
    for (let i = 1; i <= steps; i++) {
        const k = i/steps, wild = i === steps ? 0 : reach*Math.sin(k*Math.PI)**.5;
        const to = add(add(mix(a, b, k), u, (noise(seed, i)-.5)*2*wild), v, (noise(seed, i+40)-.5)*2*wild);
        beam(out, from, to, width, color, alpha);
        from = to;
    }
}

const WHITE = [1,.98,.94], BRASS = [.8,.58,.24], ELECTRIC = [.35,.68,1];
const FIRE = [1,.42,.1], STUN = [.16,.62,.3], VENOM = [.56,.24,.55], SLIME = [.2,.95,.25], MIND = [.72,.35,1];

export const flying = {
    bullet(out, {w, head, tail}) {
        beam(out, head, tail(w.tracer), w.width, w.color, 1, 0);
        // Belt-fed rounds burn white at the tip, as in the original trail.
        if (w.tip) beam(out, head, tail(w.tracer*.3), w.width*1.25, w.tip, 1, 0);
    },
    laser(out, {w, from, to}) { beam(out, from, to, 2.2, w.color); },
    // A heavy shell: pale blue at the nose, burning yellow to red behind it.
    shell(out, {w, head, tail, s}) {
        beam(out, head, tail(w.tracer), w.width, w.color, 1, 3);
        beam(out, head, tail(9), w.width*.8, w.tip, 1, 0);
        if (w.hit === 'fire') for (let j = 1; j < 5; j++) sprite(out, tail(j*7), 3.4-j*.45, FIRE, .8-.12*j, 'fire', {seed: s.fire*31+j});
    },
    plasma(out, {w, head, tail, s}) {
        beam(out, head, tail(44), 2.2, w.color, 1, 3);
        sprite(out, head, 6, w.color, .9, 'orb', {seed: s.fire});
    },
    devastator(out, {w, head, tail, s}) {
        beam(out, head, tail(52), 3.4, w.color, 1, 4);
        sprite(out, head, 9, w.color, .9, 'orb', {seed: s.fire});
    },
    disruptor(out, {w, head, tail, s, t}) {
        // The original trail is white with magenta beads.
        beam(out, head, tail(60), 2.6, [1,.3,.85], 1, 4);
        beam(out, head, tail(60), .8, WHITE, .9, 0);
        sprite(out, head, 9, w.color, 1, 'orb', {seed: s.fire});
        lightning(out, head, tail(26), w.color, {width: .5, reach: 3.5, alpha: .8, seed: Math.floor(t*30)+s.fire});
    },
    // Darts that spit a mist of the toxin.
    toxin(out, {w, head, tail}) {
        beam(out, head, tail(14), 1, w.color, 1, 0);
        for (let j = 0; j < 4; j++) sprite(out, tail(j*6), 3.4+j*1.5, w.color, .8-.18*j, 'glow');
    },
    missile(out, {w, head, tail, t}) {
        const flare = .85+.15*Math.sin(t*90);
        beam(out, tail(4), tail(4+w.flame*flare), 2.6, w.exhaust, 1, 3);
        sprite(out, tail(5), 8*flare, w.exhaust, .8, 'glow');
        sprite(out, tail(8), 5, w.color, .9, 'glow');
    },
    // A tracker dart carries a lamp that blinks.
    dart(out, {w, head, tail, t}) {
        beam(out, head, tail(16), .9, [1,.82,.45], 1, 0);
        sprite(out, head, 4, w.color, Math.sin(t*70) > 0 ? 1 : .2, 'glow');
    },
    arc(out, {w, from, head, t, s}) {
        for (let j = 0; j < 3; j++) lightning(out, from, head, j ? w.color : [.8,.92,1], {width: j ? .7 : 1.1, reach: 2+j*2.4, seed: Math.floor(t*30)+j*17+s.fire});
        sprite(out, head, 8, w.color, 1, 'orb');
    },
    // The net opens as it flies.
    web(out, {w, head, k, from, t}) {
        sprite(out, head, 4+11*k, w.color, 1, 'web', {seed: 1});
        for (let j = 0; j < 4; j++) beam(out, from, add(head, [0, 0, (j-1.5)*4*k]), .35, w.color, .35*(1-k)+.1);
        sprite(out, head, 7, w.color, .3+.1*Math.sin(t*60), 'glow');
    },
    // Two sparks wind around a line that bends space as it goes.
    warp(out, {w, head, tail, step, t}) {
        const [u, v] = sides(step);
        for (let j = 0; j < 9; j++) for (const side of [0, Math.PI]) {
            const a = t*26 - j*.75 + side, at = add(add(tail(j*5), u, Math.cos(a)*3.4), v, Math.sin(a)*3.4);
            sprite(out, at, 3.4-j*.28, side ? w.color : WHITE, .95-j*.1, 'orb');
        }
        sprite(out, head, 9, w.color, .8, 'halo');
        beam(out, head, tail(40), .9, WHITE, .8, 0);
    },
    // A thought has no round. Rings run along the gaze instead.
    psi(out, {w, from, to}) {
        beam(out, from, to, .5, w.color, .25);
    },
    // Everything that is thrown or lobbed is a model. Pods also drip.
    pod(out, {w, head, tail}) {
        sprite(out, head, 7, w.color, .5, 'glow');
        for (let j = 1; j < 6; j++) sprite(out, add(tail(j*5), [0, 0, -j*j*.12]), 2.6-j*.3, w.color, .8-.12*j, 'orb');
    },
    enzyme(out, {w, head, tail, t}) {
        sprite(out, head, 8+Math.sin(t*50), w.color, 1, 'orb');
        for (let j = 1; j < 8; j++) sprite(out, add(tail(j*5), [0, 0, Math.sin(j*2.3+t*20)*1.4]), 5-j*.5, w.color, .75-.09*j, 'glow');
    },
    thrown(out, {w, head}) {
        if (w.lamp) sprite(out, head, 3.4, w.lamp, .8, 'glow');
    },
    slash() {}
};

// What the weapon does as it goes off. `c` has the shooter's feet and yaw.
export function firing(tl, w, {fire, impact, from, to, feet, rand}) {
    const way = to.map((v, i) => v-from[i]), far = length(way) || 1, step = way.map(v => v/far), [side] = sides(step);
    const puff = (count, back, size, life, alpha) => {
        for (let i = 0; i < count; i++) tl.particles.push({t: fire+rand()*.04, life: life*(.7+rand()*.6), at: from,
            v: step.map((v, k) => v*back*(.4+rand()) + (rand()-.5)*14 + (k===2 ? 5 : 0)), g: -6, drag: 3, size: [size*.4, size], color: [.62,.6,.57], alpha, shape: 'smoke'});
    };
    const charge = (before, size, color) => act(tl, fire-before, before+.05, from, (age, out) => {
        const k = clamp(age/before);
        sprite(out, from, size*(1.5-k), color, k*k, 'orb');
        for (let j = 0; j < 6; j++) {
            const a = j/6*TAU + age*9, r = size*1.3*(1-k);
            sprite(out, add(from, [Math.cos(a)*r, Math.sin(a)*r, Math.sin(a*2)*r*.4]), 1.6, color, k, 'glow');
        }
        light(out, from, color, k*.8, 40);
    });
    if (w.casing) {
        // A spent case spins out to the right and stays where it lands.
        const at = add(from, step, -6), v = add(add([0,0,0], side, -(26+rand()*16)), [rand()*8-4, rand()*8-4, 34+rand()*14]), g = 260;
        const land = (v[2]+Math.sqrt(v[2]**2+2*g*Math.max(0, at[2]-feet)))/g;
        tl.debris.push({t: fire+.02, land, at, v, rest: feet, g, size: [.85*w.casing, .28*w.casing, .28*w.casing], spin: [0, rand()*20, 12+rand()*16], color: BRASS});
        puff(1+Math.round(w.casing), 30, 3+3*w.casing, .5, .28);
    }
    if (w.kind === 'laser') {
        charge(.22, 5, w.color);
        // The air along the beam glows on after the shot.
        act(tl, impact, .55, from, (age, out) => {
            const k = 1-age/.55;
            beam(out, from, to, .5+1.7*k**4, k > .7 ? w.color : mix(FIRE, w.color, k), k*k*.8);
        });
    }
    if (w.charge) charge(w.charge, w.radius ? 7 : 5, w.color);
    if (w.kind === 'missile') {
        // The blast behind the tube, then the smoke of the launch.
        for (let i = 0; i < 16*w.size; i++) tl.particles.push({t: fire+rand()*.05, life: .8+rand()*.9, at: add(from, step, -16), v: step.map((v, k) => -v*(60+rand()*90)+(rand()-.5)*34+(k===2 ? 6 : 0)),
            g: -8, drag: 3.4, size: [3*w.size, 13*w.size], color: [.66,.65,.62], alpha: .5, shape: 'smoke'});
        act(tl, fire, .16, from, (age, out) => {
            const k = 1-age/.16;
            beam(out, add(from, step, -14), add(from, step, -14-20*w.size), 4*w.size, FIRE, k, 3);
            sprite(out, add(from, step, -15), 12*w.size, [1,.7,.35], k, 'glow');
        });
    }
    if (w.kind === 'arc') act(tl, impact, .4, from, (age, out) => {
        // The current holds for a moment before it lets go.
        const n = Math.floor(age*30);
        if (n%5 !== 3) for (let j = 0; j < 2; j++) lightning(out, from, to, j ? w.color : [.8,.92,1], {width: 1-j*.4, reach: 3+j*2, seed: n+j*31, alpha: 1-age/.45});
        light(out, mix(from, to, .5), w.color, 1.4*(1-age/.4), 80);
    });
    if (w.kind === 'psi') act(tl, fire, 1.5, from, (age, out) => {
        for (let j = 0; j < 7; j++) {
            const k = age/.6 - j*.2;
            if (k < 0 || k > 1) continue;
            sprite(out, mix(from, to, k), 4+7*k, j%2 ? w.color : [1,.6,.95], .9*Math.sin(k*Math.PI)**.5, 'halo');
        }
    });
    if (w.kind === 'slash') {
        // The blade's path: a hot crescent that cools behind the edge.
        const yaw = Math.atan2(way[1], way[0]), start = [feet, from[2]], reach = w.reach*.8, body = add(from, step, -w.reach*.35);
        act(tl, fire-.12, .42, from, (age, out) => {
            const lead = smooth(age/.16), fade = 1-clamp((age-.14)/.28), n = 20;
            for (let i = 0; i < n; i++) {
                const a = lead - i/n*.75;
                if (a < 0) break;
                const point = k => [body[0]+Math.cos(yaw+1.25-2.5*k)*reach, body[1]+Math.sin(yaw+1.25-2.5*k)*reach, start[1]+6-11*k];
                beam(out, point(a), point(Math.max(0, a-.75/n)), 3.4*(1-i/n), mix(w.color, FIRE, i/n*.6), fade*(1-i/n));
            }
            light(out, from, w.color, 1.6*fade, 70);
        });
    }
}

// Clouds and fires spread along the floor and stop at walls. `c.clip(to)`
// gives the last open point on the way there.
function cloud(c, {color, radius, life, alpha = .38, born = .5, count = 44}) {
    const {tl, t, p, rand, clip} = c, puffs = [];
    for (let i = 0; i < count; i++) {
        const a = rand()*TAU, d = Math.sqrt(rand())*radius;
        const size = radius*(.2+rand()*.26), room = size*.6, reach = d+room, far = clip([p[0]+Math.cos(a)*reach, p[1]+Math.sin(a)*reach, p[2]+2+rand()*9], 0);
        const k = Math.max(0, 1-room/(Math.hypot(far[0]-p[0], far[1]-p[1]) || 1));
        puffs.push({to: [p[0]+(far[0]-p[0])*k, p[1]+(far[1]-p[1])*k, far[2]], wait: rand()*born, size, seed: rand()*90, shade: .45+rand()*.95});
    }
    act(tl, t, life, p, (age, out) => {
        for (const q of puffs) {
            const a = age-q.wait;
            if (a < 0) continue;
            const g = 1-Math.exp(-a*2.6), at = mix(p, q.to, g);
            at[0] += Math.sin(age*.5+q.seed)*2.5;
            at[1] += Math.cos(age*.4+q.seed*2)*2.5;
            sprite(out, at, q.size*(.35+.65*g), color.map(v => v*q.shade), alpha*Math.min(1, a*3)*smooth((life-age)/(life*.4)), 'smoke', {add: false, seed: q.seed, inside: true});
        }
    });
}

// A fire catches, stands burning, then sinks to embers under thicker smoke.
// The smoke climbs to the ceiling, spreads there and stays in the room.
const PUFF = 3.2, PUFFS = 10;
function flames(c, {radius, life, count = Math.round(6+radius*.3)}) {
    const {tl, t, p, rand, clip} = c, spots = [], puffs = [], fade = life*.12;
    const source = noise(p[0]+p[2]*.73,p[1]+t);
    // Fixed roots keep the same neighbours when the camera turns. The cell
    // of a tongue divides a tile, so separate floors and sides of a wall never compete.
    const cell = ([x,y], width) => `${c.floor}:${Math.floor(x/width)}:${Math.floor(y/width)}`;
    for (let i = 0; i < count; i++) {
        // Turning by the golden angle covers the floor without gaps or rows.
        const a = i*2.39996+rand()*.5, d = Math.sqrt((i+rand())/count)*radius, size = (7.6+radius*.25)*(1.1-.6*d/radius)*(.8+rand()*.45), pace = .8+rand()*.5;
        // The edge burns out first.
        const quit = life*(.7-.15*d/radius+rand()*.08), at = clip([p[0]+Math.cos(a)*d, p[1]+Math.sin(a)*d, c.floor+.5]);
        at[2] = c.floor+.5;
        // Nothing burns over a hole.
        if (c.under(at) === c.floor) spots.push({at, cell: cell(at,12), size, seed: 1+i, pace, wait: d/radius*.3, quit, room: c.room(at)});
    }
    const room = c.room(add(p, c.n, 2)), hold = at => inside(room, at);
    for (let i = 0; i < PUFFS; i++) {
        const a = i*2.39996+rand()*.5, d = radius*.35*rand(), far = radius*(.5+rand()*.6);
        const from = hold([p[0]+Math.cos(a)*d, p[1]+Math.sin(a)*d, c.floor+8]);
        const to = hold([p[0]+Math.cos(a)*far, p[1]+Math.sin(a)*far, Math.min(room[2][1]-4, c.floor+46)]);
        // Each blaze keeps two layers of smoke over every two tiles.
        puffs.push({from, to, cell: `${cell(from,48)}:${i%2}`});
    }
    const lamp = [p[0]+c.n[0]*5, p[1]+c.n[1]*5, c.floor+9];
    tl.scorch.push({t, at: [p[0]+c.n[0]*2, p[1]+c.n[1]*2, c.floor+1], radius: radius*1.4, power: .9});
    act(tl, t, life, p, (age, out) => {
        const last = smooth((life-age)/(life*.15)), surge = draft(age, source);
        for (const [i, s] of spots.entries()) {
            if (age < s.wait) continue;
            const left = smooth((s.quit+fade-age)/fade), born = clamp((age-s.wait)*5);
            const seed = noise(s.seed,source), clock = (age-s.wait)*s.pace;
            const heat = .4*surge+.6*draft(clock,seed);
            // `add` sets the order: the silhouettes of all fires, their bodies, their hearts, then embers.
            const tongue = {room: s.room, burnCell: s.cell, cover: born*left, seed: Math.floor(seed*96)+clock*2.1/256};
            const size = s.size*smooth((age-s.wait)/1.1)*left*heat, alpha = Math.min(1, left*3);
            sprite(out, s.at, size, [1,.5,.1], alpha, 'flame', {...tongue, add: 2});
            sprite(out, s.at, size, [1,.5,.1], alpha, 'body', {...tongue, add: 3});
            sprite(out, s.at, size, [1,.8,.2], alpha, 'core', {...tongue, add: 4});
            // Every third tongue throws a lick that climbs, shrinks and goes out.
            if (i%3 === 0) {
                const beat = clock*.95+seed*5, k = beat%1, lick = size*.42*smooth(k*5)*(1-k)**.7;
                const torn = {room: s.room, burnCell: `${cell(s.at,24)}:lick`, cover: born*left, seed: (Math.floor(beat)*29+s.seed*7)%96+clock*2.1/256};
                const over = add(s.at, [Math.sin(beat*2.4)*2.5, Math.cos(beat*1.9)*2.5, size*(1.25+1.1*k)]);
                sprite(out, over, lick, [1,.5,.1], alpha, 'flame', {...torn, add: 2});
                sprite(out, over, lick, [1,.5,.1], alpha, 'body', {...torn, add: 3});
            }
            // An ember leaves the tip, circles in the draught and cools from yellow to red.
            const k = (clock*.55+seed)%1, turn = s.seed*2.4+clock*3.4, swing = 1+7*k;
            sprite(out, add(s.at, [Math.cos(turn)*swing, Math.sin(turn)*swing, s.size*.7+k*(20+16*seed)]), (1.5-1.1*k)*(.35+.65*left),
                mix([1,.8,.3], [1,.16,.03], smooth(k*1.5)), Math.min(1, 6*k)*(1-k)*2*left*born*(.65+.35*Math.sin(clock*23+s.seed*9)), 'orb', {room: s.room, add: 5});
            // Embers lie flat on the floor, with a few coals that still wink.
            sprite(out, s.at, s.size*(.5+.4*noise(s.seed, 2)), [1,.3,.06], (1-left)*last*(.4+.2*Math.sin(age*4*s.pace+s.seed*5)), 'spot', {room: s.room, burnCell: s.cell, cover: 1-left});
            for (let j = 0; j < 3; j++) {
                const a = s.seed*2.4+j*2.1, d = s.size*(.15+.5*noise(s.seed, j+3));
                sprite(out, add(s.at, [Math.cos(a)*d, Math.sin(a)*d, .8]), 1+noise(s.seed, j+7), [1,.42,.08], (1-left)*last*(.5+.5*Math.sin(age*(2+j)*s.pace+s.seed*5+j)), 'orb', {room: s.room, add: 5, burnCell: `${s.cell}:${j}`, cover: 1-left});
            }
        }
        const burn = smooth(age/.5)*smooth((life*.88-age)/(life*.35));
        // Only steady power competes for the eight lamps. Modulate the tint instead.
        const power = smooth(age/.3)*last*(.3+burn*3), pulse = (.3+burn*3*surge)/(.3+burn*3), color = mix([1,.26,.06], [1,.48,.13], burn).map(c => c*pulse);
        if (power <= .01) return;
        // Fires that meet in a room share one lamp, one haze, their smoke and one pool of
        // light on the floor. Then eight lamps light a whole blaze, and it breathes as one.
        let blaze = out.lights.find(l => l.home && length(add(l.home, lamp, -1)) < 44 && length(add(inside(room, l.home), l.home, -1)) < .1);
        if (!blaze) {
            light(out, lamp, [0,0,0], power, 60+radius*1.6, {home: lamp, total: 0, high: 0});
            blaze = out.lights.at(-1);
            blaze.haze = [[1.2,[1,.27,.04],'glow',radius*.4],[1.6,[1,.4,.07],'spot',1],[.55,[1,.2,.03],'fire',radius*.25]].map(([wide, tint, shape, up]) => {
                const s = {at: lamp, size: radius*wide, wide, color: tint, alpha: 0, shape, add: true, seed: 0, room, up, burnCell: cell(p,12), cover: 1};
                out.sprites.push(s);
                return s;
            });
        }
        const share = power/(blaze.total += power);
        blaze.at = mix(blaze.at, lamp, share);
        blaze.color = mix(blaze.color, color, share);
        // The haze goes with the flames. Embers light only the floor they lie on.
        blaze.high += (burn*surge-blaze.high)*share;
        blaze.power = 3.3*(blaze.total/3.3)**(blaze.total > 3.3 ? .3 : 1);
        for (const s of blaze.haze) {
            s.at = [blaze.at[0], blaze.at[1], c.floor+s.up];
            s.alpha = Math.min(.6, .17*blaze.power)*blaze.high;
            s.size = Math.max(s.size, radius*s.wide)*(1+.12*share*(blaze.total > power));
        }
        for (const [j, q] of puffs.entries()) {
            const turn = age/PUFF-j/PUFFS, k = turn-Math.floor(turn), start = age-k*PUFF;
            // Each puff finishes before the fire does.
            if (turn < 0 || start > life-PUFF) continue;
            const late = smooth((start-life*.4)/(life*.2)), side = smooth((k-.15)/.85), up = smooth(k/.5);
            const at = [mix(q.from, q.to, side)[0], mix(q.from, q.to, side)[1], mix(q.from, q.to, up)[2]];
            // The fire lights its underside until it has climbed away or the flames have sunk.
            const color = mix(mix([.13,.12,.125], [.33,.32,.32], late), [1,.34,.07], .85*burn*surge*(1-smooth(k*2)));
            sprite(out, at, 5+radius*.58*Math.sqrt(k), color, (.85+.1*late)*Math.min(1, k*6)*(1-k)**.6, 'smoke',
                {add: false, look: 'fumes', seed: j*7+Math.floor(turn)*3, inside: true, room, burnCell: `${blaze.home}:${q.cell}`, cover: smooth(k*6)*smooth((1-k)*4)});
        }
    });
}

// A flat ring that runs out over the floor.
const wave = (c, {color, radius, life, delay = 0, alpha = 1}) => act(c.tl, c.t+delay, life, c.p, (age, out) => {
    const k = age/life;
    sprite(out, [c.p[0], c.p[1], c.floor+1.2], radius*(.1+.9*Math.sqrt(k)), color, alpha*(1-k), 'ring');
});
const flash = (c, {color, size, life = .18, shape = 'glow', power = 2, room}) => act(c.tl, c.t, life, c.p, (age, out) => {
    const k = 1-age/life;
    sprite(out, c.p, size*(1.25-.5*k), color, k, shape, {room});
    light(out, add(c.p, c.n, 5), color, power*k, 60+size*2);
});
function spray(c, {count, color, speed, life = .5, g = 300, size = 1.3}) {
    const room = c.room(add(c.p, c.n, 2));
    for (let i = 0; i < count; i++) c.tl.particles.push({t: c.t, room, life: life*(.6+c.rand()*.8), at: c.p, v: [0,1,2].map(k => c.n[k]*speed*.5+(c.rand()-.5)*speed+(k===2 ? speed*.35 : 0)), g, size: [size, .4], color, alpha: 1, shape: 'spark', add: true});
}

export const landing = {
    // The laser leaves a spot of molten wall that cools and smokes.
    melt(c) {
        spray(c, {count: 14, color: [1,.62,.2], speed: 150});
        act(c.tl, c.t, 1.6, c.p, (age, out) => {
            const k = 1-age/1.6, at = add(c.p, c.n, .6);
            sprite(out, at, 3+3*k, mix([.9,.12,.02], [1,.85,.4], k*k), k, 'glow');
            sprite(out, at, 1.8, WHITE, k**4, 'orb');
            light(out, add(c.p, c.n, 5), [1,.45,.12], k*k*.9, 36);
        });
    },
    // Armour piercing: a narrow cone of white sparks, straight back.
    pierce(c) {
        spray(c, {count: 26, color: [1,.92,.75], speed: 260, life: .32, size: 1.1});
        flash(c, {color: WHITE, size: 9, life: .1, shape: 'star'});
    },
    fire(c) {
        flash(c, {color: [1,.6,.2], size: 20, power: 3, room: c.room(add(c.p, c.n, 2))});
        spray(c, {count: 24, color: [1,.6,.18], speed: 170, life: .9});
        // A bigger fire has more to burn.
        flames(c, {radius: c.w.spread, life: 4+c.w.spread*.22});
    },
    smoke(c) {
        flash(c, {color: [.8,.78,.74], size: 8, power: .8});
        cloud(c, {color: [.52,.52,.53], radius: c.w.spread, life: 9, alpha: .55, born: 1.6, count: 56});
    },
    stungas(c) {
        flash(c, {color: [.6,1,.65], size: 10, power: 1.2});
        cloud(c, {color: STUN, radius: c.w.spread, life: 7});
        // Pinpricks of current, so it does not read as poison.
        act(c.tl, c.t+.4, 5, c.p, (age, out) => {
            const n = Math.floor(age*14), a = noise(n)*TAU, r = c.w.spread*.7*noise(n, 5), at = [c.p[0]+Math.cos(a)*r, c.p[1]+Math.sin(a)*r, c.floor+4+noise(n, 9)*8];
            lightning(out, at, add(at, [noise(n, 2)*12-6, noise(n, 3)*12-6, noise(n, 4)*6-3]), [.75,1,.85], {width: .5, reach: 2, steps: 4, seed: n, alpha: .9*(1-age/5)});
        });
    },
    aliengas(c) {
        flash(c, {color: [1,.45,.95], size: 10, power: 1.2});
        cloud(c, {color: VENOM, radius: c.w.spread, life: 7});
    },
    // Each toxin splashes, hangs and drips in its own green.
    toxin(c) {
        spray(c, {count: 8, color: c.w.color, speed: 90, life: .6});
        cloud(c, {color: c.w.color.map(v => v*.6), radius: 11, life: 1.6, alpha: .4, born: .1, count: 7});
    },
    shock(c) {
        flash(c, {color: [.75,.9,1], size: 9, shape: 'orb'});
        for (const [delay, radius] of [[0,24],[.12,17]]) wave(c, {color: [.3,.5,1], radius, life: .45, delay});
        act(c.tl, c.t, .8, c.p, (age, out) => {
            for (let j = 0; j < 4; j++) {
                const n = Math.floor(age*24)*5+j, a = noise(n)*TAU;
                lightning(out, c.p, add(c.p, [Math.cos(a)*10, Math.sin(a)*10, (noise(n, 1)-.4)*9]), ELECTRIC, {width: .6, reach: 2, steps: 4, seed: n, alpha: 1-age/.8});
            }
        });
    },
    // The beacon stays on what it hit and calls out.
    beacon(c) {
        const at = add(c.p, c.n, 1);
        spray(c, {count: 5, color: [1,.8,.4], speed: 90, life: .25});
        act(c.tl, c.t, 5, c.p, (age, out) => {
            const k = (age*1.25)%1, on = k < .3 ? 1 : .15;
            sprite(out, at, 3, c.w.color, on, 'orb');
            for (const j of [0, .18]) if (k > j) sprite(out, at, 4+20*(k-j), c.w.color, .8*(1-k)*smooth((5-age)*2), 'halo');
            light(out, add(c.p, c.n, 5), c.w.color, on*.9, 45);
        });
    },
    web(c) {
        const at = add(c.p, c.n, 2);
        flash(c, {color: c.w.color, size: 12});
        act(c.tl, c.t, 3.4, c.p, (age, out) => {
            const left = smooth((3.4-age)/.8), tight = 15-3*smooth(age/.3)+.5*Math.sin(age*18);
            sprite(out, at, tight, c.w.color, left*(.8+.2*Math.sin(age*31)), 'web', {seed: 1});
            sprite(out, at, tight, c.w.color, left*.5, 'halo');
            const n = Math.floor(age*18), a = noise(n)*TAU;
            lightning(out, at, add(at, [Math.cos(a)*9, Math.sin(a)*9, Math.sin(a*3)*6]), WHITE, {width: .5, reach: 1.6, steps: 4, seed: n, alpha: left});
            light(out, add(c.p, c.n, 6), c.w.color, .9*left, 60);
        });
    },
    // Space folds in on the point, then snaps back.
    warp(c) {
        act(c.tl, c.t, .9, c.p, (age, out) => {
            for (let j = 0; j < 3; j++) {
                const k = clamp(age/.5-j*.16);
                if (k > 0 && k < 1) sprite(out, c.p, 26*(1-k)+2, j%2 ? WHITE : c.w.color, k, 'halo');
            }
            if (age > .5) {
                const k = (age-.5)/.4;
                sprite(out, c.p, 6+34*Math.sqrt(k), c.w.color, 1-k, 'halo');
                sprite(out, c.p, 14*(1-k), WHITE, 1-k, 'orb');
            }
            light(out, add(c.p, c.n, 5), c.w.color, age < .5 ? age*3 : 3*(1-(age-.5)/.4), 90);
        });
    },
    psi(c) {
        for (let j = 0; j < 3; j++) wave(c, {color: j%2 ? [1,.55,.95] : MIND, radius: c.w.spread, life: .9, delay: j*.22});
        act(c.tl, c.t, 2.6, c.p, (age, out) => {
            const left = smooth((2.6-age)/.8);
            // Orbiting sparks around the head of whoever is caught.
            for (let j = 0; j < 9; j++) {
                const a = j/9*TAU+age*(j%2 ? 4 : -3), r = 9+2*Math.sin(age*5+j);
                sprite(out, add(c.p, [Math.cos(a)*r, Math.sin(a)*r, 5+3*Math.sin(a*2+age*3)]), 2.2, j%2 ? [1,.6,.95] : MIND, left, 'orb');
            }
            sprite(out, add(c.p, [0, 0, 4]), 12+1.5*Math.sin(age*9), MIND, .4*left, 'dome', {seed: age*2});
            light(out, add(c.p, [0, 0, 6]), MIND, 1.2*left, 75);
        });
    },
    // The pod bursts and its slime runs down.
    slime(c) {
        flash(c, {color: SLIME, size: 14});
        for (let i = 0; i < 26; i++) c.tl.particles.push({t: c.t, life: .5+c.rand()*.7, at: c.p, v: [(c.rand()-.5)*130, (c.rand()-.5)*130, 20+c.rand()*90], g: 320, size: [2.6, 1.2], color: SLIME, alpha: .9, shape: 'orb', add: true});
        const blobs = Array.from({length: 11}, () => [c.clip([c.p[0]+(c.rand()-.5)*26, c.p[1]+(c.rand()-.5)*26, c.floor+1.4]), 3+c.rand()*4]);
        act(c.tl, c.t+.25, 5, c.p, (age, out) => {
            for (const [at, size] of blobs) sprite(out, at, size*(1+.08*Math.sin(age*6+size)), [.06,.4,.08], .85*smooth((5-age)/1.5)*clamp(age*6), 'spot', {add: false});
            light(out, add(c.p, [0, 0, 5]), SLIME, .5*smooth((5-age)/2), 45);
        });
    },
    // The enzyme eats on for a few seconds: rings, bubbles and vapour.
    enzyme(c) {
        flash(c, {color: SLIME, size: 12, shape: 'orb'});
        act(c.tl, c.t, 4, c.p, (age, out) => {
            const left = smooth((4-age)/1.2), k = clamp(age/.5);
            // The original hit is a spiked green ring that opens and thins out.
            sprite(out, c.p, 4+13*k, [.1,.8,.4], 1-k, 'halo');
            for (let j = 0; j < 12; j++) if (k < 1) { const a = j/12*TAU; beam(out, add(c.p, [Math.cos(a)*8*k, Math.sin(a)*8*k, 0]), add(c.p, [Math.cos(a)*15*k, Math.sin(a)*15*k, 0]), .6, SLIME, 1-k); }
            for (let j = 0; j < 14; j++) {
                const b = (age*(1+noise(j)*.8)+noise(j, 2))%1, a = noise(j, 3)*TAU, r = 8*Math.sqrt(noise(j, 4))*clamp(age*2);
                sprite(out, add(add(c.p, c.n, 1), [Math.cos(a)*r, Math.sin(a)*r, b*7]), 1+2.2*b, SLIME, left*(1-b), b > .85 ? 'halo' : 'orb');
            }
            light(out, add(c.p, c.n, 5), SLIME, left*(.8+.2*Math.sin(age*13)), 50);
        });
        cloud(c, {color: [.2,.45,.12], radius: 13, life: 3.4, alpha: .35, born: 1, count: 8});
    },
    // The vortex pulls everything in for a second before it goes off.
    vortex(c) {
        const pull = c.w.fuse;
        act(c.tl, c.t-pull, pull, c.p, (age, out) => {
            const k = age/pull;
            for (let j = 0; j < 44; j++) {
                const b = (k*1.6+noise(j))%1, r = 48*(1-b)*(.5+.5*noise(j, 1)), a = noise(j, 2)*TAU+b*b*7, z = 3+14*noise(j, 3)*(1-b)+4*b;
                const point = (r, a) => [c.p[0]+Math.cos(a)*r, c.p[1]+Math.sin(a)*r, c.floor+z];
                beam(out, point(r, a), point(r*1.16+1, a-.22), .5, j%3 ? c.w.color : WHITE, Math.min(1, k*4)*Math.sin(b*Math.PI));
            }
            sprite(out, c.p, 4+9*k, [.02,0,.05], k, 'smoke', {add: false});
            sprite(out, c.p, 8+8*k, c.w.color, k, 'halo');
            light(out, add(c.p, [0, 0, 6]), c.w.color, 2*k, 80);
        });
    },
    // Shrapnel for the AP grenade, over the usual blast.
    shrapnel(c) { spray(c, {count: 70, color: [1,.88,.6], speed: 520, life: .4, g: 500, size: 1}); },
    // The Devastator throws a pink plume.
    plume(c) {
        act(c.tl, c.t, .8, c.p, (age, out) => {
            const k = age/.8;
            for (let j = 0; j < 9; j++) sprite(out, add(c.p, [(noise(j)-.5)*9, (noise(j, 1)-.5)*9, j*2.6*Math.sqrt(k)]), (9-j*.5)*(1-k*.6), mix([1,.95,.6], [1,.35,.75], clamp(k*2+j*.06)), 1-k, 'fire', {seed: j*5});
        });
    },
    // White burst that breaks up into pink and dark smoke.
    rift(c) {
        flash(c, {color: WHITE, size: 18, shape: 'orb', power: 3});
        cloud(c, {color: [.3,.1,.27], radius: 14, life: 1.5, alpha: .6, born: .1, count: 9});
        act(c.tl, c.t+.05, .7, c.p, (age, out) => {
            for (let j = 0; j < 6; j++) sprite(out, add(c.p, [(noise(j)-.5)*22, (noise(j, 1)-.5)*22, noise(j, 2)*10]), 8*(1-age/.7), [1,.4,.85], 1-age/.7, 'fire', {seed: j*9});
        });
    }
};

// The item itself on the floor, until its fuse runs out.
export function waiting(tl, w, {t, at, rand}) {
    const spin = rand()*TAU, hops = w.hops ?? 0;
    act(tl, t, w.fuse, at, (age, out) => {
        const place = [...at];
        // The Boomeroid skips along the floor before it settles.
        if (hops) { const k = clamp(age/w.fuse*1.15)*hops; place[2] += Math.abs(Math.sin(k*Math.PI))*7*(1-k/(hops+.4)); }
        out.items.push({icon: w.icon, at: place, dir: [Math.cos(spin), Math.sin(spin), 0], roll: hops ? age*16 : 0});
        if (!w.lamp) return;
        // The lamp blinks faster as the time runs out.
        const on = Math.sin(TAU*(2*age+5*age*age/w.fuse)) > 0;
        sprite(out, add(place, [0, 0, 2]), on ? 6 : 2.5, w.lamp, on ? 1 : .4, 'glow');
        if (on) sprite(out, [place[0], place[1], at[2]-.6], 15, w.lamp, .6, 'ring');
        light(out, add(place, [0, 0, 5]), w.lamp, on ? 1 : .1, 45);
    });
}

// A device in use. `c.user` is the wearer's middle, `c.feet` the floor and
// `c.alien` tells whose device it is: each side has its own shields and cloaks.
const lookOf = (c, name) => LOOKS[name][c.alien ? 'alien' : 'xcom'];
// Where on a ball around the wearer something from the target lands.
const facing = c => { const way = c.aim.map((v, i) => (v-c.user[i])*(i === 2 ? RISE : 1)), far = Math.hypot(...way) || 1; return way.map(v => v/far); };
const START = .5;
const ramp = (age, life, rise = .4, end = .6) => smooth(age/rise)*smooth((life-age)/end);
// Something comes in from the target and breaks on a shield.
function incoming(c, color, when, reach, style) {
    const way = c.aim.map((v, i) => v-c.user[i]), far = length(way) || 1, edge = add(c.user, way, reach/far), flight = .35;
    act(c.tl, when-flight, flight, c.user, (age, out) => {
        const head = mix(c.aim, edge, age/flight), tail = mix(c.aim, edge, Math.max(0, age/flight-.3));
        if (style === 'halo') for (let j = 0; j < 3; j++) sprite(out, mix(head, tail, j/2), 7-j, color, 1-j*.25, 'halo');
        else { beam(out, head, tail, 2.4, color, 1, 3); sprite(out, head, 7, color, 1, 'orb'); }
        light(out, head, color, 1.4, 56);
    });
    act(c.tl, when, .5, c.user, (age, out) => {
        // The shell itself shows the blow running round it.
        const k = 1-age/.5;
        sprite(out, edge, 8*k, WHITE, k, 'orb');
        sprite(out, edge, 13, color, k*k*.7, 'glow');
    });
    return edge;
}
// Rings on the floor that find what is around. `spot` marks what they reach.
const spot = (out, at, color, k) => {
    sprite(out, at, 3+2*k, color, k, 'orb');
    sprite(out, at, 7+3*(1-k), color, k*.8, 'halo');
};

export const working = {
    shield(c) {
        const life = 4.2, look = lookOf(c, 'shield'), way = facing(c), hits = [START+1.2, START+2.2].map(t => ({t, way}));
        act(c.tl, START, life, c.user, (age, out) => {
            const t = age+START;
            shell(out, look, c.user, 20, {t, open: ramp(age, life, .8, .7), hits, floor: c.feet});
            // The original shows a struck shield as blue current over a ball.
            const struck = Math.max(0, ...hits.map(h => t < h.t ? 0 : Math.exp((h.t-t)*4))), n = Math.floor(age*20);
            const ball = (a, b) => add(c.user, [Math.cos(a)*Math.cos(b)*20, Math.sin(a)*Math.cos(b)*20, Math.sin(b)*20/RISE]);
            if (struck > .05) for (let j = 0; j < 7; j++) {
                let a = Math.atan2(way[1], way[0]), b = Math.asin(way[2]), from = ball(a, b);
                const da = (noise(n, j)-.5)*1.1, db = (noise(n, j+30)-.5)*1.1;
                for (let i = 0; i < 6; i++) { a += da*.6+(noise(n+i, j+3)-.5)*.5; b += db*.6+(noise(n+i, j+7)-.5)*.4; const to = ball(a, b); beam(out, from, to, .5, look.hot, struck*(1-i/7)); from = to; }
            }
        });
        for (const h of hits) incoming(c, c.alien ? [1,.62,.3] : [1,.55,.85], h.t, 20);
    },
    // A curved wall in front of the user, facing the target.
    barrier(c) {
        const life = 4.4, look = lookOf(c, 'barrier'), way = facing(c), flat = Math.hypot(way[0], way[1]) || 1, hits = [START+1.4, START+2.5].map(t => ({t, way}));
        act(c.tl, START, life, c.user, (age, out) => {
            shell(out, look, c.user, 26, {t: age+START, open: ramp(age, life, .9, .7), hits, floor: c.feet, cap: [way[0]/flat, way[1]/flat, 0, .62]});
        });
        for (const h of hits) incoming(c, [1,.6,.25], h.t, 26);
    },
    cloak(c) {
        const life = 5, look = lookOf(c, 'cloak');
        act(c.tl, START, life, c.user, (age, out) => {
            const veil = smooth((age-.2)/1.1)*smooth((life-.2-age)/1), edge = 4*veil*(1-veil), t = age+START;
            // The game draws a cloaked craft at 95/255; the wearer follows it.
            out.units[0].cloak = {look, veil, time: t, size: 9};
            // The lens closes round the wearer and is then as good as gone.
            if (edge > .01) shell(out, look, c.user, 16, {t, open: smooth(veil/.7), power: .6*edge, shine: 2.4, floor: c.feet});
        });
    },
    // Light gathers, the user is gone, and stands at the target.
    teleport(c) {
        const leave = 1.3, arrive = 1.75, there = c.to;
        const column = (out, at, k, wide) => {
            for (let j = 0; j < 4; j++) beam(out, add(at, [(j-1.5)*2*wide, (1.5-j)*2*wide, 0]), add(at, [(j-1.5)*2*wide, (1.5-j)*2*wide, 19]), 2.4*wide, j%2 ? c.w.color : WHITE, k);
            sprite(out, add(at, [0, 0, 9]), 20*wide, c.w.color, k*.7, 'glow');
            light(out, add(at, [0, 0, 9]), c.w.color, 3.4*k, 100);
        };
        act(c.tl, START, 3.4, c.user, (age, out) => {
            const gather = smooth(age/leave)*(age < leave ? 1 : 0), home = [c.user[0], c.user[1], c.feet];
            const u = out.units[0];
            if (age >= leave) u.at = [there[0], there[1], u.at[2]];
            u.fade = age < leave ? 1-smooth((age-leave+.12)/.12) : smooth((age-arrive)/.15);
            for (let j = 0; j < 30 && gather; j++) {
                const k = (noise(j)+age*.9)%1, a = noise(j, 1)*TAU+age*5, r = (1-k)*22;
                sprite(out, [home[0]+Math.cos(a)*r, home[1]+Math.sin(a)*r, c.feet+2+k*12], 1.8, c.w.color, gather*k, 'orb');
            }
            if (gather) { sprite(out, add(home, [0, 0, 1]), 17*(1.2-gather*.6), c.w.color, gather, 'ring'); light(out, c.user, c.w.color, 1.4*gather, 70); }
            // The place it is going to lights up first.
            if (age < arrive) sprite(out, add(there, [0, 0, 1]), 14, c.w.color, .8*smooth(age/leave), 'ring');
            for (const [at, t] of [[home, leave], [there, arrive]]) { const d = Math.abs(age-t); if (d < .3) column(out, at, (1-d/.3)**2, .4+(1-d/.3)*.6); }
            const after = age-arrive;
            if (after > 0 && after < .7) sprite(out, add(there, [0, 0, 1]), 8+30*Math.sqrt(after/.7), c.w.color, 1-after/.7, 'ring');
        });
    },
    // A fan of sound toward the target; anything that moves answers.
    scanner(c) {
        const life = 5, yaw = Math.atan2(c.aim[1]-c.user[1], c.aim[0]-c.user[0]), far = Math.hypot(c.aim[0]-c.user[0], c.aim[1]-c.user[1]), radius = Math.max(60, far*1.25);
        const angle = Math.floor(((yaw%TAU)+TAU)%TAU*10);
        act(c.tl, START, life, c.user, (age, out) => {
            const on = ramp(age, life, .3, .5), k = (age*.8)%1, since = (k-far/radius+1)%1;
            sprite(out, [c.user[0], c.user[1], c.feet+1], radius, c.w.color, on*.9, 'cone', {seed: angle+Math.min(.98, k)});
            sprite(out, add(c.user, [0, 0, 3]), 5, c.w.color, on*(.4+.4*Math.exp(-k*6)), 'glow');
            if (age*.8 > far/radius) spot(out, [c.aim[0], c.aim[1], c.feet+4], [1,.62,.2], on*Math.exp(-since*3));
            light(out, c.user, c.w.color, on*.6, 60);
        });
    },
    tracker(c) {
        const life = 5.5, radius = 95, marks = [c.aim, add(c.user, [-52, 30, 0]), add(c.user, [24, -60, 0]), add(c.user, [46, 58, 0])];
        act(c.tl, START, life, c.user, (age, out) => {
            const on = ramp(age, life, .3, .5), sweep = (age*2.6)%TAU;
            sprite(out, [c.user[0], c.user[1], c.feet+1], radius, c.w.color, on, 'scan', {seed: sweep});
            for (const m of marks) {
                const a = Math.atan2(m[1]-c.user[1], m[0]-c.user[0]), d = Math.hypot(m[0]-c.user[0], m[1]-c.user[1]);
                if (d > radius) continue;
                const since = (sweep-a+TAU*2)%TAU;
                if (age*2.6 > (a+TAU)%TAU) spot(out, [m[0], m[1], c.feet+3], m === c.aim ? [1,.4,.2] : c.w.color, on*Math.exp(-since*.7));
            }
            light(out, c.user, c.w.color, on*.6, 60);
        });
    },
    // Slow rings that turn from amber to red once they touch an alien.
    detector(c) {
        const life = 5, far = Math.hypot(c.aim[0]-c.user[0], c.aim[1]-c.user[1]), radius = Math.max(70, far*1.2), at = [c.aim[0], c.aim[1], c.feet+8];
        act(c.tl, START, life, c.user, (age, out) => {
            const on = ramp(age, life, .3, .5), found = age*.6 > far/radius;
            for (let j = 0; j < 3; j++) {
                const k = age*.6-j*.33;
                if (k > 0) sprite(out, [c.user[0], c.user[1], c.feet+1], radius*(k%1), found ? [1,.18,.1] : c.w.color, on*(1-k%1), 'ring');
            }
            if (found) {
                const beat = .55+.45*Math.sin(age*14), s = 9;
                // Brackets around the alien.
                for (const [x, y] of [[-1,-1],[1,-1],[1,1],[-1,1]]) for (const z of [-7, 9]) {
                    const p = add(at, [x*s*.7, y*s*.7, z]);
                    beam(out, p, add(p, [-x*4, 0, 0]), .8, [1,.2,.12], on*beat);
                    beam(out, p, add(p, [0, -y*4, 0]), .8, [1,.2,.12], on*beat);
                    beam(out, p, add(p, [0, 0, z > 0 ? -4 : 4]), .8, [1,.2,.12], on*beat);
                }
                light(out, at, [1,.2,.12], on*beat*1.4, 60);
            }
            light(out, c.user, found ? [1,.2,.12] : c.w.color, on*.7, 55);
        });
    },
    mindshield(c) {
        const life = 4.4, head = add(c.user, [0, 0, 5]), look = lookOf(c, 'mind'), hits = [START+1.1, START+1.9, START+2.7].map(t => ({t, way: facing({...c, user: head})}));
        act(c.tl, START, life, c.user, (age, out) => shell(out, look, head, 11, {t: age+START, open: ramp(age, life), hits, shine: 1.4}));
        for (const h of hits) incoming({...c, user: head}, [1,.45,.9], h.t, 11, 'halo');
    },
    heal(c) {
        const life = 3.2;
        act(c.tl, START, life, c.user, (age, out) => {
            const on = ramp(age, life, .3, .8);
            for (let j = 0; j < 14; j++) {
                const k = (noise(j)+age*.55)%1, a = noise(j, 1)*TAU+age*1.4, r = 8+2.5*noise(j, 2);
                sprite(out, [c.user[0]+Math.cos(a)*r, c.user[1]+Math.sin(a)*r, c.feet+1+k*18], 2.6+1.2*noise(j, 3), j%3 ? c.w.color : WHITE, on*Math.sin(k*Math.PI), 'plus');
            }
            const k = (age*.8)%1;
            sprite(out, [c.user[0], c.user[1], c.feet+1], 14, c.w.color, on*.7, 'ring');
            sprite(out, [c.user[0], c.user[1], c.feet+k*17], 11, c.w.color, on*.8*(1-k), 'ring');
            sprite(out, c.user, 15, c.w.color, on*.16, 'glow');
            light(out, c.user, c.w.color, on*1.1, 65);
        });
    }
};
