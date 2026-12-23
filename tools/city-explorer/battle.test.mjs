// CHROMIUM=/path/to/chrome node battle.test.mjs, after node pages.mjs scenes _site
// Lights a tower from behind and from the front, then checks that each part of
// a missile hit, the crash and a fire shows when it is due and ends. Before
// that, fires the weapons playground, which must not need the replay opened, and
// draws a struck shield.
import assert from 'node:assert/strict';
import {launch, out, serve} from './audit/browser.mjs';

function battle() {
    const c=cityBattle;
    c.open(1,2,'close',false);
    const at=t=>{ c.seek(t); c.render(); return c.layers; };
    const shown={missile:at(14.3), crash:at(25.1), falling:at(26)};
    // Go back before the towers fell, then keep only the city.
    at(2);
    const s=c.scene, A=s.A, yaw=33*Math.PI/180, reach=A.radius+22;
    for (const k of ['shots','effects','scars','fires','falls','crafts']) s[k].length=0;
    s.ruin.clear();
    const gl=document.querySelector('canvas').getContext('webgl2'), w=gl.drawingBufferWidth, h=gl.drawingBufferHeight;
    // The lower half of the tower's front in this view.
    const [x0,x1,y0,y1]=[.45,.51,.47,.66], data=new Uint8Array(w*h*4);
    function pixels(side) {
        s.draw=side ? (t,sprite,streak,lights)=>lights.push([A.x+Math.cos(yaw)*reach*side,A.y+Math.sin(yaw)*reach*side,A.low+30,150,[1.6,.9,.35]]) : null;
        at(2);
        gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,data);
        if (gl.getError()) throw Error('WebGL error in a City battle');
        return data.slice();
    }
    const dark=pixels(0), lit=side=>{
        const p=pixels(side);
        let n=0;
        for (let y=Math.ceil(y0*h);y<y1*h;y++) for (let x=Math.ceil(x0*w);x<x1*w;x++) if ([0,1,2].some(k=>Math.abs(p[4*(y*w+x)+k]-dark[4*(y*w+x)+k])>3)) n++;
        return n;
    };
    const face={same:lit(0), behind:lit(-1), front:lit(1)};
    s.draw=null;
    s.fires.push({t0:1,t1:Infinity,pos:[A.x+80,A.y,A.low],size:2.5,seed:7});
    return {shown, face, fire:{burning:at(4), embers:at(12), out:at(33)}};
}

async function weapon() {
    const root=document.querySelector('#weapons').shadowRoot, gun=root.querySelector('#gun');
    const ready=async()=>{ while (root.querySelector('#fire').disabled) await new Promise(done=>setTimeout(done,100)); };
    root.querySelector('#open').click();
    await ready();
    gun.value='Justice Missile Launcher';
    gun.onchange();
    await ready();
    root.querySelector('#impact').click();
    const c=cityBattle, gl=document.querySelector('canvas').getContext('webgl2'), w=gl.drawingBufferWidth, h=gl.drawingBufferHeight;
    function pixels() {
        c.render();
        const data=new Uint8Array(w*h*4);
        gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,data);
        if (gl.getError()) throw Error('WebGL error in the City weapons');
        return data;
    }
    // The same moment in the same light, without its sprites. The layers count
    // what is due, so only the picture tells whether it was drawn.
    const shown=pixels(), again=pixels(), layers=c.layers;
    gl.drawArraysInstanced=()=>{};
    const bare=pixels(), differ=(a,b)=>{ let n=0; for (let i=0;i<a.length;i+=4) if ([0,1,2].some(k=>Math.abs(a[i+k]-b[i+k])>3)) n++; return n; };
    delete gl.drawArraysInstanced;
    root.querySelector('#close').click();
    return {layers, drawn:differ(shown,bare), noise:differ(shown,again)};
}

// Draws the Scout's struck shield until its library model has loaded and the
// shell of fields.js shows. Gives the WebGL error of that frame.
async function shield() {
    const c=cityBattle, gl=document.querySelector('canvas').getContext('webgl2'), end=performance.now()+90000;
    let shells=0;
    gl.drawElements=function(...a) {
        if (gl.getUniformLocation(gl.getParameter(gl.CURRENT_PROGRAM),'fieldColor[0]')) shells++;
        return WebGL2RenderingContext.prototype.drawElements.apply(this,a);
    };
    c.open(1,2,'close',false);
    for (;;) {
        while (gl.getError());
        c.seek(c.scene.effects.find(e=>e.shield).t+.1);
        c.render();
        const error=gl.getError();
        if (shells || performance.now()>end) { delete gl.drawElements; return {shown:shells>0, error}; }
        await new Promise(done=>setTimeout(done,250));
    }
}

const server=await serve(out);
let page;
try {
    page=await launch({width:480,height:300,ratio:1});
    await page.city(server.url,1);
    for (let i=0;i<600 && !await page.run(`Boolean(document.querySelector('#weapons')?.shadowRoot)`);i++) await new Promise(done=>setTimeout(done,100));
    const hit=await page.run(`(${weapon})()`);
    if (process.env.SHOW) console.log(hit);
    assert.deepEqual(page.errors,[]);
    assert(hit.layers.fire>5 && hit.layers.smoke>5,'a missile hit must have fire and smoke');
    assert.equal(hit.noise,0,'the same moment of a shot must draw the same picture');
    assert(hit.drawn>200,`a missile hit must show before the replay has opened: ${hit.drawn} pixels`);
    assert.deepEqual(await page.run(`(${shield})()`),{shown:true,error:0},'a struck shield must draw without a WebGL error');
    const {shown,face,fire}=await page.run(`(${battle})()`);
    if (process.env.SHOW) console.log(shown,face,fire);
    assert.deepEqual(page.errors,[]);
    const due={missile:['glow','fire','smoke','streak','ring','debris','light'], crash:['glow','fire','smoke','ring','debris','light'], falling:['fire','smoke','dust','debris','light']};
    for (const [name,layers] of Object.entries(due)) for (const layer of layers) assert(shown[name][layer]>0,`${name}: no ${layer}`);
    assert.equal(face.same,0,'the same moment must draw the same picture');
    assert(face.front>200,`a light in front of a tower must show on it: ${face.front} pixels`);
    assert.equal(face.behind,0,'a light behind a tower must not show on its front');
    assert(fire.burning.fire>5 && fire.burning.light===1,'a fire must burn and give light');
    assert(fire.embers.fire<fire.burning.fire/3 && fire.embers.glow>5,'a fire must sink to embers');
    assert.deepEqual(Object.values(fire.out).filter(Boolean),[],'a fire must go out');
} finally {
    await page?.close();
    server.close();
}
