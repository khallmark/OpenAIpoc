// A prop maker's bench with a cluttered white top, and a cot with a ribbed
// footboard. They stand in rows end to end. The sprites hide the backs, which are plain.
import {circle} from '../machines.js';
import {rod, plain, bead} from './film-parts.js';

function bench(k) {
    plain(k,[1,0,2.8],[2,24,10],'side');
    plain(k,[1.9,0,2.8],[22.6,.8,10],'side');
    plain(k,[1.6,.5,2],[22,23.3,3],'dark');
    plain(k,[0,0,10],[24,24,10.7],'top');
    // The end is ribbed, with a dark panel of switches.
    plain(k,[1.9,22.8,2.8],[22.8,23.4,10],'side');
    for (let i=0;i<8;i++) if (i<4 || i>6) plain(k,[1.4+i*2.75,23.3,2.6],[2.9+i*2.75,23.85,9.6],'rib');
    plain(k,[13,23.2,3.6],[20.4,23.7,8.4],'dark');
    for (const x of [14.6,18]) plain(k,[x,23.6,5],[x+1.2,23.85,6.2],'amber');
    // Open shelves and drawers face the room.
    plain(k,[2,.8,6],[22.6,22.8,6.5],'side');
    for (const y of [0,8,15.4,23]) plain(k,[21.6,Math.max(.05,y),2.8],[22.8,Math.min(23.9,y+.8),10],'side');
    for (const [y,Y,z,Z] of [[.9,7.8,7.7,9.8],[8.9,15.2,7.7,9.8],[16.3,22.8,3.2,5.7],[.9,7.8,3.2,4.3]]) {
        plain(k,[4,y,z],[23.2,Y,Z],'drawer');
        plain(k,[23.2,(y+Y)/2-1.2,(z+Z)/2-.15],[23.6,(y+Y)/2+1.2,(z+Z)/2+.15],'steel');
    }
    for (const [y,Y,z,Z,ink] of [[17,21.6,6.5,8.6,'rib'],[9.4,12,3,5,'steel'],[12.4,14.8,3,4.4,'rib'],[1.4,4,4.3,5.6,'steel']]) plain(k,[12,y,z],[21.4,Y,Z],ink);
    // Clutter: a framed picture, paper, a black bag, color swatches and two gauges.
    k.at([11,13,10.7],8,()=>{
        plain(k,[-3.2,-2.6,0],[3.2,2.6,.35],'gilt');
        plain(k,[-2.4,-1.8,.3],[1,1.8,.45],'brown');
    });
    k.at([15.6,7.4,10.7],-12,()=>plain(k,[-2.4,-3.2,0],[2.4,3.2,.1],'paper'));
    k.loft([[0,1.9],[.7,2.1],[1.4,1.4],[1.8,.6]].map(([z,r])=>circle(r,8).map(([a,b])=>[12.4+a*1.1,2.8+b*.9,10.7+z])),'dark');
    ['blue','teal','sky','amber'].forEach((ink,i)=>plain(k,[19.2,2+i*1.9,10.7],[22,3.6+i*1.9,10.85],ink));
    for (const [x,y] of [[2.6,8],[3.2,15.4]]) {
        rod(k,[[x,y,10.7],[x,y,12.6]],.25,'steel');
        bead(k,[x,y,13],[.9,.9,.9],'steel');
    }
    k.lathe([[1.1,10.7],[1.2,12.2],[1,12.2],[.9,11]],'steel',{at:[6.4,20],sides:3});
}

function cot(k) {
    for (const x of [2.4,21.6]) for (const y of [2.6,18]) plain(k,[x-1.1,y-1.1,2],[x+1.1,y+1.1,4.2],'dark');
    for (const x of [1,22]) plain(k,[x,1.4,3.8],[x+1.4,21.4,6],'wood');
    plain(k,[2.2,1.4,3.8],[22.2,2.6,5.4],'wood');
    // A quilted mattress: five padded rolls.
    for (let i=0;i<5;i++) {
        const y=1.6+i*3.7;
        k.loft([[5.1,0],[6.2,0],[6.7,.7]].map(([z,e])=>[[2+e,y+e],[22.4-e,y+e],[22.4-e,y+3.7-e],[2+e,y+3.7-e]].map(p=>[...p,z])),'cloth');
    }
    // A pale headboard with a gap below it.
    plain(k,[.4,.1,7.5],[23.6,1.4,9.9],'top');
    for (const x of [.6,21.8]) plain(k,[x,.2,2],[x+1.6,1.2,7.6],'side');
    // The footboard rises to an arch, with an oval mirror and a yellow lamp.
    const crest=x=>9.4+2.6*Math.exp(-(((x-8)/5.5)**2)), n=12;
    for (let i=0;i<n;i++) {
        const x=.4+i*23.2/n, X=x+23.2/n, ring=(y,d)=>[[x+d,y,2],[X-d,y,2],[X-d,y,crest(X)],[x+d,y,crest(x)]];
        k.loft([ring(21.4,0),ring(23.3,0),ring(23.7,.35)],i%2 ? 'rib' : 'side');
    }
    k.within(([x,y,z])=>[7.8+x,23.7+z*k.tall,8.1+y/k.tall],()=>{
        k.lathe([[4,0],[4,.12],[3.5,.14]],'steel',{sides:4,squash:[.85,1]});
        k.lathe([[3.5,.1],[0,.1]],'mirror',{sides:4,squash:[.85,1]});
    });
    k.lathe([[1.5,10],[1.7,10.2],[1.2,11.6],[.6,12.4],[0,12.5]],'amber',{at:[16,22],sides:3});
    plain(k,[14.4,20.8,9.4],[17.6,23.2,10],'dark');
}

const look={side:239,rib:25,dark:135,top:233,drawer:70,steel:234,gilt:159,brown:181,paper:230,blue:200,teal:225,sky:100,amber:249,wood:168,cloth:239,mirror:70};
const surface=key=>({steel:'steel',top:'paint',gilt:'gold',paper:'paper',wood:'wood',cloth:'fabric',mirror:'chrome',amber:'glaze',side:'paint',rib:'paint',drawer:'paint'})[key] ?? 'plastic';
export default [
    {name:'Film prop bench',placed:12,copies:[{cells:{'50F207':[0,0,0]},at:[0,0,0]}],look,surface,build:bench},
    {name:'Film cot',placed:7,copies:[{cells:{'50F206':[0,0,0]},at:[0,0,0]}],look,surface,build:cot},
];
