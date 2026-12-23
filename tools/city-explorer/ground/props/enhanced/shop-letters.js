// Raised lettering and bars for shop signs. Lengths are true lengths: the
// caller's `to` turns [across, up, out] into a point of the shape.

// Strokes on a grid 2 wide and 4 high. Lower case stands 2.7 high.
const glyphs={
    A:[[[0,0],[0,3],[1,4],[2,3],[2,0]],[[0,1.6],[2,1.6]]],
    D:[[[0,0],[0,4],[1.2,4],[2,3.2],[2,.8],[1.2,0],[0,0]]],
    E:[[[2,4],[0,4],[0,0],[2,0]],[[0,2],[1.6,2]]],
    F:[[[2,4],[0,4],[0,0]],[[0,2],[1.6,2]]],
    G:[[[2,3.3],[1.4,4],[.5,4],[0,3.3],[0,.7],[.5,0],[2,0],[2,1.9],[1.1,1.9]]],
    I:[[[0,0],[0,4]]],
    L:[[[0,4],[0,0],[1.9,0]]],
    M:[[[0,0],[0,4],[1,2],[2,4],[2,0]]],
    N:[[[0,0],[0,4],[2,0],[2,4]]],
    O:[[[.5,0],[0,.7],[0,3.3],[.5,4],[1.5,4],[2,3.3],[2,.7],[1.5,0],[.5,0]]],
    R:[[[0,0],[0,4],[2,4],[2,2.1],[0,2.1]],[[.9,2.1],[2,0]]],
    S:[[[2,4],[0,4],[0,2.1],[2,2.1],[2,0],[0,0]]],
    T:[[[0,4],[2,4]],[[1,4],[1,0]]],
    U:[[[0,4],[0,.6],[.6,0],[1.4,0],[2,.6],[2,4]]],
    a:[[[.1,2.7],[2,2.7],[2,0],[0,0],[0,1.5],[2,1.5]]],
    c:[[[2,2.7],[0,2.7],[0,0],[2,0]]],
    e:[[[0,1.4],[2,1.4],[2,2.7],[0,2.7],[0,0],[2,0]]],
    i:[[[0,0],[0,2.7]],[[0,3.5],[0,4]]],
    l:[[[0,0],[0,4]]],
    r:[[[0,0],[0,2.7],[1.6,2.7]]],
    t:[[[.7,3.8],[.7,0],[1.7,0]],[[0,2.7],[1.6,2.7]]],
};
const wide={I:0,i:0,l:0,r:1.6,t:1.7};

// Flat bars along paths of [across, up], standing `depth` out from `from`.
export function bars(k,paths,{to,t,from=0,depth,ink,side}) {
    for (const path of paths) for (let i=1;i<path.length;i++) {
        const [[a,b],[c,d]]=[path[i-1],path[i]], size=Math.hypot(c-a,d-b), u=(c-a)/size*t/2, v=(d-b)/size*t/2;
        const ring=[[a-u+v,b-v-u],[c+u+v,d+v-u],[c+u-v,d+v+u],[a-u-v,b-v+u]];
        const near=ring.map(([x,y])=>to([x,y,from])), far=ring.map(([x,y])=>to([x,y,from+depth]));
        const inside=to([(a+c)/2,(b+d)/2,from+depth/2]);
        k.face(far,inside,ink);
        k.face(near,inside,side);
        for (let j=0;j<4;j++) { const n=(j+1)%4; k.face([near[j],near[n],far[n],far[j]],inside,side); }
    }
}

// How far a line of text reaches in grid units, with `gap` between letters.
const reach=(text,gap)=>[...text].reduce((n,c)=>n+(c===' ' ? 1.6 : (wide[c] ?? 2)+gap),-gap);

// Text that fills `width` from u=0 and stands `height` high from v=0. The
// caller can place each letter by itself through `each`.
export function lettering(k,text,{to,width,height,gap=1.1,t,each,...rest}) {
    const scale=(width-t)/reach(text,gap), up=(height-t)/4;
    let u=t/2;
    for (const c of text) {
        if (c===' ') { u+=1.6*scale; continue; }
        const place=each ? each(u+(wide[c] ?? 2)*scale/2,u) : null;
        const paths=glyphs[c].map(path=>path.map(([x,y])=>place ? [(x-(wide[c] ?? 2)/2)*scale,t/2+y*up*place.tall] : [u+x*scale,t/2+y*up]));
        bars(k,paths,{to:place ? place.to : to,t,...rest});
        u+=((wide[c] ?? 2)+gap)*scale;
    }
}
