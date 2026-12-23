// A steel bunk bed that fills two cells. One pair of sprites shows its closed
// long side and the other its open side, where the bedding hangs over the rail.
import {mirror, plank} from './bed-parts.js';
import {pillow} from './four-poster-bed.js';

const W=8.4, L=16, P=1.3;

function berth(k,top) {
    k.box([-W+1.1,-L+.95,top-2.6],[W-1.1,L-.95,top-.3],'sheet',.45);
    // The blanket stops short of the pillow and folds back.
    k.box([-W+1,-6.6,top-2.2],[W-1,L-.95,top],'blanket',.4);
    k.box([-W+.95,-8.4,top-2.1],[W-.95,-6.4,top+.12],'fold',.3);
    k.within(([x,y,z])=>[x,y-11.7,z+top+.05],()=>pillow(k,[5.8,3,.8],{sides:12,rows:6,trim:null}));
}

function bunk(k) {
    mirror(s=>mirror(t=>k.box([s*(W-P/2)-P/2,t*(L-P/2)-P/2,0],[s*(W-P/2)+P/2,t*(L-P/2)+P/2,17.5],'post')));
    // Both ends are closed below and above, with a gap between the berths.
    mirror(t=>{
        const [y,Y]=[t*(L-.65)-.25,t*(L-.65)+.25];
        k.box([-W+P,y,2.8],[W-P,Y,9],'endLow');
        k.box([-W+P,y,13],[W-P,Y,17.4],'endHigh');
        mirror(s=>k.prism([[s*(W-P),13],[s*(W-P),11.6],[s*(W-P-2.2),13]],'y',y,Y,'post'));
    });
    // The +x side has full-height rails. The -x side is lower, to climb in.
    for (const [s,low,high] of [[1,[3,6.8],[13.4,17.4]],[-1,[2.8,6.3],[12.8,15.2]]]) {
        const [x,X]=[s*(W-.65)-.25,s*(W-.65)+.25];
        k.box([x,-L+P,low[0]],[X,L-P,low[1]],'sideLow');
        k.box([x,-L+P,high[0]],[X,L-P,high[1]],'sideHigh');
        for (const z of [low[1],high[1]]) k.box([s*(W-.65)-.4,-L+P,z],[s*(W-.65)+.4,L-P,z+.22],'post');
        mirror(t=>{
            k.prism([[t*(L-P),high[0]],[t*(L-P),high[0]-1.8],[t*(L-P-2.6),high[0]]],'x',x,X,'post');
            k.prism([[t*(L-P),low[1]],[t*(L-P),low[1]+1.8],[t*(L-P-2.6),low[1]]],'x',x,X,'post');
        });
    }
    for (const z of [5.3,13.5]) plank(k,[-W+.9,-L+.9,z],[W-.9,L-.9,z+.3],'under');
    berth(k,8.2);
    berth(k,16.4);
}

// Each sprite paints the faces toward the light gray and the others navy, so the
// two facings swap the paint of their ends and sides.
const bedding={post:105,sheet:19,blanket:22,fold:233,pillow:17,under:243};
export default {
    name:'Police bunk bed',
    placed:34,
    copies:[
        {cells:{'02F213':[0,0,0],'02F212':[0,1,0]},at:[15.3,25],look:{...bedding,endHigh:24,endLow:30,sideHigh:106,sideLow:106}},
        {cells:{'02F214':[0,0,0],'02F215':[1,0,0]},at:[26,14],yaw:-90,look:{...bedding,endHigh:106,endLow:106,sideHigh:24,sideLow:30}},
    ],
    surface:key=>key==='under' ? 'matte' : /^(post|end|side)/.test(key) ? 'paint' : 'fabric',
    build:bunk,
};
