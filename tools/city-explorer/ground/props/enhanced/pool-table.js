// A billiard table two tiles long. Its baulk line and D are at -y. Green tables
// have a game in progress, and each facing has its own balls. The brown ones in
// the People Tubes are bare, and one facing stands on runners instead of end frames.
import {circle, rim} from '../machines.js';
import {mirror} from './gym-parts.js';

const W=11.6, L=19.9, cloth=6.95;
// Ball positions read from the sprites: [across, along, ink].
const games={
    long:[[-1.3,9.3,'white'],[-2.8,-1.2,'red'],[2.7,-15,'red']],
    wide:[[8.6,-17.2,'red'],[3.4,-17,'yellow'],[8.4,-9.4,'white'],[-2.6,-6.9,'red'],[2.4,-1.9,'yellow'],[4.4,4.1,'red'],[8.4,4.1,'yellow'],
        [4.9,8.6,'yellow'],[1.4,9.1,'red'],[.9,4.6,'black'],[-2.1,11.6,'yellow'],[8.8,12.1,'red']],
};

function table(k,{game,runners}={}) {
    const ring=([i,z])=>[[W-i,L-i],[i-W,L-i],[i-W,i-L],[W-i,i-L]].map(p=>[...p,z]);
    rim(k,[[.35,4.6],[.2,4.7],[.2,5.9],[0,5.95],[0,6.85],[.05,7.4],[1.3,7.45],[1.35,7.3],[2,7.05],[2.05,cloth]].map(ring),
        b=>b<3 ? 'apron' : b<4 ? 'trim' : b<7 ? 'rail' : 'cloth');
    k.face(ring([2,cloth]),[0,0,0],'cloth');
    k.face(ring([.35,4.6]),[0,0,6],'under');
    mirror(s=>[-1,0,1].forEach(t=>{
        const [x,y]=t ? [s*(W-1.5),t*(L-1.5)] : [s*(W-1.1),0];
        k.face(circle(1.25,8).map(([a,b])=>[x+a,y+b,7.5]),[x,y,0],'pocket');
    }));
    // A baulk line across the cloth and a half circle behind it.
    const strip=(a,b,c,d)=>k.face([a,b,c,d].map(p=>[...p,cloth+.03]),[0,0,0],'line'), y=-10.4, r=4;
    strip([-9.5,y-.18],[9.5,y-.18],[9.5,y+.18],[-9.5,y+.18]);
    for (let i=0;i<8;i++) {
        const [a,b]=[i,i+1].map(n=>[Math.cos(n*Math.PI/8),-Math.sin(n*Math.PI/8)]), at=([c,s],q)=>[c*q,y+s*q];
        strip(at(a,r-.18),at(b,r-.18),at(b,r+.18),at(a,r+.18));
    }
    for (const [a,b,ink] of games[game] ?? []) k.lathe([[.45,cloth],[.75,cloth+.45],[.5,cloth+.8],[0,cloth+.92]],ink,{at:[a,b],sides:3});
    mirror(s=>{
        const path=[[-1,4.7],[-1,.5],[1,.5],[1,4.7]];
        k.tube(path.map(([u,z])=>runners ? [s*9.6,u*17,z] : [u*9.6,s*17,z]),.65,'leg',4);
    });
}

const copy=(cells,at,yaw,shape)=>({cells:Object.fromEntries(cells.map((tag,i)=>[tag,yaw ? [i,0,0] : [0,i,0]])),at,yaw,shape});
const long=[12,26.4], wide=[23.6,12];
const green=[copy(['05F151','05F150'],long,0,{game:'long'}),copy(['10F201','10F200'],long,0,{game:'long'}),
    copy(['05F152','05F153'],wide,270,{game:'wide'}),copy(['08F182','08F183'],wide,270,{game:'wide'}),copy(['10F202','10F203'],wide,270,{game:'wide'})];
const brown=[copy(['35F183','35F182'],long,0,{}),copy(['35F184','35F185'],wide,270,{runners:true})];

const look={cloth:151,line:139,apron:199,trim:237,rail:174,pocket:244,under:78,leg:234,white:230,red:216,yellow:158,black:208};
const surface=key=>({cloth:'fabric',line:'fabric',apron:'paint',trim:'steel',rail:'wood',leg:'chrome',pocket:'matte',under:'matte'})[key] ?? 'glaze';
export const poolTable={name:'Pool table',placed:37,copies:green,look,surface,build:table};
export const brownPoolTable={name:'Brown pool table',placed:14,copies:brown,look:{...look,cloth:91,line:115,apron:105,trim:223,rail:114},surface,build:table};
