// Shapes shared by the alien plants. They are drawn in map units inside their
// own tile: x and y from 0 to 24 and heights from 0 to 20, where the floor's top
// is at 2. Every kind therefore places its copies at the tile's corner.
import {circle} from './parts.js';
import {random} from '../plants.js';
import {clip} from '../../shapes.js';

export {circle, random};
export const corner=[0,0,0];
export const mix=(a,b,t)=>a+(b-a)*t;
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
// The kit with every face, after any `within`, handed to `send` first.
function through(k,send) {
    let place=p=>p;
    const within=(transform,draw)=>{
        const old=place;
        place=p=>old(transform(p));
        draw();
        place=old;
    };
    return {...k,within,face:(points,core,ink,both)=>send(points.map(place),place(core),ink,both)};
}
// The middle of a face and its normal by the order of its corners.
function facing(points,tall) {
    const m=[0,1,2].map(i=>points.reduce((n,p)=>n+p[i],0)/points.length), n=[0,0,0];
    points.forEach((p,i)=>{
        const q=points[(i+1)%points.length], [a,b,c]=p.map((v,j)=>v-m[j]), [d,e,f]=q.map((v,j)=>v-m[j]);
        n[0]+=b*f-c*e;
        n[1]+=c*d-a*f;
        n[2]+=(a*e-b*d)/tall;
    });
    const size=Math.hypot(...n);
    return {m,n:n.map(v=>v/(size||1)),size};
}
// Bends what is drawn and keeps each face's outer side, even where the bend
// lays the face flat against a tile edge.
export function hold(k,bend,draw) {
    draw(through(k,(points,core,ink,both)=>{
        const old=facing(points,k.tall), side=old.n.reduce((n,v,i)=>n+v*(old.m[i]-core[i]),0)<0 ? -1 : 1;
        const p=points.map(bend), {m,n,size}=facing(p,k.tall);
        if (size>1e-6) k.face(p,m.map((v,i)=>v-side*n[i]*.05),ink,both);
    }));
}
// Leaves and tips that lean out of their tiles stop just short of the edge, where
// a turned copy could otherwise lose a flat end to rounding.
export const inside=(k,draw,[w,d,h]=[1,1,1])=>hold(k,([x,y,z])=>[clamp(x,.004,24*w-.004),clamp(y,.004,24*d-.004),clamp(z,.004,20*h-.01)],draw);
// The ground point that the original sprites draw at pixel u, v.
export const spot=(u,v)=>[(u-24)/2+v-40,(24-u)/2+v-40];
// How far a root can reach in a direction before it leaves the tile.
export const reach=(a,most=15)=>Math.min(most,11.8/Math.max(Math.abs(Math.cos(a)),Math.abs(Math.sin(a))));

// A face whose corners run counterclockwise when seen from outside.
export function panel(k,points,ink,both) {
    const {m,n}=facing(points,k.tall);
    k.face(points,m.map((v,i)=>v-n[i]*.05),ink,both);
}
// Joins rings that run counterclockwise about their way forward. The ink can
// depend on the band and the side. `ends` closes the first and last ring.
export function skin(k,rings,ink,{ends=[true,true]}={}) {
    const pick=typeof ink==='function' ? ink : ()=>ink, n=rings[0].length;
    for (let i=1;i<rings.length;i++) for (let j=0;j<n;j++) {
        const m=(j+1)%n;
        panel(k,[rings[i-1][j],rings[i-1][m],rings[i][m],rings[i][j]],pick(i-1,j));
    }
    if (ends[0]) panel(k,[...rings[0]].reverse(),pick(0,-1));
    if (ends[1]) panel(k,rings.at(-1),pick(rings.length-2,-1));
}
// An upright growth from rows of [height, radius, x, y]. `lobes` scales the
// radius by angle and row.
export function growth(k,rows,sides,ink,{at=[12,12],lobes=()=>1,ends,phase=0}={}) {
    skin(k,rows.map(([z,r,x=0,y=0],i)=>circle(sides,(a,j)=>{
        const q=r*lobes(a+phase,i,j);
        return [at[0]+x+q*Math.cos(a+phase),at[1]+y+q*Math.sin(a+phase),z];
    })),ink,{ends});
}
// A round growth: `r` across and `h` half as high, in true lengths.
export function ball(k,[x,y,z],r,ink,{sides=10,rows=6,h=r,from=0}={}) {
    growth(k,Array.from({length:rows+1},(_,i)=>{
        const t=(mix(from,1,i/rows)-.5)*Math.PI;
        return [z+h*Math.sin(t)/k.tall,Math.max(.01,r*Math.cos(t))];
    }),sides,ink,{at:[x,y],ends:[false,false]});
}
// A low rib along points that lie on a surface, with the way out at each point.
export function rib(k,points,outs,width,height,ink) {
    const row=points.map((p,i)=>{
        const a=points[Math.max(0,i-1)], b=points[Math.min(points.length-1,i+1)], o=outs[i];
        const t=b.map((v,j)=>(v-a[j])*(j===2 ? k.tall : 1));
        const s=[t[1]*o[2]-t[2]*o[1],t[2]*o[0]-t[0]*o[2],t[0]*o[1]-t[1]*o[0]], n=Math.hypot(...s)||1;
        const w=Array.isArray(width) ? width[i] : width, h=Array.isArray(height) ? height[i] : height;
        const go=(side,out)=>p.map((v,j)=>v+(s[j]/n*side+o[j]*out)/(j===2 ? k.tall : 1));
        return [go(-w,-.15),go(0,h),go(w,-.15)];
    });
    for (let i=1;i<row.length;i++) {
        const [a,b]=[row[i-1],row[i]];
        panel(k,[a[0],a[1],b[1],b[0]],ink);
        panel(k,[a[1],a[2],b[2],b[1]],ink);
    }
}
// The radius of rows of [height, radius] at a height.
export function radius(rows,z) {
    const up=rows[0][0]<rows.at(-1)[0] ? rows : [...rows].reverse();
    const i=clamp(up.findIndex(r=>r[0]>=z),1,up.length-1)||up.length-1, [a,b]=[up[i-1],up[i]];
    return mix(a[1],b[1],clamp((z-a[0])/((b[0]-a[0])||1),0,1));
}
// A loose net of veins round an upright growth, between two heights.
export function net(k,rows,[from,to],{around=7,levels=6,width=.42,height=.35,ink='vein',seed=1,at=[12,12],skip=0,lobes=()=>1}={}) {
    const rnd=random(seed*7919+31), nodes=Array.from({length:levels+1},(_,l)=>Array.from({length:around},(_,i)=>{
        const a=(i+(l%2)/2+(rnd()-.5)*.36)*2*Math.PI/around, end=l===0 || l===levels;
        const z=mix(from,to,(l+(end ? 0 : (rnd()-.5)*.45))/levels), r=radius(rows,z)*lobes(a);
        return {p:[at[0]+r*Math.cos(a),at[1]+r*Math.sin(a),z],o:[Math.cos(a),Math.sin(a),0]};
    }));
    for (let l=0;l<levels;l++) for (let i=0;i<around;i++) for (const step of [0,1]) {
        if (rnd()<skip) continue;
        const a=nodes[l][i], b=nodes[l+1][(i+(l%2 ? step : step-1)+around)%around];
        rib(k,[a.p,b.p],[a.o,b.o],width,height,ink);
    }
}
// Roots that run down a flared base and out over the floor. `top` is where they
// leave the trunk. Each one forks near its tip.
export function roots(k,rows,{count=13,top=9,ink='root',tip=ink,seed=3,width=1.05,least=.84,fork=true,at=[12,12],most=15}={}) {
    const rnd=random(seed*104729+7), foot=radius(rows,2);
    for (let i=0;i<count;i++) {
        const a=(i+(rnd()-.5)*.5)*2*Math.PI/count, bend=(rnd()-.5)*.35, far=reach(a+bend,most)*mix(least,.97,rnd()), high=top*mix(.75,1.1,rnd());
        const place=(t,turn=0)=>{
            const z=t<.62 ? mix(high,2.15,(t/.62)**.8) : 2.12, r=t<.62 ? radius(rows,z) : mix(foot,far,(t-.62)/.38), b=a+bend*t*t+turn;
            const lie=t<.62 ? .75 : 0;
            return {p:[at[0]+r*Math.cos(b),at[1]+r*Math.sin(b),z],o:[Math.cos(b)*lie,Math.sin(b)*lie,Math.sqrt(1-lie*lie)]};
        };
        const line=(ts,w,h,c,turn=()=>0)=>{
            const q=ts.map(t=>place(t,turn(t)));
            rib(k,q.map(v=>v.p),q.map(v=>v.o),w,h,c);
        };
        line([0,.22,.45,.62,.8],[.3,.6,.85,1,.75].map(v=>v*width),[.3,.5,.8,1.1,.95],ink);
        const s=rnd()<.5 ? -1 : 1;
        line([.8,.9,1],[.75,.55,.03].map(v=>v*width),[.95,.6,.02],tip);
        if (fork) line([.72,.84,.95],[.6,.45,.03].map(v=>v*width),[.8,.5,.02],tip,t=>s*(t-.72)*.95);
    }
}
// Draws only the part of a large growth that lies in one map tile. The viewer can
// join tiles into one object only when a map holds every tile of it, starting at
// the corner. Where it doesn't, each tile cuts its own share from the same body.
export function piece(k,at,draw) {
    const low=at.map((v,i)=>v*(i===2 ? 20 : 24)), high=low.map((v,i)=>v+(i===2 ? 19.99 : 24));
    draw(through(k,(points,core,ink,both)=>{
        if ([0,1,2].some(i=>points.every(p=>p[i]<=low[i]+1e-6) && !points.every(p=>Math.abs(p[i]-low[i])<1e-6) || points.every(p=>p[i]>=high[i]))) return;
        const send=(p,q)=>k.face(p.map(v=>v.map((c,i)=>c-low[i])),q.map((c,i)=>c-low[i]),ink,both);
        if (points.every(p=>p.every((v,i)=>v>=low[i] && v<=high[i]))) return send(points,core);
        const middle=list=>[0,1,2].map(i=>list.reduce((n,p)=>n+p[i],0)/list.length), m=middle(points);
        for (let j=2;j<points.length;j++) {
            let p=[points[0],points[j-1],points[j]];
            const q=middle(p).map((v,i)=>v+core[i]-m[i]);
            for (let i=0;i<3 && p.length;i++) {
                p=clip(p,i,low[i],1);
                if (p.length) p=clip(p,i,high[i],-1);
            }
            if (p.length>2) send(p,q);
        }
    }));
}
// A smooth round limb through [x, y, height, radius], closed at both ends.
export function limb(k,path,sides,ink,{ends=[true,true]}={}) {
    const T=k.tall, unit=v=>{ const n=Math.hypot(...v)||1; return v.map(c=>c/n); };
    const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d], real=path.map(([x,y,z])=>[x,y,z*T]);
    let side;
    skin(k,real.map((p,i)=>{
        const a=real[Math.max(0,i-1)], b=real[Math.min(real.length-1,i+1)], way=unit(b.map((v,j)=>v-a[j]));
        const old=side ?? (Math.abs(way[2])>.9 ? [1,0,0] : [0,0,1]), along=old[0]*way[0]+old[1]*way[1]+old[2]*way[2];
        side=unit(old.map((v,j)=>v-along*way[j]));
        const up=cross(way,side), r=path[i][3];
        return circle(sides,t=>[0,1,2].map(j=>(p[j]+r*(Math.cos(t)*side[j]+Math.sin(t)*up[j]))/(j===2 ? T : 1)));
    }),ink,{ends});
}

// A copy turned about the middle of its tile.
export const turned=yaw=>({yaw,at:[[0,0,0],[24,0,0],[24,24,0],[0,24,0]][yaw/90]});
export const finish=(table,rest='leather')=>key=>table[key] ?? rest;
