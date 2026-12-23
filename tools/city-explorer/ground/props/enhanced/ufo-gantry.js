// The two missile gantries of UFO 6: a drilled steel block that slides over a
// frame on two pistons, with hull hide on its outer face. Three tiles wide, two
// floors high. The pair mirror each other and share the sprites of one row.
import {circle, grid} from './parts.js';
import {hide, hides, patch, skin} from './ufo-parts.js';

const [L,Rt,Lo,Hi]=[11,61,8,31];

// A side wall with round, blind holes. Each hole sits in its own rectangle. A
// low hole on the far side is left out where it would run into a missing tile.
function drilled(k,x,way,from,to,holes) {
    const low=holes.slice(1).map(h=>[h-8.65,13.4]).filter(([y])=>way>0 || y%24>4.6 && y%24<19.4);
    const rows=[[18.2,Hi,holes.map(h=>[h,24.2])],[Lo,18.2,low]];
    for (const [z,Z,list] of rows) {
        let edge=from;
        for (const [y,h] of list) {
            const a=Math.max(from,y-8.65), b=Math.min(to,y+8.65);
            if (a>edge) patch(k,[[x,edge,z],[x,a,z],[x,a,Z],[x,edge,Z]],[way,0,0],'wall');
            const n=20, angle=i=>i*2*Math.PI/n+Math.PI/4;
            const rim=i=>{
                const [c,s]=[Math.cos(angle(i)),Math.sin(angle(i))], m=Math.max(Math.abs(c),Math.abs(s));
                return [x,c>0 ? y+c/m*(b-y) : y+c/m*(y-a),s>0 ? h+s/m*(Z-h) : h+s/m*(h-z)];
            };
            const hole=(i,deep,r)=>[x-way*deep,y+r*Math.cos(angle(i)),h+r*Math.sin(angle(i))/k.tall];
            for (let i=0;i<n;i++) {
                patch(k,[rim(i),rim(i+1),hole(i+1,0,4.6),hole(i,0,4.6)],[way,0,0],'wall');
                const mid=hole(i+.5,0,1), inward=[0,y-mid[1],h-mid[2]];
                patch(k,[hole(i,0,4.6),hole(i+1,0,4.6),hole(i+1,3.4,4.1),hole(i,3.4,4.1)],inward,'bore');
            }
            patch(k,Array.from({length:n},(_,i)=>hole(i,3.4,4.1)),[way,0,0],'pit');
            edge=b;
        }
        if (edge<to) patch(k,[[x,edge,z],[x,to,z],[x,to,Z],[x,edge,Z]],[way,0,0],'wall');
    }
}

const cols=[0,1/6,1/3,.5,2/3,5/6,1], rows=[0,.2,.4,.6,.8,1];
const swell=(f,outer,u,v)=>[L+u*(Rt-L),f+outer*(.3+3*Math.max(0,Math.sin(u*Math.PI))**.5*Math.max(0,Math.sin(v*Math.PI))**.5),Lo+v*(Hi-Lo)];

function block(k,from,to,outer) {
    // The top is three strips with a channel for a piston rod on either side.
    const slots=[[20,25.4],[46.6,52]], near=outer<0 ? from+4 : from, far=outer<0 ? to : to-4;
    for (const [x,X] of [[L,20],[25.4,46.6],[52,Rt]]) patch(k,[[x,from,Hi],[X,from,Hi],[X,to,Hi],[x,to,Hi]],[0,0,1],'top');
    for (const [x,X] of slots) {
        const end=outer<0 ? [from,near] : [far,to];
        patch(k,[[x,end[0],Hi],[X,end[0],Hi],[X,end[1],Hi],[x,end[1],Hi]],[0,0,1],'top');
        patch(k,[[x,near,28.4],[X,near,28.4],[X,far,28.4],[x,far,28.4]],[0,0,1],'pit');
        for (const [u,w] of [[x,1],[X,-1]]) patch(k,[[u,near,28.4],[u,far,28.4],[u,far,Hi],[u,near,Hi]],[w,0,0],'bore');
        const y=outer<0 ? near : far;
        patch(k,[[x,y,28.4],[X,y,28.4],[X,y,Hi],[x,y,Hi]],[0,-outer,0],'bore');
        k.tube([[(x+X)/2,near,29.7],[(x+X)/2,far,29.7]],1.5,'rod',4);
    }
    patch(k,[[L,from,Lo],[Rt,from,Lo],[Rt,to,Lo],[L,to,Lo]],[0,0,-1],'pit');
    const holes=outer<0 ? [21.7,39,56.3] : [71,88.3,105.6];
    drilled(k,Rt,1,from,to,holes);
    drilled(k,L,-1,from,to,holes);
    // Slats on the inner face, and hide that bulges from the outer one.
    const y=outer<0 ? to : from;
    for (const [x,X,z,Z] of [[L,Rt,Lo,28.4],[L,20,28.4,Hi],[25.4,46.6,28.4,Hi],[52,Rt,28.4,Hi]])
        patch(k,[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]],[0,-outer,0],'pit');
    for (let i=0;i<13;i++) k.box([17+i*3,Math.min(y,y-outer*.9),10.5],[18.6+i*3,Math.max(y,y-outer*.9),27],'steel');
    const f=outer<0 ? from : to, bulge=(u,v)=>swell(f,outer,u,v);
    skin(k,cols.map(u=>[...rows.map(v=>bulge(u,v)),[L+u*(Rt-L),f,Hi],[L+u*(Rt-L),f,Lo]]),(band,j)=>j>=0 && j<5 ? hide(band,j+3) : 'edge');
}

// `y(f)` goes from the block's inner face out along the frame. The original
// leaves out some tiles on the far side, so its bars and posts stop there.
function frame(k,y,end,{rails,bars,low}) {
    const beam=([x,f,z],[X,F,Z],ink='steel')=>k.box([x,Math.min(y(f),y(F)),z],[X,Math.max(y(f),y(F)),Z],ink);
    for (const x of [L,57]) {
        beam([x,0,28],[x+4,end,31]);
        for (let f=6;f<end-3;f+=8) beam([x+1.4,f,31],[x+2.6,f+1.2,31.3],'pit');
    }
    for (const [x,f,F] of [[59,0,end-1],...rails]) beam([x,f,Lo],[x+2.5,F,Lo+2.2]);
    for (const f of [.95,end-6.3]) {
        for (const x of [L,Rt-8]) {
            const X=x+8, outside=x===L ? -1 : 1, F=f+6.3;
            beam([x,f,x===L ? low : Lo],[X,F,28]);
            for (let i=0;i<4;i++) {
                const z=11.4+i*4.4;
                if (x===L && z-1.2<low) continue;
                const dot=make=>patch(k,circle(10,make),make===side ? [outside,0,0] : [0,y(1)-y(0),0],'pit');
                const side=a=>[outside<0 ? L-.04 : Rt+.04,y(f+3.15)+1.9*Math.cos(a),z+1.9*Math.sin(a)/k.tall];
                const front=a=>[x+4+1.9*Math.cos(a),y(F+.04),z+1.9*Math.sin(a)/k.tall];
                dot(side);
                dot(front);
            }
        }
    }
    beam([L+4,end-3,28],[57,end,31]);
    for (const [f,x,X] of bars) beam([x,f,Lo],[X,f+2.2,Lo+2]);
    for (const x of [22.7,49.3]) {
        k.tube([[x,y(0),26.4],[x,y(end-3),26.4]],3.1,'piston',5);
        k.tube([[x,y(.2),26.4],[x,y(2.2),26.4]],3.7,'steel',5);
    }
}

// Tiles the original leaves out get a closed face instead of a view inside.
// `hull` is where the hide starts, if the gap reaches it.
function seal(k,y,Y,back,hull) {
    const at=(x,z)=>{
        // Along the flat faces of the hide, not the curve they stand for.
        const place=(list,t)=>{ const i=Math.max(1,list.findIndex(v=>v>=t)); return [i,(t-list[i-1])/(list[i]-list[i-1])]; };
        const [i,s]=place(cols,(x-L)/(Rt-L)), [j,t]=place(rows,(z-Lo)/(Hi-Lo)), h=(a,b)=>swell(hull,-1,cols[a],rows[b])[1];
        return hull===undefined ? y : (1-s)*((1-t)*h(i-1,j-1)+t*h(i-1,j))+s*((1-t)*h(i,j-1)+t*h(i,j));
    };
    const across=[L,...cols.map(u=>L+u*(Rt-L)).filter(x=>x>L && x<48),48], up=[Lo,...rows.map(v=>Lo+v*(Hi-Lo)).filter(z=>z>Lo && z<20),20];
    across.slice(1).forEach((X,i)=>patch(k,[[across[i],at(across[i],20),20.02],[X,at(X,20),20.02],[X,Y,20.02],[across[i],Y,20.02]],[0,0,-1],'pit'));
    up.slice(1).forEach((Z,i)=>patch(k,[[48.02,at(48,up[i]),up[i]],[48.02,Y,up[i]],[48.02,Y,Z],[48.02,at(48,Z),Z]],[-1,0,0],'pit'));
    patch(k,[[L,back,Lo],[48,back,Lo],[48,back,20],[L,back,20]],[0,-1,0],'pit');
}

const bodies={
    north(k) {
        block(k,11.4,61,-1);
        frame(k,f=>61+f,65.4,{rails:[[L,0,64]],bars:[[1.2,19,Rt-8],[62.4,19,23.9],[62.4,48.1,Rt-8]],low:Lo});
        seal(k,9,48,48.02,11.4);
    },
    south(k) {
        block(k,61,110.6,1);
        frame(k,f=>61-f,61,{rails:[],bars:[[1.2,48.1,Rt-8],[58.4,24.1,Rt-8]],low:20.02});
        seal(k,61,96,96.02);
    },
};
const north=grid('56F',`
    .   .   44
    .   .   246
    229 228 227
    248 .   248
    248 .   248
    223 .   221`,`
    43  255 254
    241 237 233
    217 219 212
    218 220 211
    215 216 210
    214 213 209`);
const south=grid('56F',`
    .   252 249
    .   .   248
    .   .   247
    .   .   246
    251 250 245`,`
    244 240 236
    243 239 235
    242 238 234
    241 237 233
    232 231 230`);

export default {
    name:'Missile gantry',
    placed:2,
    copies:[{cells:north,at:[0,0,0],shape:{end:'north'}},{cells:south,at:[0,0,0],shape:{end:'south'}}],
    // Some low tiles on the far side are missing. `seal` closes the block there.
    trim:.12,
    look:{...hides,wall:28,top:236,steel:28,bore:52,pit:243,rod:226,piston:133},
    surface:key=>key in hides ? 'leather' : key==='rod' ? 'chrome' : key==='pit' ? 'matte' : key==='piston' ? 'paint' : 'steel',
    build:(k,{end})=>bodies[end](k),
};
