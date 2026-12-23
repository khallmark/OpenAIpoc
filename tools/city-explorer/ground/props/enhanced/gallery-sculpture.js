// Two of the office sculptures again, under the People Tubes' own palette.
// 35F87 is 06F49 and 35F88 is 06F50, down to the pose; only the plinths differ.
// Some sections hold eight, so these have fewer facets than the originals.
import {pieces} from '../decor.js';
import {limb} from './parts.js';
import {plinth} from './sculpture.js';

function sculpture(k,{piece,size}) {
    const {plinth:[x,y,h],limbs}=pieces[piece];
    k.within(p=>p.map(v=>v*size),()=>{
        plinth(k,x,y,h);
        // As in the originals, the limbs lie across the diagonal the art looks along.
        k.at([0,0,0],-45,()=>limbs.forEach(joints=>limb(k,joints.map(([right,down,near,r])=>
            [right/Math.SQRT2,near,(near/Math.SQRT2-down)/2*k.tall,r/Math.SQRT2]),34,'black',14)));
    });
}

export default {
    name:'Gallery sculpture',
    placed:38,
    copies:[
        {cells:{'35F87':[0,0,0]},shape:{piece:'crook',size:1},at:[12,13]},
        {cells:{'35F88':[0,0,0]},shape:{piece:'lovers',size:.86},at:[12.9,14.9]},
    ],
    look:{black:242,side:132,edge:235,top:129},
    surface:key=>key==='black' ? ['chrome',241] : 'marble',
    build:sculpture,
};
