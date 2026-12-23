// One tile of the big generator: the lower quarter at its exhaust end, which the
// parks draw with a sprite of their own. The other eleven tiles come from
// generator() in scenery.js, so this one does too.
import {generator} from '../../scenery.js';

// This side lies in shadow in the parks' sprite, so its colors are darker.
const shade={31:32,39:72,229:53,241:242};

function generatorEnd(k) {
    // Its mirror image across the shaft is drawn in plain colors rather than
    // paint from a neighbor's sprite. Turn that one round.
    const out=[], low=.9995;
    let ink;
    generator(out,12);
    for (let i=0;i<out.length;i+=24) {
        const points=[0,8,16].map(j=>[24-out[i+j],out[i+j+1],out[i+j+2]*low]), n=[-out[i+3],out[i+4],out[i+5]/k.tall];
        const inside=[0,1,2].map(a=>(points[0][a]+points[1][a]+points[2][a])/3-n[a]*.1);
        // Two things have no color: the red service cover on top, seen when the
        // upper floor is cut away, and the lowest strips, which continue their band.
        if (out[i+6]<0) ink=shade[-out[i+6]] ?? -out[i+6];
        k.face(points,inside,out[i+6]>=0 && points.every(p=>p[2]>18.9) ? 'cover' : ink);
    }
}

const matte=new Set([70,243]);
export default {
    name:'Park generator end',
    placed:9,
    copies:[{cells:{'11F10':[0,0,0]},at:[0,0,0]}],
    look:{cover:216},
    surface:key=>key==='cover' ? 'paint' : matte.has(key) ? 'matte' : 'steel',
    build:generatorEnd,
};
