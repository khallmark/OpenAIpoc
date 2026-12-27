// What ray tracing must show in the City. Build _site first.
// The tracer needs a real GPU: on the software renderer of the Pages workflow
// one frame takes seconds, so this file is run by hand and is not in that list.
//   node --test audit/raytrace.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import {launch} from './browser.mjs';
import {city, probe, serve, until} from './perf.mjs';

const site = new URL('../_site', import.meta.url).pathname;
const view = [1950,1950,40,.78,.6,2.2], width = 1000, height = 700;

// Runs in the page, in the task that drew the frame: the mean linear light of
// the 3 x 3 pixels around each place on the map.
function lightAt(places, [X,Y,Z,angle,tilt,s]) {
    const canvas=document.getElementById('city'), gl=canvas.getContext('webgl2'), px=new Uint8Array(36);
    const a=Math.cos(angle), b=Math.sin(angle), t=Math.sin(tilt), c=Math.sqrt(2/3)*Math.cos(tilt);
    return places.map(([x,y,z])=>{
        const dx=x-X, dy=y-Y, depth=dx*a+dy*b;
        const u=Math.round(canvas.width/2+s*(dx*b-dy*a)), v=Math.round(canvas.height/2-s*((z-Z)*c-depth*t));
        gl.readPixels(u-1,canvas.height-v-2,3,3,gl.RGBA,gl.UNSIGNED_BYTE,px);
        let sum=0;
        for (let i=0;i<36;i+=4) sum+=.2126*(px[i]/255)**2.2+.7152*(px[i+1]/255)**2.2+.0722*(px[i+2]/255)**2.2;
        return sum/9;
    });
}

test('street lamps leave pools of light on a traced road at night', async () => {
    const server = await serve(site), page = await launch({width, height, ratio: 1});
    try {
        await page.send('Page.addScriptToEvaluateOnNewDocument', {source: probe});
        await city(page, server.url, 1, '&weather=0&hour=22');
        await page.run("document.getElementById('lights').click()");
        await until(page, '!!window.lab', 'the Lighting panel');
        await page.run("window.lab.set({path:true});document.getElementById('lights').click()");
        await page.run(`perf.pose(${JSON.stringify(view)},22)`);
        // A row of lamps along one side of a road, 32 apart. Under each, and in the lane between two.
        const lamps = [1784.5,1816.5,1848.5,1880.5,1912.5];
        const places = [...lamps.map(x=>[x,1859.5,16]), ...lamps.slice(0,-1).map(x=>[x+16,1874,16])];
        let light;
        for (let i=0;i<24;i++) light = await page.run(`(()=>{for(let k=0;k<8;k++)perf.frame(false);return (${lightAt})(${JSON.stringify(places)},${JSON.stringify(view)})})()`);
        assert.deepEqual(page.errors, []);
        const mean = list => list.reduce((a,b)=>a+b)/list.length;
        const under = mean(light.slice(0,lamps.length)), between = mean(light.slice(lamps.length));
        assert.ok(under>.3, `the road under a lamp is lit: ${under}`);
        assert.ok(under/between>4, `the road under a lamp is ${under/between} times the road between two`);
    } finally {
        await page.close();
        server.close();
    }
});
