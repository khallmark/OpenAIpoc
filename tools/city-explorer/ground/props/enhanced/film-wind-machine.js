// A wind machine: the pedestal fan's blades at studio size inside a deep steel drum.
// The maps pair any head with any stand, so the two are separate and meet at the
// floor between them.
import {circle, rim, up} from '../machines.js';
import {blades} from './pedestal-fan.js';
import {rod, plain, stand} from './film-parts.js';

const MIDDLE=10.6;

function head(k) {
    rod(k,[[0,-1.2,0],[0,-1.2,4.6]],[.6,.6],'metal',6);
    k.within(([x,y,z])=>[x*1.6,y*1.6,MIDDLE+z*1.6],()=>blades(k));
    const at=(r,a,y)=>[r*Math.cos(a),y,MIDDLE+up(r*Math.sin(a))];
    const ring=([r,y])=>circle(r,22).map(([a,b])=>[a,y,MIDDLE+up(b)]);
    rim(k,[[8.8,6.2],[9.3,5.8],[9.3,-2.4],[8.8,-2.8],[8.8,6.2]].map(ring),'metal');
    // The guard: domed wires tied by a ring, and the motor on two bars behind.
    for (let i=0;i<12;i++) {
        const a=i*Math.PI/6;
        rod(k,[at(8.8,a,6),at(5,a,7.5),at(.6,a,8)],.13,'metal',3);
    }
    rod(k,Array.from({length:13},(_,i)=>at(5,i*Math.PI/6,7.5)),.13,'metal',3);
    k.within(([x,y,z])=>[x,z*k.tall,MIDDLE+up(y)],()=>
        k.lathe([[0,-4.6],[2.2,-4.4],[2.6,-3.6],[2.6,.4],[0,1.6]].map(([r,z])=>[r,up(z)]),134,{sides:4}));
    for (const [x,X] of [[2.4,8.9],[-8.9,-2.4]]) plain(k,[x,-2.3,MIDDLE-.25],[X,-1.7,MIDDLE+.25],'metal');
    plain(k,[-.7,-2.4,MIDDLE-6.2],[.7,-1.2,MIDDLE-1.2],134);
}

const machine=(tag,yaw)=>({cells:{[tag]:[0,0,0]},shape:'head',yaw,at:[12,12,0]});
const look={metal:233,blade:216,rubber:134}, surface=key=>({metal:'paint',blade:'plastic'})[key] ?? 'matte';
export default [
    {name:'Film wind machine',placed:18,copies:[machine('50F250',0),machine('50F252',-90),machine('50F254',180)],look,surface,build:head},
    {name:'Film wind machine stand',placed:17,look,surface,build:(k,turn)=>stand(k,{reach:10.4,hub:4.4,top:17.95,turn}),
        copies:[{cells:{'50F251':[0,0,0]},shape:0},{cells:{'50F253':[0,0,0]},shape:0},{cells:{'50F255':[0,0,0]},shape:40}]},
];
