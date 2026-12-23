// The armored cable ducts of the X-COM base workshops, and the round pillars
// they join. The map builder lays them tile by tile in any order, so each tile
// is a finished piece. Ducts run along the middle of a tile and meet at its edges.
import {arc,middle} from './base-parts.js';

// Half a cross-section: [distance from the middle, height].
const duct=[[9,0],[9,1.7],[8.2,2.1],[8.2,7.3],[9,7.7],[9,9],[7.4,10.4],[3.7,10.4],[3.2,9.9],[2.5,11],[0,11]];
const inkOf=band=>band>8 ? 'band' : band===2 ? 'panel' : 'shell';

// Raised panels between the ribs, lit by a small square at the bottom.
function rib(k,put,x,X,out) {
    const quad=(z,Z,y,Y,ink)=>k.face([[x,y,z],[X,y,z],[X,Y,Z],[x,Y,Z]].map(put),put([(x+X)/2,y-3,(z+Z)/2]),ink);
    quad(2.3,7.2,out,out,'rib');
    for (const u of [x,X]) k.face([[u,out-1,2.3],[u,out,2.3],[u,out,7.2],[u,out-1,7.2]].map(put),put([(x+X)/2,out-.5,5]),'rib');
    k.face([[x+.5,out+.05,2.6],[X-.5,out+.05,2.6],[X-.5,out+.05,3.8],[x+.5,out+.05,3.8]].map(put),put([(x+X)/2,out-3,3]),'spot');
}

// A straight run along the x axis, between two distances from the middle.
function run(k,from,to,sides=[-1,1]) {
    for (const s of [-1,1]) {
        for (let i=1;i<duct.length;i++) {
            const [[y,z],[Y,Z]]=[duct[i-1],duct[i]];
            k.face([[from,s*y,z],[to,s*y,z],[to,s*Y,Z],[from,s*Y,Z]],[(from+to)/2,s*(y+Y)/2-s*(Z-z)*k.tall,(z+Z)/2+(Y-y)],inkOf(i-1));
        }
        for (const [x,d] of [[from,1],[to,-1]]) k.face([[x,0,0],...duct.map(([y,z])=>[x,s*y,z])],[x+d,s*3,5],'end');
    }
    for (const s of sides) for (const x of [-7,1]) if (x>=from) rib(k,([u,v,z])=>[u,s*v,z],x,x+6,9.05);
}

// A hair short of the edge, so that no turn pushes an end out of its tile.
const reach=11.99;
function straight(k) {
    run(k,-reach,reach);
}

function junction(k) {
    run(k,-reach,reach,[-1]);
    k.within(([x,y,z])=>[-y,x,z],()=>run(k,3,reach,[]));
}

// A quarter turn about the corner of the tile, with a low hub inside it.
function bend(k) {
    const ring=[...duct.map(([d,z])=>[12+d,z]),...duct.slice(0,-1).reverse().map(([d,z])=>[12-d,z])], last=ring.length-2;
    k.within(([x,y,z])=>[x-12,y-12,z],()=>{
        arc(k,ring,[0,Math.PI/2],5,band=>inkOf(Math.min(band,last-band)));
        for (const turn of [p=>p,([x,y,z])=>[y,x,z]]) k.face([[12,0,0],...ring.map(([r,z])=>[r,0,z])].map(turn),turn([12,1,5]),'end');
        const hub=[[3,0],[3,7.6],[1.4,8.2],[0,8.2]];
        arc(k,hub,[0,Math.PI/2],2,'rib');
        for (const turn of [p=>p,([x,y,z])=>[y,x,z]]) k.face([[0,0,0],...hub.map(([r,z])=>[r,0,z])].map(turn),turn([1,1,4]),'rib');
        for (let i=0;i<3;i++) {
            const a=(i+.5)*Math.PI/6, put=([u,v,z])=>[v*Math.cos(a)-u*Math.sin(a),v*Math.sin(a)+u*Math.cos(a),z];
            if (i!==1) rib(k,put,-3,3,21.03);
        }
    });
}

// A quarter of a round pillar, one floor tall. Floors stack without a gap.
function pillar(k) {
    const side=[[20,0],[20,1.6],[19.2,2.1],[19.2,17],[20,17.4],[20,18.8],[18.4,19.95],[13,19.95],[12.4,19.3],[11.6,19.95],[6.6,19.95],[5.6,18.9],[2.6,18.9],[2,19.7],[0,19.7]];
    k.within(([x,y,z])=>[x-12,y-12,z],()=>{
        arc(k,side,[0,Math.PI/2],5,band=>band===2 ? 'panel' : band===9 || band===8 ? 'band' : 'shell');
        for (const turn of [p=>p,([x,y,z])=>[y,x,z]]) k.face([[0,0,0],...side.map(([r,z])=>[r,0,z])].map(turn),turn([10,1,9]),'end');
        for (const i of [0,1,3,4]) {
            const a=(i+.5)*Math.PI/10, put=([u,v,z])=>[v*Math.cos(a)-u*Math.sin(a),v*Math.sin(a)+u*Math.cos(a),z];
            const quad=(z,Z,x,out,ink)=>k.face([[-x,out,z],[x,out,z],[x,out,Z],[-x,out,Z]].map(put),put([0,out-3,z]),ink);
            quad(2.4,16.8,2.1,19.9,'rib');
            for (const u of [-2.1,2.1]) k.face([[u,18.6,2.4],[u,19.9,2.4],[u,19.9,16.8],[u,18.6,16.8]].map(put),put([0,19,9]),'rib');
            quad(2.8,4.4,1.5,19.95,'spot');
            quad(13.8,15.4,1.5,19.95,'spot');
        }
        // A pointed lamp hood on the diagonal.
        const a=Math.PI/4, put=([u,v,z])=>[v*Math.cos(a)-u*Math.sin(a),v*Math.sin(a)+u*Math.cos(a),z];
        for (const s of [-1,1]) k.loft([18.6,20.1].map(v=>[[s*4.6,v,2.2],[s*2.2,v,2.2],[0,v,9.6],[0,v,14]].map(put)),s<0 ? 'glow' : 'hood');
    });
}

const inks={shell:70,panel:78,rib:167,spot:142,band:143,end:66,glow:246,hood:141};
const surface=()=>'paint';
const quarters=(first,yaws)=>yaws.map((yaw,i)=>({cells:{['37F'+(first+i)]:[0,0,0]},at:middle,yaw}));
export default [
    {name:'Base duct straight',placed:138,copies:[{cells:{'37F74':[0,0,0]},at:middle},{cells:{'37F73':[0,0,0]},at:middle,yaw:90}],look:inks,surface,build:straight},
    {name:'Base duct junction',placed:24,copies:[['37F53',0],['37F56',180],['37F54',90],['37F55',-90]].map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},at:middle,yaw})),look:inks,surface,build:junction},
    {name:'Base duct bend',placed:48,copies:quarters(65,[0,90,-90,180]),look:inks,surface,build:bend},
    {name:'Base pillar quarter',placed:144,copies:quarters(57,[0,90,-90,180]),look:inks,surface,build:pillar},
];
