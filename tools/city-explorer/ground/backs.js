// The original draws a tile from one side only, lit from the left. Its east side is
// then in shade, often down to black, and its edges carry an outline. Neither
// belongs on the sides that the original never showed. This file paints a second
// picture of a sprite for them: the same material, with shade and outline replaced by
// the paint of the lit side.
//
// Vertices of an unseen side carry BACK on top of their U. The last row of the atlas
// then names the picture to read: texel N holds the number of sprite N's back, five
// bits a channel, so that it survives the reduced atlas. Sprites without a back name
// themselves. BORROWED is added where the back is the picture of another tile, which
// shows the seen sides at other places.
export const BACK = 1024;
const W = 49, H = 65, N = W*H;
const TOP = 1, SOUTH = 2, EAST = 3;
// Marks the row for readers that may get an atlas from before it.
const MAGIC = 0x2a55, BORROWED = 0x4000;

// Which side of the voxels each texel of the sprite shows.
export function facing(bits) {
    const side = new Uint8Array(N), near = new Float32Array(N).fill(-1);
    const solid = (x, y, z) => x < 24 && y < 24 && z < 20 && (bits[(x+24*y+576*z) >> 3] >> ((x+24*y+576*z)&7)) & 1;
    const put = (x, y, z, which) => {
        const u = Math.floor(24+x-y), v = Math.floor(40+(x+y)/2-2*z), i = v*W+u, d = x+y+z;
        if (u >= 0 && u < W && v >= 0 && v < H && d > near[i]) { near[i] = d; side[i] = which; }
    };
    const steps = [.25, .75];
    for (let z = 0; z < 20; z++) for (let y = 0; y < 24; y++) for (let x = 0; x < 24; x++) {
        if (!solid(x, y, z)) continue;
        for (const [which, open] of [[TOP, !solid(x, y, z+1)], [SOUTH, !solid(x, y+1, z)], [EAST, !solid(x+1, y, z)]]) {
            if (!open) continue;
            for (const a of steps) for (const b of steps)
                put(which === EAST ? x+1 : x+a, which === SOUTH ? y+1 : y+(which === TOP ? b : a), which === TOP ? z+1 : z+b, which);
        }
    }
    // Voxels make a diagonal face of narrow steps, which show the two sides in turn. The
    // art paints one face there.
    const plain = side.slice();
    for (let i = 0; i < N; i++) if (plain[i] > TOP) {
        let turns = 0, last = 0;
        for (let x = Math.max(0, i%W-3); x < Math.min(W, i%W+4); x++) {
            const here = plain[i-i%W+x];
            if (here <= TOP) continue;
            if (last && here !== last) turns++;
            last = here;
        }
        if (turns > 1) side[i] = SOUTH;
    }
    return side;
}

// Hand the nearest seed to every texel, and how many steps away it is.
function nearest(seeds) {
    const from = new Int32Array(N).fill(-1), steps = new Uint8Array(N), queue = [];
    for (let i = 0; i < N; i++) if (seeds(i)) { from[i] = i; queue.push(i); }
    for (let k = 0; k < queue.length; k++) {
        const i = queue[k], x = i%W;
        for (const j of [x ? i-1 : -1, x < W-1 ? i+1 : -1, i-W, i+W])
            if (j >= 0 && j < N && from[j] < 0) { from[j] = from[i]; steps[j] = steps[i]+1; queue.push(j); }
    }
    return {from, steps};
}

// The largest square of good paint on each side, to repeat where there is none. Rows
// follow the slope of the side in the art. Every second copy is mirrored, so that
// the joins don't show. A side without such a square takes that of the other, unless
// they are of different material.
function swatch(good, kind, apart) {
    const slope = {[SOUTH]: .5, [EAST]: -.5}, place = (side, s, t) => {
        const y = t+Math.floor(s*slope[side])+12;
        return s >= 0 && s < W && y >= 0 && y < H ? y*W+s : -1;
    };
    const found = [SOUTH, EAST].map(side => {
        let best = {side, size: 3};
        const size = new Uint8Array(W*(H+24));
        for (let t = 1; t < H+12; t++) for (let s = 1; s < W; s++) {
            const i = place(side, s, t-12), at = t*W+s;
            if (i < 0 || !good(i) || kind[i] !== side) continue;
            size[at] = Math.min(16, 1+Math.min(size[at-1], size[at-W], size[at-W-1]));
            if (size[at] > best.size) best = {side, size: size[at], s: s-size[at]+1, t: t-12-size[at]+1};
        }
        return best;
    });
    if (found.every(({size}) => size < 6)) return null;
    const fold = (v, size) => {
        const m = (v%(2*size)+2*size)%(2*size);
        return m < size ? m : 2*size-1-m;
    };
    return (i, side) => {
        const x = i%W, y = Math.floor(i/W), own = side === EAST ? EAST : SOUTH;
        const mine = found[own-SOUTH];
        if (apart && mine.size < 6) return -1;
        const best = mine.size > 5 ? mine : found[EAST-own];
        const t = y-Math.floor(x*slope[own])-12, s = own === best.side ? x : 47-x;
        return place(best.side, best.s+fold(s-best.s, best.size), best.t+fold(t-best.t+(own === best.side ? 0 : 24), best.size));
    };
}

// The back of one sprite as palette numbers, or null when its front will do.
export function backPicture(image, side, palette) {
    const light = Float32Array.from({length: 256}, (_, i) => .3*palette[3*i]+.59*palette[3*i+1]+.11*palette[3*i+2]);
    const painted = i => image[i] !== 0;
    const around = i => [i%W ? i-1 : -1, i%W < W-1 ? i+1 : -1, i-W, i+W < N ? i+W : -1];
    // Every second texel of a cast shadow is black, and the rest are clear.
    const dither = Uint8Array.from(image, (c, i) => c && light[c] < 12 && around(i).filter(j => j < 0 || !painted(j)).length > 2);
    const shown = i => painted(i) && !dither[i];
    const {from: label} = nearest(i => side[i] > 0);
    const kind = Uint8Array.from(image, (_, i) => label[i] < 0 ? 0 : side[label[i]]);
    // Light of the surroundings on the same side, so that fine texture stays.
    const mean = new Float32Array(N), groups = [[], [], [], []];
    for (let i = 0; i < N; i++) if (shown(i)) {
        let sum = 0, n = 0;
        for (let y = -4; y < 5; y++) for (let x = -4; x < 5; x++) {
            const j = i+y*W+x;
            if (i%W+x < 0 || i%W+x >= W || j < 0 || j >= N || !shown(j) || kind[j] !== kind[i]) continue;
            sum += light[image[j]];
            n++;
        }
        mean[i] = sum/n;
        groups[kind[i]].push(mean[i]);
    }
    const level = groups.map(g => g.length < 24 ? 0 : g.reduce((a, b) => a+b)/g.length);
    // A sliver of a side can't speak for the other one.
    for (const [a, b] of [[SOUTH, EAST], [EAST, SOUTH]]) if (groups[a].length < .3*groups[b].length) level[a] = 0;
    const lit = level[SOUTH] >= level[EAST] ? SOUTH : EAST;
    if (!level[lit]) return null;
    const sorted = groups[lit].sort((a, b) => a-b), full = sorted[Math.floor(.7*sorted.length)];
    const shaded = SOUTH+EAST-lit;
    // A cut end or a lining can be of another material than the side next to it.
    const hue = side => {
        const sum = [0, 0, 0];
        let n = 0;
        for (let i = 0; i < N; i++) if (kind[i] === side && mean[i] > .5*full) {
            n++;
            for (let k = 0; k < 3; k++) sum[k] += palette[3*image[i]+k];
        }
        const all = sum[0]+sum[1]+sum[2];
        return {n, share: sum.map(v => v/all)};
    };
    const here = hue(shaded), there = hue(lit);
    const other = here.n > 40 && Math.hypot(...here.share.map((v, k) => v-there.share[k])) > .1;
    // Dark for this material: a wide patch of shade, or a line along an edge. Texture
    // has dark gaps too, and keeps them.
    const bad = Uint8Array.from(image, (c, i) => {
        if (!c) return 0;
        if (dither[i]) return 1;
        const edge = around(i).some(j => j < 0 || !painted(j) || dither[j] || kind[j] !== kind[i]);
        return edge && light[c] < .55*full || mean[i] < .42*full ? 1 : 0;
    });
    // An outline can be two texels wide.
    for (const i of Array.from(bad.keys()).filter(i => painted(i) && !bad[i] && light[image[i]] < .55*full && around(i).some(j => j >= 0 && bad[j]))) bad[i] = 1;
    // Repairing a side that is dark all over would leave a patchwork.
    const flawed = which => {
        let holes = 0, area = 0;
        for (let i = 0; i < N; i++) if (painted(i) && kind[i] === which) { area++; holes += bad[i]; }
        return holes/area;
    };
    const dim = !other && level[shaded] < (flawed(shaded) > .12 ? .95 : .7)*level[lit], poor = flawed(lit) > .4;
    // Some shapes are larger than their art, and need paint where it has none.
    let need = 0;
    for (let i = 0; i < N; i++) if (bad[i] || (dim && painted(i) && kind[i] === shaded) || (side[i] && !painted(i))) need++;
    if (need < 6) return null;
    const turned = i => dim && kind[i] === shaded;
    const good = i => shown(i) && !bad[i] && !turned(i) && kind[i] !== TOP;
    const {from, steps} = nearest(good), more = swatch(good, kind, other), out = image.slice();
    // The color of the good paint nearest to its mean. One of middling light can be a
    // rare hue, such as the green rim of a teal pipe.
    const usual = seeds => {
        const colors = image.filter((_, i) => seeds(i)), sum = [0, 0, 0];
        for (const c of colors) for (let k = 0; k < 3; k++) sum[k] += palette[3*c+k];
        const far = c => Math.hypot(...sum.map((v, k) => palette[3*c+k]-v/colors.length));
        return colors.length ? [...new Set(colors)].reduce((a, b) => far(b) < far(a) ? b : a) : undefined;
    };
    const flat = usual(good), plain = other ? [SOUTH, EAST].map(which => usual(i => good(i) && kind[i] === which) ?? flat) : [flat, flat];
    // Without enough paint to repeat, one plain color looks best.
    const cover = i => {
        const j = more ? more(i, kind[i]) : -1;
        return j < 0 ? plain[kind[i] === EAST ? 1 : 0] : image[j];
    };
    const mend = i => {
        const x = i%W, y = (i-x)/W, j = from[i];
        if (steps[i] > 3) return cover(i);
        // Fold the paint next to a small gap over it, which keeps its texture.
        const a = 2*(j%W)-x, b = 2*Math.floor(j/W)-y, k = b*W+a;
        return image[a >= 0 && a < W && b >= 0 && b < H && good(k) ? k : j];
    };
    if (flat === undefined) return null;
    // The mouth of a pipe can fill the lit side. Then one paint has to do for all.
    if (poor && more) return out.map((_, i) => cover(i));
    for (let i = 0; i < N; i++) if ((!painted(i) || bad[i]) && !turned(i)) out[i] = mend(i);
    // The shaded side takes the same place on the lit one, across the middle of the tile.
    if (dim) for (let i = 0; i < N; i++) if (turned(i)) {
        const x = i%W, k = i-x+47-x;
        out[i] = x < 48 && painted(k) && kind[k] === lit ? out[k] : mend(i);
    }
    return out;
}

// Texels of the last row for a full atlas, as RGBA.
export function backRow(backs, borrowed = new Set(), width = 2048) {
    const row = new Uint8Array(4*width), put = (x, n) => row.set([n >> 10 << 3, (n >> 5 & 31) << 3, (n & 31) << 3, 255], 4*x);
    for (let id = 0; id < width-1; id++) put(id, (backs.get(id) ?? id)+(borrowed.has(id) ? BORROWED : 0));
    put(width-1, MAGIC);
    return row;
}

// Sprite and back, for every sprite that has one. Older packs have none.
export function backsOf({width, height, pixels}) {
    const read = x => {
        const i = 4*((height-1)*width+x);
        return pixels[i] >> 3 << 10 | pixels[i+1] >> 3 << 5 | pixels[i+2] >> 3;
    };
    if (read(width-1) !== MAGIC) return [];
    return Array.from({length: width-1}, (_, id) => [id, read(id)%BORROWED]).filter(([id, back]) => back !== id);
}

// For the vertex shader and the ray tracer. backOf() is the number of the picture that an
// unseen side reads, which is the sprite itself in an atlas from before the row.
// shadeOf() is the one for a side that the art shows in baked shade: its east side. The
// original looks from yaw 45. Once the camera has turned past yaw 0 that shade is only a
// black wall, so an object then wears its back there too.
export const backGLSL = `
int backCode(sampler2D atlas, float id) {
    ivec2 last=textureSize(atlas,0)-1;
    ivec3 mark=ivec3(texelFetch(atlas,last,0).rgb*255.+.5)>>3;
    if ((mark.r<<10|mark.g<<5|mark.b)!=${MAGIC}) return int(id);
    ivec3 bits=ivec3(texelFetch(atlas,ivec2(int(id),last.y),0).rgb*255.+.5)>>3;
    return bits.r<<10|bits.g<<5|bits.b;
}
float backOf(sampler2D atlas, float id) { return float(backCode(atlas,id)&${BORROWED-1}); }
float shadeOf(sampler2D atlas, float id, vec3 normal, float turn) {
    if (normal.x<=.3 || turn>=0.) return id;
    int code=backCode(atlas,id);
    return code<${BORROWED} ? float(code) : id;
}`;
