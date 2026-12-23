// A bed of cultured flesh in a tray of nutrient, fed by a lamp over its head.
// The middle repeats, so trays run from two tiles long to nine. One set of sprites
// runs down the map and the other across it. The lamps also stand on walls alone.
import {block, mirror, piece, pieces} from './vat-parts.js';

const X=24.5, W=20.5, BACK=2, FRONT=69, LOW=6.3, RIM=12, BED=10.7;

// Folds that repeat every tile, so the middle pieces meet.
const folds=(y,a)=>1+.075*Math.sin(y*Math.PI/4+2*a)+.055*Math.sin(y*Math.PI*5/12-3*a+1)+.03*Math.sin(y*Math.PI/12+7*a);
function flesh(k) {
    const from=9.6, to=66, sides=11, lines=[];
    for (let y=10.8;y<=65;y+=2.4) lines.push(y);
    const ring=y=>{
        const d=Math.min(y-from,to-y), s=d<11 ? Math.sqrt(1-((11-d)/11)**2)*.88+.12 : 1;
        return Array.from({length:sides+1},(_,i)=>{
            const a=i/sides*Math.PI, r=s*folds(y,a);
            return [24+14.2*r*Math.cos(a),y,BED-.2+7.7*r*Math.sin(a)**.85];
        });
    };
    const rings=lines.map(ring);
    k.loft(rings,(band,i)=>i>=0 && Math.sin(lines[band]*Math.PI/4+i*.9)<-.55 ? 'fold' : 'flesh',{caps:false,open:true});
    for (const [end,y] of [[rings[0],from],[rings.at(-1),to]]) for (let i=0;i<sides;i++)
        k.face([end[i],end[i+1],[24,y,BED]],[24,38,BED],'flesh');
}

function tray(k,label) {
    const ring=(e,z)=>[[X-W+e,BACK+e,z],[X+W-e,BACK+e,z],[X+W-e,FRONT-e,z],[X-W+e,FRONT-e,z]];
    k.loft([ring(.4,LOW),ring(0,LOW+.4),ring(0,RIM)],'tray',{caps:false});
    const [a,b,c]=[ring(0,RIM),ring(1.4,RIM),ring(1.6,BED)];
    a.forEach((p,i)=>{
        const n=(i+1)%4;
        k.face([p,a[n],b[n],b[i]],[X,35,0],'tray');
        const quad=[b[i],b[n],c[n],c[i]], mid=[0,1].map(m=>(b[i][m]+b[n][m])/2);
        k.face(quad,[2*mid[0]-X,2*mid[1]-35.5,BED],'tray');
    });
    k.face(c,[X,35,0],'bed');
    // The headboard, with a control panel on its end.
    block(k,[X-W,BACK,RIM],[X+W,8.5,21.2],'tray');
    k.face([[X+W+.1,3,12.8],[X+W+.1,7.6,12.8],[X+W+.1,7.6,19.4],[X+W+.1,3,19.4]],[X,5,16],'panel');
    ['red','lamp','blue'].forEach((ink,i)=>{
        const z=14+i*2, x=X+W+.2;
        k.face([[x,4.2,z-.55],[x,6.4,z-.55],[x,6.4,z+.55],[x,4.2,z+.55]],[X,5,16],ink);
    });
    if (label) k.face([[X+W+.1,13,7.6],[X+W+.1,35,7.6],[X+W+.1,35,10.4],[X+W+.1,13,10.4]],[X,20,9],'blue');
    // Bent chrome feet at the corners.
    mirror(s=>[BACK+3,FRONT-3].forEach((y,i)=>{
        const x=X+s*(W-3), t=i ? 1 : -1;
        k.tube([[x,y,LOW+.3],[x+s*.3,y+t*.3,3.5],[x+s*2.6,y+t*2.4,2.6]],.75,'chrome',3);
    }));
    flesh(k);
    const [lx,ly]=[28.4,5.2];
    k.lathe([[1.4,21.2],[1.4,24.8]],'chrome',{at:[lx,ly],sides:3});
    k.lathe([[0,24.4],[1.5,24.6],[2.9,26.4],[3.5,29],[3.1,31.6],[1.9,33.8],[.7,34.9]],'lamp',{at:[lx,ly],sides:4});
    k.tube([[lx,ly,34.4],[lx,ly,37.6],[lx,ly+1.6,38.6],[lx,17,38.6],[lx,18.6,37.6],[lx,18.6,17]],.7,'pipe',3);
}

const down={'18F84':[0,0,0],'18F81':[1,0,0],'18F83':[0,1,0],'18F80':[1,1,0],'18F82':[0,2,0],'18F79':[1,2,0],'18F78':[0,0,1],'18F77':[1,0,1]};
const across={'18F88':[0,0,0],'18F87':[1,0,0],'18F90':[0,1,0],'18F89':[1,1,0],'18F92':[0,2,0],'18F91':[1,2,0],'18F86':[0,0,1],'18F85':[1,0,1]};
const tiles=(list,flip)=>Object.fromEntries(Object.entries(list).map(([tag,tile])=>[tag,{tile,flip}]));
const look={tray:123,panel:70,red:216,blue:100,chrome:222,flesh:218,fold:90,pipe:158};

export default {
    name:'Grow tray',
    placed:618,
    copies:[...pieces(tiles(down),{...look,bed:100,lamp:158}),...pieces(tiles(across,true),{...look,bed:45,lamp:214})],
    surface:key=>({tray:'paint',chrome:'chrome',flesh:'glaze',fold:'leather',bed:'glaze',lamp:'glaze',pipe:'paint'})[key] ?? 'plastic',
    soft:true,
    build:(k,{tile,flip})=>k.within(([x,y,z])=>flip ? [y,x,z] : [x,y,z],()=>piece(k,`tray ${Boolean(flip)}`,q=>tray(q,flip),tile)),
};
