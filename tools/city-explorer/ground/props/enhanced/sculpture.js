import {pieces} from '../decor.js';
import {limb} from './parts.js';

// A plinth with rounded corners and softly rolled edges over a recessed foot.
export function plinth(k,x,y,h) {
    const ring=([inset,z])=>{
        const r=.7-inset*.5;
        return [[1,1],[-1,1],[-1,-1],[1,-1]].flatMap(([u,v],c)=>[0,1,2].map(i=>{
            const a=(c+i/2)*Math.PI/2;
            return [u*(x-inset-r)+r*Math.cos(a),v*(y-inset-r)+r*Math.sin(a),z];
        }));
    };
    k.loft([[.45,0],[.4,.08],[.4,.4]].map(ring),132);
    const profile=[[.36,.25],[.14,.29],[.04,.36],[0,.48],[0,h-.3],[.04,h-.17],[.13,h-.07],[.26,h-.015],[.36,h]];
    k.loft(profile.map(ring),(band,side)=>side<0 ? (band ? 'top' : 'edge') : band===3 ? 'side' : 'edge');
}

function sculpture(k,{piece,finish}) {
    const {plinth:[x,y,h],limbs}=pieces[piece], ink=finish==='bronze' ? 176 : 242;
    plinth(k,x,y,h);
    // As in vanilla, the limbs lie across the diagonal the art looks along.
    const length=limbs.reduce((n,v)=>n+v.length-1,0);
    k.at([0,0,0],-45,()=>limbs.forEach(joints=>limb(k,joints.map(([right,down,near,r])=>[right/Math.SQRT2,near,(near/Math.SQRT2-down)/2*k.tall,r/Math.SQRT2]),Math.round(86*(joints.length-1)/length)+4,ink)));
}

export default {
    name:'Sculpture',
    surface:(key,ink)=>typeof key==='string' || ink===132 ? 'marble' : [169,249,176,203,182].includes(ink) ? ['gold',176] : ['chrome',241],
    build:sculpture,
};
