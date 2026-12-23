// A wooden display case that is glazed on three sides, with a blue uniform on a
// stand. The panes are left out, because the props have no clear material.
import {board, cover} from './cabinet-parts.js';
import {circle} from './parts.js';

const W=6.1;

function display(k) {
    k.box([-W,-W,0],[W,W,1.1],'frame',.15);
    k.box([-W,-W,16.4],[W,W,17.4],'frame',.15);
    cover(k,[-W+.6,-W+.6,17.4],[W-.6,W-.6,17.85],'cap');
    for (const x of [-1,1]) for (const y of [-1,1]) board(k,[x*(W-.45)-.45,y*(W-.45)-.45,1.1],[x*(W-.45)+.45,y*(W-.45)+.45,16.4],'frame','bt');
    k.box([-W+.8,-W+.1,1.1],[W-.8,-W+.5,16.4],'back');
    board(k,[-.3,W-.6,1.1],[.3,W-.1,16.4],'bar','bt');
    for (const x of [-1,1]) board(k,[x*(W-.35)-.25,-.3,1.1],[x*(W-.35)+.25,.3,16.4],'bar','bt');
    // The jacket hangs on a post, with its sleeves at its sides.
    k.loft([[2.4,1.1],[2.2,1.45]].map(([r,z])=>circle(10,a=>[r*Math.cos(a),r*Math.sin(a),z])),'bar');
    k.tube([[0,0,1.4],[0,0,14.4]],.35,'bar',5);
    const ring=(a,b,z)=>circle(12,t=>[a*Math.cos(t),b*Math.sin(t),z]);
    k.loft([ring(2.9,1.8,5.6),ring(2.5,1.6,8.2),ring(3,1.8,11),ring(3.2,1.7,12.2),ring(1.9,1.2,13),ring(1,1,13.3)],'coat');
    k.loft([ring(1,1,13.2),ring(1.15,1.1,13.8)],'collar');
    for (const s of [-1,1]) k.tube([[s*2.7,0,12.4],[s*3.7,.1,11.2],[s*4,.4,8.8],[s*3.8,1,6.7]],[.95,.95,.85,.75],'coat',6);
    for (const z of [7.4,9,10.6]) k.box([-.22,1.55,z],[.22,1.95,z+.3],'badge');
    k.box([1.2,1.4,11],[2.2,1.85,11.5],'badge');
}

export default {
    name:'Uniform display case',
    placed:25,
    copies:[
        {cells:{'07F28':[0,0,0]},at:[12,12],yaw:0},
        {cells:{'07F27':[0,0,0]},at:[12,12],yaw:-90,look:{frame:176,cap:117,bar:145,back:204,coat:105,collar:236,badge:169}},
    ],
    look:{frame:176,cap:117,bar:145,back:152,coat:102,collar:236,badge:169},
    surface:key=>key==='back' ? 'fabric' : key==='coat' || key==='collar' ? 'fabric' : key==='badge' ? 'gold' : 'wood',
    build:display,
};
