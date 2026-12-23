// Blue-green alien shrubs: spiky bushes, frilled sacks, trees on purple trunks and
// low curtains of leaf. The bushes work like the park shrubs in shrubs.js, clumps
// of folded leaves painted with patches of their own sprite over a dark core.
import {painted} from '../plants.js';
import {circle, clamp, corner, finish, growth, inside, limb, mix, panel, random, rib, skin, spot} from './alien-parts.js';

const turn=Math.PI*(3-Math.sqrt(5));
// A bush of pointed leaves about [x, y, height], `r` across and `h` half as high.
function bush(k,[x,y,z],r,h,count,leaf,seed,{size=1,spikes=0}={}) {
    const rnd=random(seed*7919+17), patch=painted(leaf,rnd), T=k.tall;
    const hold=([a,b,c])=>[clamp(a,.05,23.95),clamp(b,.05,23.95),clamp(c,1.9,19.95)];
    const large=count>30, sides=large ? 10 : 7, rows=large ? 6 : 4;
    const ring=i=>circle(sides,(a,j)=>{
        const t=(i/rows-.5)*Math.PI*.98, d=large ? .86*(1+.06*Math.sin(j*2.4+i)) : mix(.76,1.02,rnd());
        return hold([x+r*d*Math.cos(t)*Math.cos(a+i*.3),y+r*d*Math.cos(t)*Math.sin(a+i*.3),z+h*d*Math.sin(t)/T]);
    });
    const rings=Array.from({length:rows+1},(_,i)=>ring(i));
    for (let i=1;i<=rows;i++) for (let j=0;j<sides;j++) {
        const n=(j+1)%sides;
        panel(k,[rings[i-1][j],rings[i-1][n],rings[i][n],rings[i][j]],i<3 && large ? 'dark' : patch([[0,1],[1,1],[1,0],[0,0]],6));
    }
    const wide=Math.sqrt(4*Math.PI*r*h/count)*.95*size;
    for (let n=0;n<count;n++) {
        const up=1-2*(n+.5)/count, a=n*turn+rnd()*.5, flat=Math.sqrt(1-up*up), o=[flat*Math.cos(a),flat*Math.sin(a),up];
        const base=[x+r*.84*o[0],y+r*.84*o[1],z*T+h*.84*o[2]], across=[-Math.sin(a),Math.cos(a),0], along=[o[1]*across[2]-o[2]*across[1],o[2]*across[0]-o[0]*across[2],o[0]*across[1]-o[1]*across[0]];
        const at=(u,v,w)=>hold(base.map((c,i)=>c+(across[i]*u+along[i]*v+o[i]*w)*wide).map((c,i)=>i===2 ? c/T : c));
        // Small plants wear single pointed leaves that show from both sides.
        if (!large) {
            const b=rnd()*6, c=Math.cos(b), s=Math.sin(b), w=.3;
            panel(k,[at(-s*w,c*w,0),at(s*w,-c*w,0),at(c*.9,s*.9,.5)],up>-.2 && n%4===0 ? 'spur' : patch([[0,1],[1,1],[.5,0]],5),true);
            continue;
        }
        const leaves=4, start=rnd()*6;
        for (let j=0;j<leaves;j++) {
            const b=start+(j+rnd()*.4)*2*Math.PI/leaves, c=Math.cos(b), s=Math.sin(b), g=mix(.8,1.1,rnd()), w=.34, lift=mix(.12,.42,rnd());
            const root=at(-c*.1,-s*.1,.05), tip=at(c*g,s*g,lift*g), left=at(c*.42*g-s*w,s*.42*g+c*w,.12), right=at(c*.42*g+s*w,s*.42*g-c*w,.12);
            panel(k,[root,right,tip],patch([[.5,0],[1,.5],[.5,1]],5));
            panel(k,[root,tip,left],patch([[.5,0],[.5,1],[0,.5]],5));
            if (up<.2) panel(k,[left,tip,right],'dark');
        }
        // Bright spurs stand out of the outline.
        if (spikes && n%spikes===0 && up>-.5) {
            const p=(u,v,w)=>at(u,v,w), q=[p(-.3,0,.1),p(.15,-.26,.1),p(.15,.26,.1)], tip=p(0,.2,.95);
            for (const [i,j] of [[0,1],[1,2],[2,0]]) panel(k,[q[i],q[j],tip],'spur');
        }
    }
}
// A ruffled funnel of leaf, open at the top.
function frill(k,[x,y],z,r,h,n=9,seed=1,low='leaf') {
    const rnd=random(seed*31+5), sides=n*2, wave=Array.from({length:sides},(_,j)=>j%2 ? mix(.72,.8,rnd()) : mix(1,1.15,rnd()));
    const row=(t,q)=>circle(sides,(a,j)=>[clamp(x+r*q*mix(1,wave[j],t)*Math.cos(a),.05,23.95),clamp(y+r*q*mix(1,wave[j],t)*Math.sin(a),.05,23.95),z+h*(t-(j%2 ? .16*t : 0))]);
    const rings=[row(0,.42),row(.7,.8),row(1,1.02)];
    for (let i=1;i<rings.length;i++) for (let j=0;j<sides;j++) {
        const m=(j+1)%sides;
        panel(k,[rings[i-1][j],rings[i-1][m],rings[i][m],rings[i][j]],i===2 ? 'rim' : low,true);
    }
}

const tops={
    bush(k,{leaf,crown}) {
        bush(k,[12,12,crown ? 8.6 : 9.4],11.2,crown ? 11.2 : 12.2,64,leaf,crown ? 4 : 3,{spikes:4});
        if (crown) {
            growth(k,[[13.2,4.6],[15,3.1],[16.4,2.7]],12,'leaf',{ends:[false,false]});
            frill(k,[12,12],16,6.6,3.6,8,3);
            growth(k,[[16.6,2.4],[16.9,1.6]],10,'dark',{ends:[false,true]});
        }
    },
    // A smooth pleated sack with glowing slits.
    sack(k) {
        const rows=[[1.8,5.5],[2.4,8],[4,10],[6.2,10.9],[8.6,10.3],[11,8.3],[13.2,5.8],[15,3.6],[16.4,2.8]], lobes=(a,i)=>1+.035*Math.cos(12*a)*(i>0 && i<8 ? 1 : 0);
        growth(k,rows,36,b=>b>4 ? 'fresh' : 'leaf',{lobes});
        frill(k,[12,12],16,6.6,3.6,8,3);
        for (let i=0;i<8;i++) {
            const a=(i+.5)*Math.PI/4, o=[Math.cos(a),Math.sin(a),.25], z=i%2 ? [5.4,6.8,9.2,11.4,12.6] : [4,5.6,8.4,10.6,11.8];
            const p=z.map(h=>{ const r=mix(...(()=>{ const j=rows.findIndex(q=>q[0]>=h), [u,v]=[rows[j-1],rows[j]]; return [u[1],v[1],(h-u[0])/(v[0]-u[0])]; })()); return [12+r*o[0],12+r*o[1],h]; });
            rib(k,p,p.map(()=>o),[.2,1.35,1.55,.95,.1],[.05,.35,.4,.35,.05],'rim');
            k.moving({kind:'lamp'},()=>rib(k,p,p.map(()=>o),[.1,.75,.9,.5,.05],[.1,.62,.7,.6,.1],'slit'));
        }
    },
    // Trees and bushes at [u, v] of the foot: crown height, radius and leaves.
    grove(k,{leaf,plants}) {
        plants.forEach(([type,u,v,z,r,count],i)=>{
            const at=spot(u,v).map(c=>clamp(c,r*.8,24-r*.8));
            if (type==='tree') {
                limb(k,[[at[0],at[1],1.7,.85],[at[0]+.3,at[1]-.2,z*.6,.62],[at[0],at[1],z,.7]],7,'trunk');
                bush(k,[...at,z],r,r*1.08,count,leaf,i+7,{size:1.05,spikes:5});
                frill(k,at,1.8,Math.min(5.2,r*1.15),2.6,5,i+2);
            } else if (type==='bush') bush(k,[...at,z],r,r*1.1,count,leaf,i+11,{spikes:4});
            else if (type==='bowl') frill(k,at,1.8,r,z,5,i+2);
            // A leaf pad flat on the ground.
            else growth(k,[[1.8,r],[2.8,r*.7]],6,'fresh',{at,lobes:(a,q,j)=>j%2 ? .82 : 1,ends:[false,true]});
        });
    },
    // A pleated curtain that runs along y and leans at both ends.
    curtain(k) {
        const n=6, folds=Array.from({length:n*2+1},(_,i)=>i/(n*2)), rnd=random(91), wave=folds.map(()=>rnd());
        const row=(t,side)=>folds.map((f,i)=>{
            const bulge=Math.sin(f*Math.PI), out=mix(4.4,2.2,t**.7)+1.5*(i%2)*(1-.3*t)+(t>.8 ? 1.1 : 0);
            const high=7.6-1.4*bulge+(i%2 ? .9 : -.8)*(t>.8 ? 1 : 0)+wave[i]*.7;
            return [12+side*out,mix(.4,23.6,f)+(t-.5)*(f-.5)*-1.2,1.8+t*high];
        });
        for (const side of [-1,1]) {
            const g=[0,.4,.8,1].map(t=>row(t,side));
            for (let i=1;i<4;i++) for (let j=1;j<folds.length;j++) {
                const q=[g[i-1][j-1],g[i-1][j],g[i][j],g[i][j-1]];
                panel(k,side>0 ? q : [...q].reverse(),i===3 ? 'rim' : j%2 ? 'leaf' : 'deep');
            }
            const lip=folds.map((f,i)=>[12,g[3][i][1],g[3][i][2]-1.1]);
            for (let j=1;j<folds.length;j++) {
                const q=[g[3][j-1],g[3][j],lip[j],lip[j-1]];
                panel(k,side>0 ? q : [...q].reverse(),'deep');
            }
            for (const end of [0,folds.length-1]) for (let i=1;i<4;i++) {
                const q=[g[i-1][end],[12,g[i-1][end][1],g[i-1][end][2]],[12,g[i][end][1],i===3 ? lip[end][2] : g[i][end][2]],g[i][end]];
                panel(k,(side>0)===(end===0) ? [...q].reverse() : q,'leaf');
            }
        }
    },
};

const look={leaf:107,fresh:13,deep:156,dark:14,spur:151,rim:151,slit:158,trunk:51};
const kind=(name,placed,build,copies)=>({name,placed,look,surface:finish({trunk:'wood',slit:'glaze'},'leaf'),soft:true,build:(k,shape)=>inside(k,k=>tops[build](k,shape ?? {})),
    copies:copies.map(([tag,shape,pose])=>({cells:{[tag]:corner},at:corner,shape,...pose}))});
const each=(tags,...rest)=>tags.split(' ').map(tag=>[tag,...rest]);
export default [
    kind('Alien teal bush',174,'bush',[...each('40F167 47F167',{leaf:[13,24,32,36]}),...each('39F159 40F159 47F159',{leaf:[13,26,33,38],crown:true})]),
    kind('Alien slit sack',8,'sack',[['47F160']]),
    kind('Alien teal grove',328,'grove',[
        ...each('39F164 47F164',{leaf:[17,15,27,24],plants:[['tree',23,53,13.6,5.6,20]]}),
        ...each('39F163 47F163',{leaf:[20,31,34,41],plants:[['tree',14,43,13.4,4.9,14],['bush',30,53,9.4,5.8,16],['bowl',30,53,2.6,5]]}),
        ...each('40F165 47F165',{leaf:[8,30,20,38],plants:[['bush',14,48,8.4,7.4,18],['bush',25,41,14.4,4.4,12],['tree',38,52,15.4,4.2,12],['bowl',18,56,2,3.8]]}),
        ...each('40F166 47F166',{leaf:[23,32,31,40],plants:[['tree',26,52,10,4.2,12],['pad',15,53,0,2.6],['bush',15,52,3.6,1.9,5],['pad',36,49,0,1.8],['pad',20,58,0,1.4],['pad',33,57,0,.9],['pad',19,47,0,1.4]]})]),
    kind('Alien teal curtain',233,'curtain',[...each('39F161 47F161',undefined),...each('39F162 47F162',undefined,{yaw:270,at:[0,24,0]})]),
];
