// A small glossy cash desk with one round corner and a till on top.
import {plate, snug} from './counter-runs.js';

function desk(k) {
    const spec={box:[-11,-8,10.5,8],round:'se',r:10,steps:7};
    // The front swells below a dark groove.
    plate(k,spec,[[1.6,0],[.6,1.2],[0,3],[0,4.6],[.4,6.2],[.9,6.8],[.9,7.1],[.3,7.2],[.1,8.2]],
        (band,j)=>band<1 ? 'low' : band===5 ? 'groove' : 'mid');
    plate(k,spec,[[.1,8.2],[-.2,8.35],[-.2,8.75],[.1,8.9]],'top');
    // The till faces east: keys on a low step, then a leaning display.
    k.box([1.2,-6.2,8.9],[8.6,.8,9.7],'till',.15);
    k.prism([[1.4,9.7],[5.4,9.7],[4.2,12.6],[2,12.6]],'y',-6,.6,'till');
    k.prism([[5.3,9.75],[8.4,9.75],[8.4,9.9],[5.3,10.4]],'y',-5.8,.4,'pad');
    for (let i=0;i<2;i++) for (let j=0;j<4;j++) {
        const x=5.7+i*1.35, z=10.4-(x-5.3)*.16, y=-5.4+j*1.45;
        k.box([x,y,z-.15],[x+1,y+1.1,z+.12],'key',.08);
    }
    // The window lies on the slope of the display.
    const on=z=>5.4-(z-9.7)*1.2/2.9+.03;
    k.face([[on(11.1),-5,11.1],[on(11.1),-.4,11.1],[on(12.2),-.4,12.2],[on(12.2),-5,12.2]],[2,-2.7,11],'screen');
}

export default {
    name:'Cash desk',
    placed:21,
    copies:[{cells:{'12F136':[0,0,0]}}],
    look:{low:102,mid:99,groove:106,top:232,till:120,pad:240,key:153,screen:134},
    surface:key=>({pad:'matte',till:'plastic',key:'plastic',screen:'glass',top:'plastic'})[key] ?? 'paint',
    build:snug(desk),
};
