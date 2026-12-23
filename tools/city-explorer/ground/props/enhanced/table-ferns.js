import {random} from '../plants.js';
import {all, pick} from './surface.js';

const mix=(a,b,t)=>a+(b-a)*t, turned=Math.PI*(3-Math.sqrt(5));

// One scrolled leg, running out along +x and ending in a curl.
export const scrollLeg=k=>k.tube([[.8,0,5.4],[2.2,0,5.45],[3.3,0,4.9],[4.05,0,3.7],[4.4,0,2.3],[4.8,0,1.2],[5.6,0,.6],[6.5,0,.55],[7,0,.85],[6.95,0,1.25],[6.6,0,1.3]],
    [.95,.95,.9,.82,.72,.68,.66,.58,.45,.35,.3],i=>i<2 ? 116 : i<5 ? 172 : 170,3);

// A turned pedestal table with a molded top.
export function pedestalTable(k) {
    // The top's edge is an ovolo over a fillet.
    k.lathe([[0,8.1],[6.6,8.1],[6.95,8.17],[7.45,8.36],[7.7,8.55],[7.78,8.74],[7.72,8.9],[7.5,9.02],[7.3,9.08],[7.2,9.15],[0,9.15]],
        band=>[118,118,119,119,118,118,118,117,117,117][band],{sides:24});
    // Knob, rings, a vase and a collar flaring up under the top.
    k.lathe([[0,3.7],[1.25,3.95],[1.55,4.45],[1.3,4.75],[1.85,5.5],[1.7,6.05],[1.15,6.65],[1.55,6.95],[1.3,7.2],[2.2,7.7],[3.4,8.05],[3.4,8.12],[0,8.12]],
        band=>[116,118,119,118,118,116,118,119,118,118,118,118][band],{sides:21});
    for (const a of [20,140,260]) k.at([0,0],a,()=>scrollLeg(k));
}

// The table with a glazed pot and arching fronds.
function fern(k) {
    pedestalTable(k);
    // A glazed pot: foot ring, round belly, a rolled rim and soil inside.
    k.lathe([[0,9.14],[1.75,9.16],[1.7,9.42],[2.45,9.75],[3.05,10.3],[3.3,10.9],[3.15,11.5],[2.75,11.95],[2.3,12.25],
        [2.3,12.45],[2.65,12.58],[2.6,12.78],[2.3,12.8],[2.15,12.42],[0,12.38]],
        band=>[126,126,125,125,124,124,123,123,126,126,126,126,66,66][band],{sides:21});
    const rnd=random(77), inks=[152,153,151,13,152,154];
    for (let i=0;i<16;i++) {
        // The outer fronds arch over the rim and the inner ones stand up.
        const t=i/15, a=i*turned, l=mix(6.8,4.4,t)*mix(.9,1.08,rnd()), w=mix(1.7,1.5,t), high=mix(2.1,4.4,t);
        const c=Math.cos(a), s=Math.sin(a), drop=mix(3.6,1.1,t), ink=inks[i%6];
        const p=(q,side,up=0)=>{ const d=.5+l*q*mix(1,.72,t); return [c*d-s*side,s*d+c*side,Math.min(17.9,12.3+high*2.1*q-(high*1.1+drop)*q*q+up)]; };
        // A stalk, then pairs of leaflets, longest in the middle, swept toward the tip.
        for (let n=0;n<3;n++) k.sheet([p(n*.3,-.08),p(n*.3+.3,-.06),p(n*.3+.3,.06),p(n*.3,.08)],ink);
        for (let q=.12;q<.97;q+=.07) {
            const long=w*Math.sin(Math.PI*mix(.12,1,q))*mix(.9,1.1,rnd());
            for (const side of [-1,1]) k.sheet([p(q-.035,0),p(q+.08,side*long,-.15*long),p(q+.04,0)],ink);
        }
    }
}

export default {
    name:'Table ferns',
    surface:pick({66:'stone',...all('116 117 118 119 170 172','wood'),...all('123 124 125 126','glaze')},'leaf'),
    build:fern,
};
