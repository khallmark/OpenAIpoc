// A red lacquer cabinet with gilt bands and a round lock plate. The side the
// sprites leave in shadow is drawn in the same red.
import {board, cover, east, halved, slab, south} from './cabinet-parts.js';
import {circle} from './parts.js';

const L=17, D=12.4;

function cabinet(k,shape) {
    halved(k,shape,on=>{
        board(k,[-L,0,0],[L,D,10.3],'lacquer','bt');
        cover(k,[-L-.1,0,10.3],[L+.1,D+.8,11],'felt',.12);
        k.box([-L,D-.1,9.9],[L,D+.7,10.3],'edge');
        for (const s of [-1,1]) on(Math.min(s*11.6,s*L),Math.max(s*11.6,s*L),()=>{
            const a=Math.min(s*11.6,s*L), b=Math.max(s*11.6,s*L);
            for (const z of [.6,2.3,7.5,9.2]) k.box([a+.1,D-.1,z],[b-.05,D+.2,z+.4],'gilt');
            for (const z of [.6,2.3,7.5,9.2]) k.box([Math.min(s*(L-.1),s*(L+.2)),.5,z],[Math.max(s*(L-.1),s*(L+.2)),D+.2,z+.4],'gilt');
            k.face([[s*11.2-.25,D+.02,0],[s*11.2+.25,D+.02,0],[s*11.2+.25,D+.02,9.9],[s*11.2-.25,D+.02,9.9]],[s*11.2,0,5],'gap');
        });
        // The doors stand proud of the frame, with a gilt border.
        slab(k,[-10.8,0],[10.8,9.8],D,'lacquer',.7);
        for (const z of [1.5,8.8]) k.box([-10.4,D+.6,z],[10.4,D+.9,z+.4],'gilt');
        for (const s of [-1,1]) on(s*10.2-.3,s*10.2+.3,()=>k.box([s*10.2-.25,D+.6,1.9],[s*10.2+.25,D+.9,8.8],'gilt'));
        on(-2,2,()=>{
            k.face([[-.1,D+.72,1.9],[.1,D+.72,1.9],[.1,D+.72,8.8],[-.1,D+.72,8.8]],[0,0,5],'gap');
            k.loft([[1.9,.6],[1.9,.95],[1.5,1.15]].map(([r,y])=>circle(14,a=>[r*Math.cos(a),D+y,5.4+r*Math.sin(a)/k.tall])),'gilt');
            k.box([-.85,D+1.1,5.15],[.85,D+1.45,5.65],'gap');
        });
    });
}

const cut=-2, l={part:'l',cut}, r={part:'r',cut};
export default {
    name:'Red lacquer cabinet',
    placed:8,
    copies:[
        {cells:{'14F75':[0,0,0]},shape:l,...south(26)},{cells:{'15F145':[0,0,0]},shape:l,...south(26)},{cells:{'14F76':[0,0,0]},shape:r,...south(2)},
        {cells:{'15F143':[0,1,0],'15F144':[0,0,0]},...east(23.5,9.8)},
    ],
    look:{lacquer:15,felt:144,edge:162,gilt:169,gap:78},
    surface:key=>key==='gilt' ? 'gold' : key==='lacquer' ? 'glaze' : key==='felt' ? 'fabric' : 'matte',
    build:cabinet,
};
