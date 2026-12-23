// A picnic table for a 2 by 2 tile plot: a wooden top and two benches on cast
// stone ends, under an open checked parasol or a furled one. The parasols are
// lower than their sprites, which reach past the next floor.
import {circle} from './parts.js';
import {pick} from './surface.js';

// One stone end along x as [x, underside, top]: arms carry the benches, a post the top.
const profile=[[17,1.9,3.05],[12,.75,3.05],[11,.45,2.4],[8.5,0,1.9],[7,0,2.3],[6.2,0,4.2],[7.4,3.4,5.1]];

function end(k,y) {
    const half=profile.slice(0,6), stations=[...half.map(([x,a,b])=>[-x,a,b]),[-5.4,0,5.1],[5.4,0,5.1],...half.slice().reverse()];
    const c=.35;
    k.loft(stations.map(([x,a,b])=>[[y-1.9,a+c],[y-1.9+c,a],[y+1.9-c,a],[y+1.9,a+c],[y+1.9,b-c],[y+1.9-c,b],[y-1.9+c,b],[y-1.9,b-c]].map(([v,z])=>[x,v,z])),'stone');
}

function table(k) {
    for (const y of [-17,17]) end(k,y);
    k.box([-10.5,-20,5.1],[10.5,20,6],'wood',.25);
    for (const x of [-14.6,14.6]) k.box([x-2.4,-18.4,3.05],[x+2.4,18.4,3.7],'wood',.2);
}

// Eight panels billow between their ribs, each four checks wide, and hang in a
// rounded lobe below them.
function open(k) {
    k.tube([[0,0,5.8],[0,0,16.9]],.55,'pole',4);
    k.lathe([[0,16.8],[.8,16.9],[.75,17.3],[.35,17.6],[0,17.85]],'pole',{sides:6});
    const dome=[[.7,17.1,0],[4.2,16.75,.1],[8,15.95,.25],[11.9,14.6,.5],[15.9,12.6,.8],[19.4,9.5,2.6]], sides=32;
    const rings=dome.map(([r,z,tuck])=>circle(sides,(a,j)=>{
        // 0 in the middle of a panel, 1 on a rib.
        const rib=[1,.32,0,.32][j%4], d=r*(1-.07*rib);
        return [d*Math.cos(a),d*Math.sin(a),z+tuck*rib];
    }));
    for (let i=1;i<rings.length;i++) for (let j=0;j<sides;j++) {
        const n=(j+1)%sides, quad=[rings[i-1][j],rings[i-1][n],rings[i][n],rings[i][j]];
        k.face(quad,[0,0,4],(i+j)%2 ? 'pale' : 'check');
        k.face(quad,[0,0,60],'lining');
    }
    for (let j=0;j<8;j++) {
        const a=j*Math.PI/4, c=Math.cos(a), s=Math.sin(a);
        k.tube([[.4*c,.4*s,11.6],[9.2*c,9.2*s,15]],.14,'pole',3);
    }
}

// The same cloth gathered round its pole in soft folds.
function furled(k) {
    k.tube([[0,0,5.8],[0,0,17]],.55,'pole',4);
    k.lathe([[0,16.8],[.7,16.9],[.6,17.3],[.25,17.6],[0,17.85]],'pole',{sides:6});
    const folds=[[3.4,6.02],[3.9,6.6],[3.6,8.2],[2.7,10.4],[1.95,12.6],[1.35,14.8],[.85,16.6]];
    k.loft(folds.map(([r,z],i)=>circle(16,(a,j)=>{
        const d=r*(j%2 ? .7 : 1), t=a+i*.07;
        return [d*Math.cos(t),d*Math.sin(t),z];
    })),(_,j)=>['white','check','pale','white'][Math.floor(j/2)%4],{caps:false});
}

const look={wood:171,stone:19,pole:171,pale:120,check:24,white:233,lining:31};
const surface=pick({wood:'wood',stone:'stone',pole:'wood'},'fabric');

export const openTable={
    name:'Picnic table with parasol',
    placed:43,
    copies:[{cells:{'11F170':[0,0,0],'11F171':[1,0,0],'11F168':[0,1,0],'11F169':[1,1,0]}}],
    look, surface,
    build:k=>{ table(k); open(k); },
};
export const furledTable={
    name:'Picnic table with furled parasol',
    placed:20,
    copies:[{cells:{'11F174':[0,0,0],'11F175':[1,0,0],'11F172':[0,1,0],'11F173':[1,1,0]}}],
    look, surface,
    build:k=>{ table(k); furled(k); },
};
