import {plants, random} from '../plants.js';
import {circle, relief} from './parts.js';
import {all, pick} from './surface.js';

// Paneled sides, turned finials and pebbles on the soil.
function planter(k,kind) {
    const s=4.6;
    k.box([-s,-s,.8],[s,s,5.6],'panel');
    for (const x of [-1,1]) for (const y of [-1,1]) {
        k.box([x*4.75-.8,y*4.75-.8,.25],[x*4.75+.8,y*4.75+.8,6],'post',.22);
        k.lathe([[.5,0],[.75,.1],[.75,.35]],'post',{at:[x*4.75,y*4.75],sides:12});
        k.lathe([[.95,5.95],[1,6.1],[.6,6.25],[.75,6.5],[.6,6.8],[0,6.95]],'post',{at:[x*4.75,y*4.75],sides:12});
    }
    for (const yaw of [0,90,180,270]) k.at([0,0],yaw,()=>{
        relief(k,[-3.9,1.2],[3.9,5.1],[[0,4.6],[0,5.15],[.15,5.25],[.7,5.25],[1.05,4.95],[1.5,4.95],[1.9,5.1]],'panel');
        k.box([-4,4.1,5.15],[4,5.5,6.1],'rim',.25);
        k.box([-4,4.5,.7],[4,5.35,1.3],'rim',.18);
    });
    const rnd=random(41), rings=[4.2,3.1,2,1,.01].map((r,i)=>circle(16,a=>[r*Math.cos(a)*(i ? 1 : 1.2),r*Math.sin(a)*(i ? 1 : 1.2),5.5+i*.11+rnd()*.16]));
    for (let i=1;i<rings.length;i++) rings[i].forEach((p,j)=>{
        const m=(j+1)%16;
        k.face([rings[i-1][j],rings[i-1][m],rings[i][m],p],[0,0,-50],'soil');
    });
    for (let i=0;i<9;i++) {
        const a=i*2.4, r=1.6+rnd()*1.9, size=.28+rnd()*.25;
        k.lathe([[size,5.55],[size*.9,5.8],[size*.4,5.95],[0,5.98]],'rim',{at:[r*Math.cos(a),r*Math.sin(a)],sides:6});
    }
    plants[kind](k,random(kind.length*991+kind.charCodeAt(0)));
}

export default {
    name:'Planters',
    surface:pick({...all('panel post rim soil','stone'),...all('stem cane','wood')},'leaf'),
    build:planter,
};
