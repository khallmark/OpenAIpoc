// Tables on one foot: a square cafe table and its small stand, a drum table with an
// inlaid top, and a dark lounge table with blue glassware.
import {disc, molding, rect} from './table-parts.js';
import {goblet} from './table-wares.js';

function cafe(k, small) {
    const r=small ? 3.6 : 7.5, z=small ? 7.8 : 11.2, foot=small ? 3.9 : 5.4;
    molding(k,rect([-r,-r],[r,r],.3),[[.5,z-.7],[0,z-.45],[0,z-.15],[.2,z]],'rim',{top:'rim',bottom:'rim'});
    if (!small) molding(k,rect([-4.2,-4.2],[4.2,4.2]),[[0,z],[.12,z+.06]],'panel',{top:'panel'});
    k.lathe([[.95,1],[.7,1.7],[.55,2.2],[.55,z-1.6],[1.6,z-.6]],'stem',{sides:4});
    for (let i=0;i<5;i++) k.at([0,0],i*72+45,()=>k.tube([[0,0,1.7],[foot*.55,0,1.3],[foot,0,.25]],[.6,.5,.4],'stem',3));
}

function drum(k) {
    k.lathe([[0,7.2],[11.2,7.2],[11.8,7.45],[11.9,7.8],[11.6,8.1],[11,8.2]],'edge',{sides:28});
    disc(k,11,8.2,28,'top');
    // Staggered inlays, laid flush across the whole top.
    k.at([0,0],-45,()=>{
        for (let row=-3;row<=3;row++) for (let i=-2;i<=2;i++) {
            const x=i*5.6+(row&1 ? 2.8 : 0), y=row*2.9, w=2, d=.85;
            if (Math.hypot(Math.abs(x)+w,Math.abs(y)+d)>11) continue;
            k.face([[x-w,y-d*.6,8.23],[x-w*.5,y-d,8.23],[x+w,y-d*.8,8.23],[x+w,y+d*.6,8.23],[x+w*.4,y+d,8.23],[x-w,y+d*.8,8.23]],[x,y,0],'inlay');
        }
    });
    // Upright staves make the drum.
    const n=20, ring=z=>Array.from({length:n*2},(_,i)=>{ const a=(i>>1)*2*Math.PI/n+(i&1 ? .22 : 0), r=i&1 ? 6.9 : 7.3; return [r*Math.cos(a),r*Math.sin(a),z]; });
    k.loft([ring(0),ring(7.2)],(_,j)=>j&1 ? 'gap' : 'stave',{caps:false});
}

const T=5.8;
const glassware={
    // A tall blade of blue glass that sweeps out into its foot.
    sculpture:k=>k.at([-.4,-.2,T],-45,()=>k.loft([[3.7,3.1,0,0],[3.6,3,.5,0],[2.7,2.1,1.2,-.4],[2,1.5,2.4,-.7],[1.8,1.3,5,-.6]].map(([a,b,z,x])=>
        Array.from({length:14},(_,i)=>{ const t=i*Math.PI/7; return [x+a*Math.cos(t),b*Math.sin(t),z]; })).concat([Array.from({length:14},(_,i)=>{
            const t=i*Math.PI/7, x=1.6*Math.cos(t); return [x-.4,1.1*Math.sin(t),7.7+x*.4]; })]),'glass')),
    bottle:k=>{
        k.lathe([[0,0],[1.35,0],[1.4,.3],[1.4,2.4],[1,3],[.45,3.4],[.42,4.7],[.55,4.75],[.55,5],[0,5]],'glass',{at:[1.2,-2.2],sides:4});
        k.at([-2.4,.4],0,()=>goblet(k,0,0,'glass'));
    },
    glasses:k=>{ for (const [x,y] of [[-3.4,2.4],[-1.2,4.4],[-1.4,1.6]]) k.within(([u,v,z])=>[x+u*1.35,y+v*1.35,z*1.25],()=>goblet(k,0,0,'glass')); },
};
function lounge(k, item) {
    k.lathe([[0,4.5],[8.6,4.5],[10.1,4.75],[10.7,5.2],[10.5,5.55],[10,T],[0,T]],b=>b<1 ? 'foot' : b<5 ? 'edge' : 'top',{sides:28});
    k.lathe([[7,0],[7.5,.4],[7.6,1.3],[6.8,2.1],[5,2.7],[4.4,3.2],[4.8,3.9],[6.4,4.5]],'foot',{sides:9});
    if (item==='sculpture') glassware[item](k);
    else k.at([0,0,T],0,()=>glassware[item](k));
}

const one=(tag,look,more)=>({cells:{[tag]:[0,0,0]},look,...more});
export default [
    {name:'Cafe table',placed:62,surface:key=>key==='stem' ? 'steel' : 'plastic',build:cafe,copies:[
        one('08F225',{rim:225,panel:232,stem:235}), one('10F199',{rim:125,panel:230,stem:235}), one('10F198',{rim:125,panel:230,stem:235},{shape:'small',at:[11,13]})]},
    {name:'Inlaid drum table',placed:26,surface:()=>'wood',build:drum,copies:[
        one('12F119',{top:158,edge:159,inlay:114,stave:205,gap:206}), one('15F98',{top:158,edge:159,inlay:114,stave:205,gap:206},{at:[12,12,0]})]},
    {name:'Lounge table',placed:28,surface:key=>key==='glass' ? 'glass' : 'stone',build:lounge,
        copies:[['15F54','sculpture'],['15F55','bottle'],['15F56','glasses']].map(([tag,shape])=>one(tag,{top:53,edge:58,foot:241,glass:100},{shape}))},
];
