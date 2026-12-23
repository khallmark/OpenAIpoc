// Worn brown counters with ringed posts at their open corners.
import {plate, snug} from './counter-runs.js';

const under=9.4, top=10.7;

function post(k,x,y) {
    const rings=[];
    for (const z of [0,2.9,5.8,8.7]) rings.push([1,z],[1.5,z+.05],[1.5,z+.65],[1,z+.7]);
    k.lathe(rings,b=>b%4===3 ? 'post' : 'ring',{at:[x,y],sides:5});
}
const block=(k,x,y,X,Y,ink)=>plate(k,{box:[x,y,X,Y]},[[0,0],[0,under]],ink);

function counter(k,shape='across') {
    const lid=(spec)=>plate(k,spec,[[0,under],[0,top-.2],[.2,top]],(band,j)=>j<0 && band ? 'top' : 'edge');
    if (shape==='across') {
        lid({box:[-12,-4,12,12],free:'ns'});
        // White boards face the room and the rest is dark.
        block(k,-12,-2.6,8,9.9,'side');
        block(k,-12,9.9,8,10.4,'board');
        return post(k,10,9.6);
    }
    // The end of a run along y, with the open corner to the south-east.
    lid({box:[-4,-12,12,12],free:'esw',round:'se',r:4});
    block(k,-2.8,-12,4.4,8.8,'side');
    block(k,-2.8,8.8,4.4,9.3,'board');
    block(k,4.4,-12,10.4,3.4,'side');
    block(k,4.4,3.4,10.6,4,'board');
    post(k,8,8);
}

export default {
    name:'Slum counter',
    placed:22,
    copies:[{cells:{'28F145':[0,0,0]},shape:'across'},{cells:{'28F143':[0,0,0]},shape:'south'},{cells:{'28F144':[0,0,0]},shape:'north'}],
    look:{top:58,edge:78,side:77,board:121,post:167,ring:234},
    surface:key=>({ring:'chrome',post:'matte',side:'paint',board:'paint'})[key] ?? 'wood',
    // The north end is the south end seen in a mirror.
    build:snug((k,shape)=>shape==='north' ? k.within(([x,y,z])=>[x,-y,z],()=>counter(k,'south')) : counter(k,shape)),
};
