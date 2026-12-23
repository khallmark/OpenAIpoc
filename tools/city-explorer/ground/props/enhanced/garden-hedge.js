// A clipped hedge that fills its tile, so a row of them reads as one wall.
import {painted, random} from '../plants.js';

const high=12.4, half=12, mix=(a,b,t)=>a+(b-a)*t;

function hedge(k,{leaf}) {
    const rnd=random(5077), patch=painted(leaf,rnd), n=4;
    const square=[[0,1],[1,1],[1,0],[0,0]];
    // Heights repeat across the tile, so the tops of neighbors meet.
    const lump=Array.from({length:n*n},()=>high-1.1*rnd());
    const top=(i,j)=>[(i/n*2-1)*half,(j/n*2-1)*half,lump[(i%n)*n+j%n]];
    for (let i=0;i<n;i++) for (let j=0;j<n;j++)
        k.face([top(i,j),top(i+1,j),top(i+1,j+1),top(i,j+1)],[0,0,-40],patch(square,7));
    // Clipped sides swell a little between the corners.
    for (const [side,at] of [(i,d,z)=>[i,d,z],(i,d,z)=>[i,-d,z],(i,d,z)=>[d,i,z],(i,d,z)=>[-d,i,z]].entries()) {
        const row=Array.from({length:3},(_,m)=>Array.from({length:n+1},(_,i)=>{
            const x=(i/n*2-1)*half, d=half-(i%n && m<2 ? mix(.7,1.5,rnd()) : 0);
            const [a,b]=side<2 ? [i,side ? 0 : n] : [side===2 ? n : 0,i];
            return at(x,d,m===2 ? top(a,b)[2] : m*high*.45);
        }));
        for (let m=1;m<3;m++) for (let i=0;i<n;i++)
            k.face([row[m-1][i],row[m-1][i+1],row[m][i+1],row[m][i]],[0,0,high/2],patch(square,7));
    }
    // Sprigs stand out of the clipped faces.
    const hold=v=>Math.max(-half,Math.min(half,v));
    const sprig=(middle,across,along,normal)=>{
        const turn=rnd()*6, size=mix(2.2,3.1,rnd());
        for (let j=0;j<3;j++) {
            const a=turn+j*2.1+rnd()*.5, u=Math.cos(a), v=Math.sin(a), tilt=mix(.25,.6,rnd());
            const p=(s,t,o)=>[0,1,2].map(m=>middle[m]+(across[m]*s+along[m]*t+normal[m]*o)*size/(m===2 ? k.tall : 1)).map((q,m)=>m<2 ? hold(q) : Math.max(0,Math.min(high+.8,q)));
            const root=p(0,0,0), tip=p(u,v,tilt), left=p(u*.5-v*.42,v*.5+u*.42,tilt*.35), right=p(u*.5+v*.42,v*.5-u*.42,tilt*.35), under=p(u*.5,v*.5,-2);
            k.face([root,left,tip,right],under,patch([[.5,0],[0,.5],[.5,1],[1,.5]],5));
        }
    };
    for (let i=0;i<5;i++) for (let j=0;j<5;j++)
        sprig([(i+mix(.2,.8,rnd()))*4.8-half,(j+mix(.2,.8,rnd()))*4.8-half,high-.6],[1,0,0],[0,1,0],[0,0,1]);
    for (let i=0;i<4;i++) for (let j=0;j<2;j++) {
        const s=()=>(i+mix(.2,.8,rnd()))*6-half, z=()=>(j+mix(.25,.8,rnd()))*high*.48;
        for (const d of [-1,1]) {
            sprig([s(),d*(half-1.3),z()],[1,0,0],[0,0,1],[0,d,0]);
            sprig([d*(half-1.3),s(),z()],[0,1,0],[0,0,1],[d,0,0]);
        }
    }
}

export default {
    name:'Clipped hedge',
    placed:80,
    copies:[{cells:{'11F167':[0,0,0]},shape:{leaf:[1,24,46,51]}}],
    surface:()=>'leaf',
    soft:true,
    build:hedge,
};
