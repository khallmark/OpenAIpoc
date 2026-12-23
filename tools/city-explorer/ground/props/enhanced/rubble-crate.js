// The warehouse crate on a scorched pallet over a heap of rubble. The sprite is
// a little taller than a storey, so the heap is lower than drawn.
import {crates} from '../decor.js';
import {random} from '../plants.js';

const base=7.2;
function heap(k) {
    const rnd=random(2751), n=9, step=23.6/(n-1);
    // A lumpy mound that falls away to the edges of the cell.
    const at=Array.from({length:n},(_,j)=>Array.from({length:n},(_,i)=>{
        const x=i*step-11.8, y=j*step-11.8, edge=Math.min(i,j,n-1-i,n-1-j);
        return [x+(edge ? rnd()-.5 : 0)*1.6,y+(edge ? rnd()-.5 : 0)*1.6,edge ? edge===1 ? 3.6+rnd()*1.3 : 5.4+rnd()*.8 : 1+rnd()*1.6];
    }));
    for (let j=1;j<n;j++) for (let i=1;i<n;i++) {
        const [a,b,c,d]=[at[j-1][i-1],at[j-1][i],at[j][i],at[j][i-1]], ink=()=>['dirt','earth','ash'][Math.floor(rnd()*3)];
        k.face([a,b,c],[0,0,-60],ink()); k.face([a,c,d],[0,0,-60],ink());
    }
    // Broken blocks and bent scraps stick out round the foot.
    for (let i=0;i<20;i++) {
        const a=i*2.399, q=[Math.cos(a),Math.sin(a)], m=Math.max(...q.map(Math.abs)), r=8.9+rnd(), s=.8+rnd()*1.1, z=1.4+rnd()*2.7, tilt=rnd()*1.2-.6;
        k.at([q[0]/m*r,q[1]/m*r,z],i*47,()=>k.within(([x,y,h])=>[x,y,h+x*tilt/k.tall],()=>
            k.loft([[-1,1],[.6,.92],[1,.6]].map(([h,e])=>[[-s*e,-s*.7*e],[s*e,-s*.6*e],[s*.8*e,s*.7*e],[-s*.9*e,s*.6*e]].map(([x,y])=>[x,y,h*s*.55])),i%4===0 ? 'steel' : i%3 ? 'stone' : 'brick')));
    }
}
function pallet(k) {
    for (let i=0;i<5;i++) k.box([-11.6,-10.9+i*4.5,base-.75],[11.6,-7.1+i*4.5,base],'plank');
    for (const x of [-10.6,0,10.6]) k.box([x-.8,-11.2,base-1.5],[x+.8,11.2,base-.75],'bearer');
}

export default {
    name:'Crate on rubble',
    placed:22,
    copies:[{cells:{'27F51':[0,0,0]}}],
    look:{pale:169,warm:170,dull:170,post:170,frame:170,brace:173,joint:78,plank:162,bearer:161,dirt:66,earth:134,ash:240,stone:42,brick:168,steel:24},
    surface:key=>({dirt:'stone',earth:'stone',ash:'stone',stone:'stone',brick:'stone',steel:'steel',joint:'matte'})[key] ?? 'wood',
    build:k=>{ heap(k); pallet(k); crates(k,[[0,0,base,0]]); },
};
