// Pieces shared by the chairs and stools in group-chairs.js.
const less=(a,b)=>a.map((v,i)=>v-b[i]);
const unit=v=>{ const n=Math.hypot(...v)||1; return v.map(c=>c/n); };
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];

// A squared stick through a path. `wide` runs level across it and `deep` the
// other way; an upright stick is `wide` along x.
export function stick(k, path, wide, deep, ink) {
    const real=path.map(([x,y,z])=>[x,y,z*k.tall]), way=unit(less(real.at(-1),real[0]));
    const side=Math.abs(way[2])>.8 ? unit(cross([0,1,0],way)) : unit(cross([0,0,1],way)), up=cross(way,side);
    k.loft(real.map(p=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>
        p.map((v,i)=>(v+a*wide/2*side[i]+b*deep/2*up[i])/(i===2 ? k.tall : 1)))),ink);
}

// Both sides of something symmetric.
export const pair=draw=>[-1,1].forEach(draw);
// A shape drawn at another size.
export const sized=(k, size, draw)=>k.within(p=>p.map(v=>v*size),draw);
// Every corner of a square frame.
export const corners=(x,y)=>[[-x,-y],[x,-y],[x,y],[-x,y]];
// A thin dished pad. `surface` maps a place on the pad and a height through it
// to a point, and each ring is [size, height]. A dish curves away from its own
// middle, so every face takes its side from the core of the pad beneath it.
export function dish(k, rim, rings, surface, ink) {
    const at=(j,[size,h])=>{ const [u,v]=rim[j%rim.length]; return surface(u*size,v*size,h); };
    const core=(j,size)=>{
        const [a,b]=[rim[j],rim[(j+1)%rim.length]];
        return surface((a[0]+b[0])/2*size,(a[1]+b[1])/2*size,0);
    };
    for (let i=1;i<rings.length;i++) rim.forEach((_,j)=>
        k.face([at(j,rings[i-1]),at(j+1,rings[i-1]),at(j+1,rings[i]),at(j,rings[i])],core(j,(rings[i-1][0]+rings[i][0])*.46),ink));
}
