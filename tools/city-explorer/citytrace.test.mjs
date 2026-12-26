import assert from 'node:assert/strict';
import test from 'node:test';
import {cityLight} from './scene-light.js';
import {skyAndSun} from './citytrace.js';

const shown=c=>c**(1/2.2);

test('a surface facing the sun under the open sky gets the light the viewer gives it', () => {
    for (const hour of [8,12,15,17,19,22]) {
        const light=cityLight(hour,false), {sky,sunTint}=skyAndSun(light,false);
        for (let i=0;i<3;i++) assert.ok(Math.abs(shown(sky[i]+sunTint[i])-(light.sky[i]+light.sunColor[i]))<1e-9,`hour ${hour}, channel ${i}`);
    }
});

test('a white roof in the noon sun stays neutral', () => {
    const light=cityLight(12,false), {sky,sunTint}=skyAndSun(light,false);
    // A flat roof: the whole sky, and the sun by its height.
    const [r,,b]=sky.map((c,i)=>shown(c+sunTint[i]*light.sun[2]));
    assert.ok(r/b>.97 && r/b<1.08,`red to blue is ${r/b}`);
});

test('moonlight is no less blue than in the viewer', () => {
    const light=cityLight(22,false), {sunTint}=skyAndSun(light,false);
    assert.ok(sunTint[2]/sunTint[0]>(light.sunColor[2]/light.sunColor[0])**2.2);
});

test('rain dims the sun and never turns it negative', () => {
    for (const hour of [8,12,17,22]) {
        const dry=skyAndSun(cityLight(hour,false),false), wet=skyAndSun(cityLight(hour,true),false);
        for (let i=0;i<3;i++) assert.ok(wet.sunTint[i]>=0 && wet.sunTint[i]<dry.sunTint[i]);
    }
});

test('the alien sky keeps its own sun', () => {
    const light=cityLight(12,false);
    assert.deepEqual(skyAndSun(light,true).sunTint,light.sunColor.map(c=>c*3.1));
});
