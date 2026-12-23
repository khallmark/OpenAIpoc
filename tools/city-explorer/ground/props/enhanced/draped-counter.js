// A wide wooden counter whose outer sides are hung with pleated gold cloth.
import {outline, plate, snug} from './counter-runs.js';

const top=10.2, under=8.7;

// `sides` says what the north, east, south and west sides are: cloth, a plain
// panel, or an end that meets the next piece.
function counter(k,{reach:[X,Y],sides,round}) {
    const points=outline({box:[-12,-12,X,Y],round,r:7,steps:4}), names=['nw','ne','se','sw'];
    const kinds=names.flatMap((name,i)=>[...(name===round ? Array(4).fill('f') : []),sides[i]]);
    const wall=(a,b,ink)=>{
        const way=[-(b[1]-a[1]),b[0]-a[0]];
        k.face([[...a,0],[...b,0],[...b,under],[...a,under]],[(a[0]+b[0])/2+way[0],(a[1]+b[1])/2+way[1],under/2],ink);
    };
    const n=points.length, start=kinds.findIndex(s=>s!=='f');
    let cloth=[];
    const hang=()=>{
        if (!cloth.length) return;
        // Whole pleats, so each piece starts and stops on a ridge.
        const run=[0];
        for (let i=1;i<cloth.length;i++) run.push(run[i-1]+Math.hypot(cloth[i][0]-cloth[i-1][0],cloth[i][1]-cloth[i-1][1]));
        const count=2*Math.round(run.at(-1)/4), pleats=Array.from({length:count+1},(_,m)=>{
            const want=run.at(-1)*m/count, i=Math.max(1,run.findIndex(v=>v>=want-1e-9)), [a,b]=[cloth[i-1],cloth[i]], size=run[i]-run[i-1];
            const way=[(b[0]-a[0])/size,(b[1]-a[1])/size], s=want-run[i-1], deep=m%2 ? .9 : 0;
            return [a[0]+way[0]*s-way[1]*deep,a[1]+way[1]*s+way[0]*deep];
        });
        for (let i=1;i<=count;i++) wall(pleats[i-1],pleats[i],i%2 ? 'cloth' : 'fold');
        cloth=[];
    };
    for (let i=0;i<n;i++) {
        const j=(start+i)%n, a=points[j], b=points[(j+1)%n];
        if (kinds[j]==='f') cloth.push(...(cloth.length ? [b] : [a,b]));
        else { hang(); wall(a,b,kinds[j]==='p' ? 'panel' : 'end'); }
    }
    hang();
    const free=[...'nesw'].filter((_,i)=>sides[i]!=='c').join('');
    plate(k,{box:[-12,-12,12,12],free,round,r:4,steps:3},[[0,under],[0,top-.25],[.25,top]],(band,j)=>j<0 && band ? 'top' : 'edge');
}

const at=(tag,reach,sides,round)=>({cells:{[tag]:[0,0,0]},shape:{reach,sides,...(round && {round})}});
export default {
    name:'Draped counter',
    placed:434,
    copies:[
        at('07F58',[8,12],'cfcp'), at('07F60',[12,8],'pcfc'), at('07F61',[12,12],'fcpc'),
        at('07F64',[12,12],'fccp','nw'), at('07F59',[8,12],'ffcc','ne'), at('07F65',[8,8],'cffc','se'), at('07F62',[12,8],'ccfp','sw'),
    ],
    look:{top:176,edge:117,cloth:169,fold:247,panel:246,end:119},
    surface:key=>key==='cloth' || key==='fold' ? 'fabric' : key==='panel' ? 'paint' : 'wood',
    build:snug((k,shape={reach:[12,8],sides:'pcfc'})=>counter(k,shape)),
};
