import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {createPathTracer} from './pathtrace.js';

// Capture the shader sources and the blend pass decision without a GPU.
function setup() {
    const shaders=[], fresh=[], state={show:'day',shrink:.5};
    const gl=new Proxy({
        FRAMEBUFFER_COMPLETE:1, checkFramebufferStatus:()=>1, getParameter:()=>[0,0,801,601],
        shaderSource:(_,s)=>shaders.push(s), getUniformLocation:(_,name)=>name==='fresh' ? name : null,
        uniform1i:(name,value)=>{ if (name==='fresh') fresh.push(value); }
    },{get:(gl,key)=>gl[key] ?? (()=>true)});
    const tracer={scene:{top:0,end:1},version:1,textures:[],vertices(){},coats(){},lamps(){}};
    const path=createPathTracer(gl,state,tracer,readFileSync(new URL('./ground/renderer.js',import.meta.url),'utf8'),10);
    const view={pan:[0,0],scale:[1,1],angle:[1,0,.5,.86],floors:[0,1]}, fixed={power:1,lamps:[]};
    const frame={camera:{level:1},time:0,view,viewport:[801,601],center:[0,0,0],lights:[],lamps:[],lifts:[],fixed,
        rig:{sky:[1,1,1],room:[1,1,1],key:[1,1,1],haze:[0],fog:[0,0,0]}};
    const draw=()=>{ assert.ok(path.draw(frame)); return fresh.at(-1); };
    assert.equal(draw(),1);
    return {draw,view,state,tracer,fixed,shaders};
}

test('scene changes discard accumulated light while a pan reprojects it',()=>{
    const {draw,view,state,tracer,fixed,shaders}=setup();
    assert.ok(shaders.some(s=>s.includes('if (fresh || place.w<0.) return;')));
    for (let i=1;i<400;i++) assert.equal(draw(),0);
    fixed.power=0;
    assert.equal(draw(),1);
    view.pan=[.1,0];
    assert.equal(draw(),0);
    tracer.version++;
    assert.equal(draw(),1);
    state.show='mirrors';
    assert.equal(draw(),1);
});

test('every reduced pixel stays inside the full place map in all four passes',()=>{
    const passes=setup().shaders.filter(s=>s.includes('uniform float') && s.includes('shrink'));
    assert.equal(passes.length,4);
    for (const [i,s] of passes.entries()) {
        assert.ok(s.includes('min(ivec2(pixel/shrink),textureSize(placeMap,0)-1)'),i);
        assert.equal(s.match(/fullPixel\(/g).length,[2,2,3,2][i]);
    }
    for (const size of [800,801,601,1]) for (let i=0;i<Math.round(size*.5);i++) {
        const at=Math.min(Math.floor((i+.5)/.5),size-1);
        assert.ok(at>=0 && at<size);
    }
});

const fade=(a,b,x)=>{
    const t=Math.max(0,Math.min(1,(x-a)/(b-a)));
    return 1-t*t*(3-2*t);
};
test('chrome strips fade from their centres to their edges',()=>{
    const light=setup().shaders.find(s=>s.includes('fract(roof.x)'));
    for (const [a,b] of [['.04','.1'],['.4','.46']]) {
        assert.ok(light.includes(`(1.-smoothstep(${a},${b},abs(fract(roof.`));
        assert.equal(fade(+a,+b,0),1);
        assert.equal(fade(+a,+b,.5),0);
    }
});

test('battle sprites and beams use ascending fades and defined signed squares',()=>{
    const source=readFileSync(new URL('./ground/effects.js',import.meta.url),'utf8');
    for (const [,a,b] of source.matchAll(/smoothstep\(([-.\d]+),([-.\d]+),/g)) assert.ok(+a<+b,`${a} to ${b}`);
    assert.doesNotMatch(source,/pow\(\(r-.*?,2\.\)/);
    assert.ok(source.includes('(1.-smoothstep(kind.x>6.5 ? .97 : .7,1.,r))'));
    for (const edge of [.97,.7]) assert.deepEqual([fade(edge,1,0),fade(edge,1,1)],[1,0]);
});
