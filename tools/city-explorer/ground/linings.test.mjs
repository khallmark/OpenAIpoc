// CHROMIUM=/path/to/chrome node --test ground/linings.test.mjs
// Made-up rooms: solid blocks lined with walls on the sides the original never drew.
import test from 'node:test';
import assert from 'node:assert/strict';
import {launch, out, serve} from '../audit/browser.mjs';
import {underStep} from './model.js';

test('a full hull block stays square only under a roof that starts beside it', () => {
    const at = (x, y, z) => x+3*(y+3*z), block = at(1, 1, 0);
    assert(!underStep(new Set([block]), block, 3, 3), 'nothing above');
    assert(underStep(new Set([block, at(2, 1, 1)]), block, 3, 3), 'a roof beside it');
    assert(!underStep(new Set([block, at(2, 1, 0), at(2, 1, 1)]), block, 3, 3), 'hull fills the gap');
    assert(!underStep(new Set([at(2, 1, 0), at(0, 2, 1)]), at(2, 1, 0), 3, 3), 'the next row is not beside it');
});

// Runs in the page. Sprites are flat colors: 1 block, 2 and 3 its lining. 167 and 149 are
// a drawn and a hidden bevel in liningSprites, 130 and 133 two sides of a window. The
// last is also the paint of some goods that fill their tile.
async function rooms() {
    const {renderer} = await import('/ground/renderer.js');
    const canvas = document.createElement('canvas');
    canvas.style = 'width:300px;height:220px';
    document.body.append(canvas);
    const gpu = renderer(canvas), gl = canvas.getContext('webgl2'), width = 2048, height = 480;
    const pixels = new Uint8Array(width*height*4), vertices = [];
    const paint = {1:[200,40,40], 2:[40,200,40], 3:[40,200,40], 167:[40,40,200], 149:[200,200,40], 130:[40,40,200], 133:[200,200,40]};
    for (const [id, rgb] of Object.entries(paint))
        for (let y = 0; y < 80; y++) for (let x = 0; x < 64; x++) pixels.set([...rgb, 255], 4*(((id>>5)*80+y)*width+64*(id%32)+x));
    const quad = (points, normal) => {
        for (const i of [0,1,2,0,2,3]) {
            const [x, y, z] = points[i];
            vertices.push(x, y, z, ...normal, 24+x-y, 40+(x+y)/2-2*z);
        }
    };
    const side = (x, y, u, v, normal) => quad([[x,y,0],[u,v,0],[u,v,20],[x,y,20]], normal);
    const mesh = build => {
        const start = vertices.length/8;
        build();
        return {start, count: vertices.length/8-start};
    };
    const box = (w, h) => mesh(() => {
        side(0,0,0,h,[-1,0,0]); side(w,0,w,h,[1,0,0]); side(0,0,w,0,[0,-1,0]); side(0,h,w,h,[0,1,0]);
        quad([[0,0,20],[w,0,20],[w,h,20],[0,h,20]], [0,0,1]);
    });
    // One tooth for each unit along the diagonal, as the collision grid has them.
    const steps = sign => mesh(() => {
        for (let i = 0; i < 24; i++) {
            side(24-i, i, 24-i, i+1, [sign,0,0]);
            side(23-i, i+1, 24-i, i+1, [0,sign,0]);
        }
    });
    const block = box(24, 24), left = box(3, 24), right = box(24, 3), drawn = steps(1), hidden = steps(-1);
    function shade(parts, {finishes=[1,2,3], walls=true, yaw=225, set='51UFO1', w=60, lit=false, z=10, at}={}) {
        const size = [8,8,1];
        gpu.setAtlas({vertices: new Float32Array(vertices), atlas: {width, height, pixels}, set: {id: set}, finishes, tops: []});
        gpu.setMap({size, instances: new Uint16Array(parts.flatMap(([, x, y, sprite, kind]) => [x, y, 0, sprite*8+kind])),
            batches: parts.map(([shape], i) => ({...shape, z: 0, copies: 1, offset: 8*i}))});
        const a = yaw*Math.PI/180, pitch = Math.PI/6, zoom = 4, [x, y] = at.map(v => (v-4)*24*Math.SQRT2);
        gpu.draw({yaw: a, pitch, zoom, x: -(x*Math.sin(a)-y*Math.cos(a))*zoom, y: (-(x*Math.cos(a)+y*Math.sin(a))*Math.sin(pitch)+(z-10)*4/Math.sqrt(3)*Math.cos(pitch))*zoom,
            level: 1, walls, mode: 'model', lit, profile: 'interior'}, null);
        // Count the colors of the upright faces around the middle.
        const data = new Uint8Array(w*w*4), seen = [0,0,0,0];
        gl.readPixels(canvas.width/2-w/2, canvas.height/2-w/2, w, w, gl.RGBA, gl.UNSIGNED_BYTE, data);
        for (let i = 0; i < data.length; i += 4) if (data[i+3]) {
            const [r, g, b] = data.subarray(i, i+3).map((v, _, all) => v > Math.max(...all)/2);
            seen[r && g ? 3 : b ? 2 : g ? 1 : 0]++;
        }
        if (gl.getError()) throw Error('WebGL error');
        return ['block','lining','bevel','own'][seen.indexOf(Math.max(...seen))];
    }
    // The middle of the west and the north face of the block at 4,4, half way up.
    const west = [4, 4.5], north = [4.5, 4], room = [[block,4,4,1,3], [left,4,4,2,1], [right,4,4,3,2]];
    const edge = [[block,0,0,1,3], [left,0,0,2,1], [right,0,0,3,2]];
    // The 3 units of the bare side where the wall that lines the other side ends.
    const ends = [[room.slice(0, 2), {at: [4+1.5/24, 4], w: 4}], [[room[0], room[2]], {at: [4, 4+1.5/24], w: 4}]];
    // A beveled corner between lined blocks, and one the original drew further on.
    const corner = [[hidden,4,4,149,3], [block,5,4,1,3], [right,5,4,3,2], [block,4,5,1,3], [left,4,5,2,1]];
    const sample = [[drawn,1,1,167,3], [block,0,1,1,3], [right,0,2,3,2], [block,1,0,1,3], [left,2,0,2,1]];
    const window = [...corner, ...sample].map(p => p[3]===149 ? p.with(3, 133) : p[3]===167 ? p.with(3, 130) : p);
    // The top of the wall that lines the west side, under goods and under a block.
    const top = {at: [4+1.5/24, 4.5], w: 4, z: 20}, goods = [[block,4,4,133,3], room[1]];
    const seen = {
        west: shade(room, {at: west}), north: shade(room, {at: north}),
        wallsOff: shade(room, {at: west, walls: false}), noFinishes: shade(room, {at: west, finishes: []}),
        edge: [shade(edge, {at: [0,.5]}), shade(edge, {at: [.5,0]})],
        bevel: shade([...corner, ...sample], {at: [4.5,4.5]}),
        alone: shade([corner[0], ...sample], {at: [4.5,4.5]}),
        noSample: shade(corner, {at: [4.5,4.5]}),
        window: shade(window, {at: [4.5,4.5]}),
        elsewhere: shade([...corner, ...sample], {at: [4.5,4.5], set: '40SPAWN'}),
        ends: ends.map(([parts, view]) => shade(parts, view)),
        beside: [shade(room.slice(0, 2), {at: west}), shade([room[0], room[2]], {at: north})],
        tops: [shade(goods, top), shade(room.slice(0, 2), top)],
    };
    // The ray tracer must agree. It only traces the Dynamic lighting.
    const state = {path: true, show: 'day', stage: 0, shrink: 1, samples: 4, clock: 0, fail: why => { throw Error(why); }};
    gpu.setLab((await import('/lab.js')).groundLab(state));
    const traced = (parts, view) => shade(parts, {...view, lit: true});
    seen.traced = {
        both: [traced(room, {at: west}), traced(room, {at: north})],
        ends: ends.map(([parts, view]) => traced(parts, view)),
        beside: [traced(room.slice(0, 2), {at: west}), traced([room[0], room[2]], {at: north})],
        tops: [traced(goods, top), traced(room.slice(0, 2), top)],
    };
    return seen;
}

test('the far sides of a lined room show the lining', async () => {
    const server = await serve(out);
    let page;
    try {
        page = await launch({width: 300, height: 220});
        await page.go(server.url+'/audit/');
        assert.deepEqual(await page.run(`(${rooms})()`), {
            west: 'lining', north: 'lining',
            // Without its walls, or in a pack that names no finishes, the block shows itself.
            wallsOff: 'block', noFinishes: 'block',
            // There is no room beyond the map.
            edge: ['block', 'block'],
            // A bevel takes the corner that the original drew, but only in a lined room that has one.
            bevel: 'bevel', alone: 'own', noSample: 'own',
            // A window, or a bevel in a set without such linings, keeps its own material.
            window: 'own', elsewhere: 'own',
            // A wall lines its own side of the block. Its end doesn't show on the other.
            ends: ['block', 'block'], beside: ['lining', 'lining'],
            // A wall keeps its top against goods, but not in a block.
            tops: ['lining', 'block'],
            traced: {both: ['lining', 'lining'], ends: ['block', 'block'], beside: ['lining', 'lining'], tops: ['lining', 'block']},
        });
    } finally {
        await page?.close();
        server.close();
    }
});
