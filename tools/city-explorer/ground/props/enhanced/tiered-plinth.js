// A low platform with a flat top and five lipped tiers. Units walk over it, so
// the top stays at the sprite's 12.5 units. The People Tubes record agrees; the
// Shopping Mall record says 15.
// The middle repeats on some maps, so each tile is its own piece. The sprites
// hide the straight rear side, drawn plain, and the turn at the far end.
import {pick} from './surface.js';

const rear=4.5, top=12.5;
// Each tier's lip: how far out it reaches, how far along the near end and the
// far end it goes, and its height.
const lips=[[15.2,10.5,4.2,11.5],[17.5,14,3.2,9.25],[19.7,17.2,2.2,7],[22.1,20.6,1.2,4.75],[24,23.7,.3,2.5]];

// The section from the top plate outward: a tread down to each lip, then the
// dark slot under it.
const levels=[[11.3,9.4,5.2,12.1,'step']];
lips.forEach(([x,near,far,z],i)=>{
    levels.push([x,near,far,z,'step'],[x,near,far,z-.6,'lip'],[x-1.1,near-1.3,far+.7,z-.8,'gap']);
    if (i<lips.length-1) levels.push([x-.9,near-1.1,far+.6,lips[i+1][3]+.9,'gap']);
});
levels.push([22.9,22.4,1,.5,'gap']);

function tiers(k,part) {
    const rings=levels.map(([x,near,far,z])=>{
        if (part==='middle') return [[x,0,z],[x,24,z],[rear,24,z],[rear,0,z]];
        const front=part==='front', end=front ? near : far, r=front ? 7.5 : 2, way=front ? 1 : -1;
        const turn=Array.from({length:8},(_,i)=>{
            const a=i*Math.PI/14;
            return [10+(x-10)*Math.cos(a)**.85,end-way*r*(1-Math.sin(a)**.85),z];
        });
        const seam=front ? 0 : 24;
        return [[x,seam,z],...turn,[6.4,end-way*.4,z],[5,end-way*1.4,z],[rear,end-way*3,z],[rear,seam,z]];
    });
    // Closes the corner the top plate cuts across.
    k.face(rings[0],[12,12,0],'step');
    const n=rings[0].length, seams=part==='middle' ? [1,3] : [n-1];
    for (let i=1;i<rings.length;i++) for (let j=0;j<n;j++) {
        if (seams.includes(j)) continue;
        const [a,b,c,d]=[rings[i-1][j],rings[i-1][(j+1)%n],rings[i][(j+1)%n],rings[i][j]];
        // Slots face down and treads face up, so take each side from the way
        // the section runs: outward is to the left of the walk down.
        const mid=[0,1,2].map(m=>(a[m]+b[m]+c[m]+d[m])/4), out=[b[1]-a[1],a[0]-b[0]], size=Math.hypot(...out)||1, turn=part==='back' ? -1 : 1;
        const [ox,oy]=out.map(v=>v*turn/size), fall=levels[i-1][3]-levels[i][3], run=((c[0]+d[0]-a[0]-b[0])*ox+(c[1]+d[1]-a[1]-b[1])*oy)/2;
        k.face([a,b,c,d],[mid[0]-ox*fall,mid[1]-oy*fall,mid[2]-run],j>=n-(part==='middle' ? 2 : 4) ? 'back' : levels[i][4]);
    }
}

function plinth(k,part) {
    tiers(k,part);
    const outline={
        front:[[0,0],[11.6,0],[11.6,7.8],[10.9,10.2],[8.8,13],[6.4,15],[3.8,15.8],[0,16]],
        middle:[[0,0],[11.6,0],[11.6,24],[0,24]],
        back:[[0,0],[1,0],[4.8,1.8],[9.8,5.8],[11.2,7.6],[11.6,9.4],[11.6,24],[0,24]],
    }[part];
    k.prism(outline,'z',12.05,top,'top');
    if (part==='front') k.lathe([[3.1,top],[2.9,top+.2],[2.1,top+.38],[0,top+.45]],'lens',{at:[7.2,4.1],sides:10,squash:[1,1.25]});
    if (part==='back') {
        for (const [r,z,ink] of [[2.7,.2,'plate'],[2,.3,'gap'],[1.2,.4,'plate']]) k.box([7-r,9.4-r,top-.1],[7+r,9.4+r,top+z],ink);
    }
}

const copies=(tags,look)=>tags.map((tag,i)=>({cells:{[tag]:[0,0,0]},shape:['front','middle','back'][i],at:[12,12,0],look}));

export default {
    name:'Tiered plinth',
    placed:30,
    copies:[
        ...copies(['12F108','12F109','12F110'],{top:135,back:135,step:70,lip:25,gap:244,lens:230,plate:235}),
        ...copies(['35F172','35F173','35F174'],{top:77,back:77,step:70,lip:238,gap:244,lens:230,plate:28}),
    ],
    surface:pick({lip:'steel',step:'steel',plate:'steel',lens:'glaze',top:'paint',back:'paint'},'matte'),
    build:(k,part)=>k.within(([x,y,z])=>[x-12,y-12,z],()=>plinth(k,part)),
};
