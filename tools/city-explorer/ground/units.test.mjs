// CHROMIUM=... node --test ground/units.test.mjs
// A soldier or gun whose GLB is late or missing is not drawn, and nothing else is drawn for it. A fight waits for its weapons.
import test from 'node:test';
import assert from 'node:assert/strict';
import {serve, launch, out} from '../audit/browser.mjs';
import {danceBattle, finale} from './units.js';

test('humans and aliens trade six-second turns before a shared victory freeze', () => {
    assert.deepEqual(danceBattle(3, false), [['breakbeat', 3, 1]]);
    assert.equal(danceBattle(3, true)[0][0], 'salute');
    assert.deepEqual(danceBattle(9, true), [['power', 3, 1]]);
    assert.equal(danceBattle(9, false)[0][0], 'salute');
    for (const alien of [false, true]) {
        assert.deepEqual(danceBattle(14, alien), [['victory', 1.5, 1]]);
        assert.deepEqual(danceBattle(16, alien), danceBattle(0, alien));
        for (const t of [6, 12, 16]) assert.equal(danceBattle(t, alien)[0][2], 1);
        assert.deepEqual(danceBattle(15.875, alien).map(step => step[2]), [.5, .5]);
    }
});

test('the alien wings mirror the salute, hit one pose for four beats and loop together', () => {
    assert.deepEqual(finale(.5, true), [['salute', 1.5, 1]]);
    assert.deepEqual(finale(.5, false), [['salute', .5, 1]]);
    for (const left of [true, false]) {
        for (const t of [3.5, 4, 5, 5.49]) assert.deepEqual(finale(t, left), [['victory', 1.5, 1]]);
        assert.deepEqual(finale(6, left), finale(0, left));
        for (const t of [1.875, 5.875]) assert.deepEqual(finale(t, left).map(step => step[2]), [.5, .5]);
    }
});

// Runs in Chromium with the real files. `gate` decides what a GLB's request gets.
async function scenario() {
    document.head.append(Object.assign(document.createElement('script'), {type:'importmap', textContent:'{"imports":{"three":"/characters/three.module.min.js"}}'}));
    const web = window.fetch, said = [];
    let gate = async () => true, listed = null;
    window.fetch = async (url, ...rest) => {
        const id = String(url).match(/glb\/(.+)\.glb$/)?.[1];
        if (listed && String(url).endsWith('checklist.json')) return Response.json((await (await web(url)).json()).filter(listed));
        return id && !await gate(id) ? new Response('', {status: 503}) : web(url, ...rest);
    };
    console.warn = (...args) => said.push(args.map(a => a?.message ?? a).join(' '));
    const [{openUnits}, {groundShot}, {rigs}] = await Promise.all([import('/ground/units.js'), import('/playground/ground.js'), import('/ground/renderer.js')]);
    const gl = document.querySelector('canvas').getContext('webgl2'), draw = gl.drawElements.bind(gl);
    let calls = 0;
    gl.drawElements = (...args) => { calls++; draw(...args); };
    const map = {size:[5,1,1], instances:[0,1,2,3,4].flatMap(x => [x,0,0,0])};
    // Draws one shooter in mid shot. The box list is what the older stand-ins filled.
    function shoot(units, alien, weapon) {
        const shot = groundShot(map, null, alien, weapon, [12,12,2], [104,12,11], [9,0,9]), boxes = [];
        const {units: people} = shot.frame(shot.impact/2);
        calls = 0;
        units.fight({units: people, items: []}, {rig: rigs.interior, hazy: false, front: 0, angle: [.7,.7,.5,.866], scale: [.01,.01], pan: [0,0], center: [60,12,10], spots: []}, boxes);
        return [people.length, calls, boxes.length];
    }
    const loaded = (test, ms = 60000) => new Promise((done, fail) => {
        const end = performance.now()+ms, look = () => test() ? done() : performance.now() > end ? fail(Error('Timed out')) : setTimeout(look, 50);
        look();
    });
    const result = {said};

    // A fight waits for all of its weapons, whether a file fails or the list lacks one.
    const refused = () => openUnits(gl, () => {}).then(() => 'opened', e => e.message);
    gate = async id => id!=='m4000';
    result.failedGun = await refused();
    gate = async () => true;
    listed = r => r.art!=='item7';
    result.unlistedGun = await refused();
    listed = null;

    // One item from the panel does not hold up the rest.
    gate = async id => id!=='megapol-stun-grapple' && id!=='anthropod';
    let units = await openUnits(gl, () => {});
    result.armed = shoot(units, false, 'm4000');
    units.equip('stun', {icon: 25});
    await loaded(() => said.length);
    result.missingGun = shoot(units, false, 'stun');
    shoot(units, true, 'm4000');
    await loaded(() => said.length > 1);
    result.missingAlien = shoot(units, true, 'm4000');

    // A file that failed is asked for again. This time it is only late.
    let open, redrawn = 0;
    const late = new Promise(done => { open = done; });
    gate = async id => id!=='anthropod' || (await late, true);
    units = await openUnits(gl, () => redrawn++);
    result.lateAlien = shoot(units, true, 'm4000');
    open();
    await loaded(() => redrawn);
    result.alien = shoot(units, true, 'm4000');
    // The last placement matrix sent to the GPU is the held gun's. Compare its
    // actual muzzle to the shot and flash, including pitch and recoil on seek.
    const {T, load, indexBarrel} = await import('/models/stage.js');
    const {arsenal, alienItems} = await import('/ground/arsenal.js');
    const rows = await (await fetch('/models/checklist.json')).json();
    const program = gl.getParameter(gl.CURRENT_PROGRAM), place = gl.getUniformLocation(program, 'place');
    result.distances = {};
    for (const [id,item] of Object.entries(arsenal)) {
        if (item.throw || item.work || item.kind==='slash') continue;
        await loaded(() => units.equip(id,item));
        const model = rows.find(r=>r.art===`item${item.icon}`).model;
        const gun = await load(model,'/models/glb/');
        const socket = gun.root.getObjectByName('muzzle');
        if (!socket) throw Error(`Missing muzzle on ${model}`);
        const tip = socket.getWorldPosition(new T.Vector3());
        if (id==='autocannon') {
            const rotor = gun.root.getObjectByName('rotor');
            result.cycle = [0, .145, 34/144, 0].map(age => {
                indexBarrel(gun.root, age);
                return [rotor.rotation.z, socket.getWorldPosition(new T.Vector3()).distanceTo(tip)];
            });
        }
        for (const alien of alienItems.includes(id) ? [false,true] : [false]) {
            const distances = result.distances[alien ? `alien/${id}` : id] = [];
            const shot = groundShot(map,null,alien,id,[12,12,2],[104,17,18],units.muzzles);
            for (const r of shot.rounds.reverse()) for (const age of [.035,0]) {
                const frame = shot.frame(r.fire+age);
                units.fight(frame,{rig:rigs.interior, hazy:false, front:0, angle:[.7,.7,.5,.866], scale:[.01,.01], pan:[0,0], center:[60,12,10], spots:[]});
                const actual = tip.clone().applyMatrix4(new T.Matrix4().fromArray(gl.getUniform(program,place)));
                // Older rounds can still be in flight. Check the new round itself, not its glow.
                const points = age ? frame.sprites.filter(s=>s.shape==='star').map(s=>s.at) :
                    item.ammo ? frame.items.map(i=>i.at) : item.kind==='enzyme' ? frame.sprites.filter(s=>s.shape==='orb').map(s=>s.at) :
                    frame.beams.map(b=>b.from);
                distances.push(Math.min(...points.map(p=>actual.distanceTo(new T.Vector3(...p)))));
            }
        }
    }
    return result;
}

test('only loaded library models are drawn', async () => {
    const server = await serve(out);
    let page;
    try {
        page = await launch({width: 200, height: 200, ratio: 1});
        await page.go(server.url+'/audit/');
        const r = await page.run(`(${scenario})()`), nothing = [1, 0, 0];
        assert.equal(r.failedGun, 'The model of item 7 could not be loaded.');
        assert.equal(r.unlistedGun, 'The model of item 7 could not be loaded.');
        assert(r.armed[1] > r.missingGun[1] && r.missingGun[1] > 0, 'the soldier is drawn without the gun');
        assert.equal(r.missingGun[2], 0, 'no boxes in place of the gun');
        assert.deepEqual(r.lateAlien, nothing, 'nobody stands in while the alien loads');
        assert(r.alien[1] > 0);
        assert.deepEqual(r.missingAlien, nothing, 'nobody stands in for a missing alien');
        assert.match(r.said.join(), /item 25 could not be loaded.*Anthropod could not be loaded/);
        const [start, middle, ready, replay] = r.cycle;
        assert.deepEqual(start, [0, 0]);
        assert.ok(middle[0]>0 && middle[0]<ready[0] && middle[1]===0);
        assert.deepEqual(ready, [Math.PI/4, 0]);
        assert.deepEqual(replay, start);
        for (const [gun, distances] of Object.entries(r.distances))
            assert.ok(distances.length && distances.every(d=>d!==null && d<.0001), `${gun} muzzle distances: ${distances}`);
        assert.deepEqual(page.errors, []);
    } finally {
        await page?.close();
        server.close();
    }
});
