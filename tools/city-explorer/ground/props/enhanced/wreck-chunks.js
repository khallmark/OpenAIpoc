// Broken pieces shared by the wreckage. Positions run from the middle of a tile
// and heights from its floor. Every piece leaves out its hidden underside.
const edge=11.9, highest=17.9;
const clamp=(v,r=0)=>Math.max(r-edge,Math.min(edge-r,v));

// The same uneven outline on every load.
const noise=(seed,i)=>{
    const v=Math.sin(seed*127.1+i*311.7)*43758.5453;
    return v-Math.floor(v);
};
// Some facets take the second color, as in the mottled sprites.
const mottle=(inks,seed,i)=>Array.isArray(inks) ? inks[noise(seed,i+40)<.36 ? 1 : 0] : inks;

// A jagged lump: an uneven foot, a ragged crest and one peak off the middle.
export function lump(k,[x,y],r,h,ink,{seed=1,taper=.6,sides=6}={}) {
    const ring=(f,low,high,n)=>Array.from({length:sides},(_,i)=>{
        const a=(i+.45*noise(seed,i))*2*Math.PI/sides+seed, w=r*f*(.78+.34*noise(seed,i+n));
        return [clamp(x+w*Math.cos(a)),clamp(y+w*Math.sin(a)),Math.min(highest,h*(low+(high-low)*noise(seed,i+n+20)))];
    });
    const foot=ring(1,0,0,0), crest=ring(taper,.62,.96,7);
    const peak=[clamp(x+r*taper*.5*(noise(seed,60)-.5)),clamp(y+r*taper*.5*(noise(seed,61)-.5)),Math.min(highest,h)];
    const middle=[0,1,2].map(n=>[...foot,...crest].reduce((sum,p)=>sum+p[n],0)/sides/2);
    for (let i=0;i<sides;i++) {
        const n=(i+1)%sides;
        k.face([foot[i],foot[n],crest[n]],middle,mottle(ink,seed,2*i));
        k.face([foot[i],crest[n],crest[i]],middle,mottle(ink,seed,2*i+1));
        k.face([crest[i],crest[n],peak],middle,mottle(ink,seed,i+15));
    }
}

// A torn plate standing on edge along x or y, leaning away from the camera.
export function plate(k,[x,y],w,h,ink,{seed=1,axis='x',thick=.9,lean=.14}={}) {
    const top=[[-.5,.62],[-.22,.96],[.08,.8],[.3,1],[.5,.7]].map(([a,b])=>[a*w,h*(b-.16*noise(seed,b*50))]);
    const outline=[[-w/2,0],...top,[w/2,0]], at=([a,b],s)=>{
        const c=s*thick-b*lean;
        return axis==='x' ? [clamp(x+a),clamp(y+c),b] : [clamp(x+c),clamp(y+a),b];
    };
    k.loft([outline.map(p=>at(p,-.5)),outline.map(p=>at(p,.5))],band=>mottle(ink,seed,band),{caps:false});
    for (const s of [-.5,.5]) for (let i=1;i<top.length;i++) {
        const [a,b]=[top[i-1],top[i]];
        k.face([[a[0],0],[b[0],0],b,a].map(p=>at(p,s)),at([0,h/2],-s),mottle(ink,seed,i));
    }
}

// A torn slab that leans in on a pile from `yaw`, its foot `far` from the middle.
// It is flat, and slides inward whole where it would leave the tile.
function leaning(k,[x,y],yaw,[far,near],[w,thick,h],skew,ink) {
    const c=Math.cos(yaw), s=Math.sin(yaw);
    const outline=[[-w/2,0],[w/2,0],[w*(.42+skew),h*.84],[w*skew,h],[-w*(.4-skew),h*.7]];
    const sides=[0,thick].map(back=>outline.map(([side,z])=>{
        const out=far-back+(near-far)*z/h;
        return [x+c*out-s*side,y+s*out+c*side,z];
    }));
    const slide=[0,1].map(n=>{
        const all=sides.flat().map(p=>p[n]);
        return Math.max(0,-edge-Math.min(...all))-Math.max(0,Math.max(...all)-edge);
    });
    const [front,rear]=sides.map(ring=>ring.map(p=>[p[0]+slide[0],p[1]+slide[1],p[2]]));
    k.loft([front,rear],ink);
}

// Loose splinters, four faces each.
function splinter(k,at,r,h,ink,seed) {
    const [x,y]=at.map(v=>clamp(v,r));
    const foot=[0,1,2,3].map(i=>{
        const a=i*Math.PI/2+seed*3, w=r*(i%2 ? .55 : 1);
        return [clamp(x+w*Math.cos(a)),clamp(y+w*Math.sin(a)),0];
    });
    const [a,b]=[0,1].map(n=>(foot[0][n]+foot[1][n]+foot[2][n]+foot[3][n])/4), tip=[a+r*.3*(noise(seed,1)-.5),b+r*.3*(noise(seed,2)-.5),h];
    foot.forEach((p,i)=>k.face([p,foot[(i+1)%4],tip],[a,b,h*.1],ink));
}

// A piece measured on the sprite: its left, top, right and bottom pixels.
// `shape` is 'x' or 'y' for a plate along that axis, or the taper of a lump.
export function traced(k,[u0,v0,u1,v1],ink,{shape=.7,seed=1,sides=6,loose=0,slabs=0}={}) {
    const flat=typeof shape==='string', w=u1-u0, r=flat ? 1.4 : Math.min(w/2.35,10), low=flat ? v1-w*.25 : v1-.62*r, u=(u0+u1)/2-24;
    const [rx,ry]=flat ? (shape==='x' ? [w/2.3,1] : [1,w/2.3]) : [r,r];
    const x=clamp((u+2*(low-48))/2,rx*1.13), y=clamp((2*(low-48)-u)/2,ry*1.13);
    const h=Math.max(.6,Math.min(highest-.2,(48+(x+y)/2-(flat ? w*.12 : r*.2)-v0)/2));
    if (flat) plate(k,[x,y],w,h,ink,{seed,axis:shape});
    else lump(k,[x,y],r*(slabs ? .84 : 1),h*(slabs ? .8 : 1),ink,{seed,taper:shape,sides});
    // The tallest slab reaches the top the sprite shows.
    for (let i=0;i<slabs;i++) {
        const v=n=>noise(seed+i*3.1,n), yaw=(i+.6*v(1))*2*Math.PI/slabs+seed;
        leaning(k,[x,y],yaw,[r*(.92+.14*v(2)),r*(.12+.3*v(3))],[r*(.5+.45*v(4)),.5+.7*v(5),Math.min(highest,h*(i ? .5+.4*v(6) : .98))],.3*v(7)-.15,mottle(ink,seed,i+110));
    }
    for (let i=0;i<loose;i++) {
        const a=noise(seed,i+70)*2*Math.PI, far=Math.max(rx,ry)*(1+.25*noise(seed,i+75));
        splinter(k,[x+far*Math.cos(a),y+far*Math.sin(a)],1+1.5*noise(seed,i+80),.6+2.2*noise(seed,i+85),mottle(ink,seed,i+90),seed+i);
    }
}

// A squared piece of masonry, turned and tipped.
export function brick(k,[x,y],[w,d,h],yaw,ink,tip=0) {
    k.at([x,y],yaw,()=>{
        const foot=[[-w,-d],[w,-d],[w,d],[-w,d]].map(([a,b])=>[a/2,b/2]);
        const top=foot.map(([a,b])=>[a*.9+h*tip,b*.9,Math.max(.1,h-a*tip*2.4+b*tip)]);
        k.loft([foot.map(p=>[...p,0]),top],ink,{caps:false});
        k.face(top,[0,0,0],ink);
    });
}
