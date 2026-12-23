// Blue steel freight crates with a sunk lid and a lifting boss. Port stacks two
// of them in one tile, and the maps hold hundreds, so each face earns its place.
import {circle} from './parts.js';

// `tiers` are the heights of the crates in the stack, bottom first.
function crate(k,{tiers,wide=11.6,deep=11.6}) {
    const top=tiers.reduce((sum,h)=>sum+h), sink=.8/k.tall, soft=.45;
    for (const [yaw,half,reach] of [[0,wide,deep],[90,deep,wide],[180,wide,deep],[-90,deep,wide]]) k.at([0,0],yaw,()=>{
        const plate=([x,z],[X,Z],ink,[left,right,low,high]=[0,0,0,0])=>
            k.face([[x,reach+left+low,z],[X,reach+right+low,z],[X,reach+right+high,Z],[x,reach+left+high,Z]],[0,0,(z+Z)/2],ink);
        plate([-half,0],[half,top-soft/k.tall],'body');
        // Four steel bars slope in to each panel. They butt instead of sharing
        // corners, which would blend their shading.
        let z=0;
        for (const h of tiers) {
            const x=half-1.5, X=x-1.05, low=z+.6, high=z+h-1.35, bar=.62, out=.24;
            plate([-x,low],[x,low+bar],'trim',[0,0,out,.02]);
            plate([-x,high-bar],[x,high],'trim',[0,0,.02,out]);
            plate([-x,low+bar],[-X,high-bar],'trim',[out,.02,0,0]);
            plate([X,low+bar],[x,high-bar],'trim',[.02,out,0,0]);
            z+=h;
        }
    });
    // A raised lip runs round the sunk lid.
    const ring=(i,z)=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([x,y])=>[x*(wide-i),y*(deep-i),z]);
    const band=(a,b,ink)=>a.forEach((p,j)=>k.face([p,a[(j+1)%4],b[(j+1)%4],b[j]],[0,0,-60],ink));
    band(ring(0,top-soft/k.tall),ring(soft,top),'lip');
    band(ring(soft,top),ring(1.5,top),'lip');
    band(ring(1.5,top),ring(1.9,top-sink),'lid');
    k.face(ring(1.9,top-sink),[0,0,0],'lid');
    const boss=(r,z)=>circle(8,a=>[r*Math.cos(a),r*Math.sin(a),z]), rise=[boss(2.6,top-sink),boss(2.1,top-.1)];
    rise[0].forEach((p,j)=>k.face([p,rise[0][(j+1)%8],rise[1][(j+1)%8],rise[1][j]],[0,0,top-sink],'boss'));
    k.face(rise[1],[0,0,0],'boss');
}

const surface=key=>({trim:'steel',boss:'matte'})[key] ?? 'paint';
const port=(tag,...tiers)=>({cells:{[tag]:[0,0,0]},at:[12,12,0],shape:{tiers}});
const astro=(tag,height,at=[12,12],deep=11.6)=>({cells:{[tag]:[0,0,0]},at,shape:{tiers:[height],deep}});

export const portCrate={
    name:'Port freight crate',
    placed:1394,
    copies:[port('08F136',5),port('08F137',10),port('08F11',10,4.5),port('08F12',10,9.5)],
    look:{body:100,lid:199,lip:110,trim:25,boss:241},
    surface,
    build:crate,
};
export const astroCrate={
    name:'Spaceport supply crate',
    placed:77,
    copies:[astro('10F191',4.5,[12,17],6.6),astro('10F193',9.5,[12,17],6.6),astro('10F194',4.5),astro('10F195',10.5)],
    look:{body:199,lid:199,lip:98,trim:108,boss:60},
    surface,
    build:crate,
};
