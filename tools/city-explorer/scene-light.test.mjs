import assert from 'node:assert/strict';
import test from 'node:test';
import {cityLight, groundLight, bindNearby} from './scene-light.js';

test('sun follows the shadow projection, including the stationary dusk interval', () => {
    const morning = cityLight(8, false), sunset = cityLight(17, false), night = cityLight(19, false);
    assert.ok(morning.sun[0] < 0 && sunset.sun[0] > 0);
    assert.deepEqual(sunset.sun, night.sun);
    assert.equal(sunset.night, 0);
    assert.equal(night.night, 1);
    assert.ok(night.sunColor[0] < sunset.sunColor[0]);
    assert.ok(Math.abs(sunset.sun[0] / sunset.sun[2] - 2.1 / Math.sqrt(2/3)) < 1e-6);
    assert.deepEqual(cityLight(null, true).toSun, [-1,.5,1]);
    assert.ok(cityLight(12, true).sunColor[0] < cityLight(12, false).sunColor[0]);
});

test('tactical light follows the rig, leaving world positions unscaled until shading', () => {
    const rig = {room:[.6,.7,.8], key:[.35,.25,.2]};
    const frame = groundLight(rig, 1.633, []);
    assert.ok(Math.abs(frame.sun[1]/frame.sun[2] - .46/1.633) < 1e-6);
    assert.ok(frame.sunColor[0] > frame.sunColor[2]);
    assert.ok(frame.sky[2] > frame.sky[0]);
});

test('each program gets only the active lights, including an empty frame after reset', () => {
    const values = new Map(), program = {};
    const gl = {getUniformLocation: (_, name) => name,
        uniform1i: (name, value) => values.set(name, value),
        uniform1f: (name, value) => values.set(name, value),
        uniform3fv: (name, value) => values.set(name, [...value]),
        uniform4fv: (name, value) => values.set(name, [...value])};
    const lights = Array.from({length:10}, (_, i) => ({position:[i,8,12], color:[.25,.5,1], radius:36, intensity:2,
        ...(i===6 && {tail:[-9,4,2]})}));
    bindNearby(gl, program, {rise:1.633, lights});
    assert.equal(values.get('nearbyCount'), 8);
    assert.equal(values.get('nearbyRise'), 1.633);
    assert.deepEqual(values.get('nearbySource[0]').slice(-4), [7,8,12,36]);
    assert.deepEqual(values.get('nearbyColor[0]').slice(-4), [.25,.5,1,2]);
    assert.deepEqual(values.get('nearbyTail[0]').slice(-6), [-9,4,2,0,0,0]);
    bindNearby(gl, program, {rise:1.633, lights:[]});
    assert.equal(values.get('nearbyCount'), 0);
});
