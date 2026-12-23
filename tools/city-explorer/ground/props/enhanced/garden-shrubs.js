// The park shrubs again, in the alien maps and the Senso-Vista. The sprites are
// the same bushes repainted, so each keeps the form and seed of its park twin
// and takes its leaves from its own sprite.
import shrubs from './shrubs.js';

// The UFO maps hold hundreds of growths, so there each rosette of five leaves
// loses two. Only leaves are triangles; the core is made of larger faces.
function growth(k,{thin,...shape}) {
    let n=0;
    const face=(points,...rest)=>{
        const leaf=points.length===3 ? Math.floor(n++/3)%5 : 0;
        if (leaf!==1 && leaf!==3) k.face(points,...rest);
    };
    shrubs.build(thin ? {...k,face} : k,shape);
}

// The living and the infested growths, by the last digits of 51F and 57F.
const alien=[
    [74,57,'crown',13,[11.95,12.05,0],[14,10,32,43]],
    [75,58,'spire',3,[12.5,13.5,0],[21,15,27,57]],
    [76,59,'hedge',14,[11.94,12.08,0],[13,16,32,54]],
    [77,60,'hedge',16,[12.12,11.95,0],[15,16,33,50]],
    [78,61,'mound',12,[11,13],[16,39,31,55]],
    [79,62,'small',10,[13,13],[16,42,29,54]],
];
const copy=(tag,form,seed,at,leaf,dark,thin)=>({cells:{[tag]:[0,0,0]},at,shape:{form,seed,leaf,dark,thin}});

export default {
    ...shrubs,
    name:'Wild growth',
    placed:1384,
    copies:[
        copy('50F89','mound',12,[11,13],[16,31,31,47],84,false),
        copy('50F90','small',10,[12.5,13.5],[17,34,29,49],84,false),
        ...alien.flatMap(([a,b,...rest])=>[copy(`51F${a}`,...rest,77,true),copy(`57F${b}`,...rest,77,true)]),
    ],
    build:growth,
};
