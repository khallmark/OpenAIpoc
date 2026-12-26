import {createHash} from 'node:crypto';
import {clamp} from './paint.mjs';
import {isPod} from './organisms.mjs';
import {hash,material,model} from './shapes.mjs';

const between = (a,b) => id => id>=a && id<=b;
const either = (...tests) => id => tests.some(t=>typeof t==='number'?t===id:t(id));
// ALIENMAP tile families, read from their sprites.
const isTube = either(between(50,58),61), holds = either(59,60,62,63);
const isLava = either(between(495,505),between(557,572),between(588,596));
const isFlora = between(573,579), isMoss = between(602,613);
const isCrystal = between(581,629), isStone = between(31,34);
const isRock = either(between(1,46),isLava,between(537,547),548,549,between(552,556),601,isMoss,630,631);
/** What a tile is part of. Shapes of one kind join up across tiles. The game asks, too. */
export const partOf = id => isRock(id)?'rock':holds(id)?'pillar':isTube(id)?'tube':isPod(id)?'organism':null;
/** How far the stone columns of a tile stand out, in map units. */
const rough = id => id===1||id>=6&&id<=30||id>=547&&id<=549||id===538?7:id===2?5:id>=31&&id<=46||id===630||id===631?2.4:id===3?1.8:
    id>=495&&id<=505?2.6:id===4?.35:0;

const N = 6, size = 32/N;
/** Keep off the last pixels of a tile's top, which show its dark front sides. */
const inset = v => .5+v*30.3/32;

// The collision map samples a one-level ramp as six horizontal treads. In the
// sprite the stream runs straight down it. Move both sides of each short riser
// onto that plane, keeping the outside banks and any actual cliff at the head.
export function smoothLavaRamp(v) {
    const tops=[];
    for (let i=0;i<v.length;i+=48)
        if (v[i+7]===material.lava && v[i+2]===v[i+18]) tops.push(v[i+2]);
    if (tops.length!==N*N) return;
    for (const axis of [0,1]) {
        const low=tops.at(-1)-2;
        if (low%16 || !tops.every((h,i)=>{
            const step=axis===0?i%N:Math.floor(i/N);
            return step===0?h>=low+16:h===low+[16,12,10,8,4,2][step];
        })) continue;
        for (let i=0;i<v.length;i+=8) {
            if (Math.abs(v[i+1-axis])>15.99) continue;
            const z=low+(16-v[i+axis])/2;
            if (Math.abs(v[i+2]-z)<=3) v[i+2]=z;
        }
        return;
    }
}

/** Rebuild the rock from the map's own heights and set the models on it. */
export function terrain(map,art,piece) {
    const {layout,tops}=map,placements=[],shapes=new Map();
    const at=(x,y,z)=>x<0||y<0||x>99||y>99||z<0||z>9?0:layout[z*10000+100*y+x];
    // Upright stone, from the unshadowed cliff sprite. Straighten its slant.
    const walls=[22,25].map(id=>{
        const at=art.sheet(art.patch(32,16,(u,v)=>art.pixel(id,28+u,18+u/2-15+v)).soften(.45));
        return (u,v)=>at(u,v);
    });
    const dark=(()=>{const at=art.sheet(art.patch(4,4,()=>[9,10,12]));return ()=>at(2,2)})();
    const isPit=q=>at(Math.floor(q%600/6),Math.floor(q/3600),0)===537;
    const put=(shape,x,y,z=0,radius=24,k=0)=>placements.push({shape,x:32*x+16,y:32*y+16,z,k,radius});
    const cached=(key,make)=>{if(!shapes.has(key))shapes.set(key,make());return shapes.get(key)};

    // The rock is one height field. Six by six stone columns share a tile.
    const base=new Float32Array(600*600),owner=new Uint16Array(600*600),level=new Uint8Array(600*600);
    for (let y=0;y<100;y++) for (let x=0;x<100;x++) for (let z=0;z<10;z++) {
        const id=at(x,y,z);
        if (!id||!isRock(id)) continue;
        for (let j=0;j<N;j++) for (let i=0;i<N;i++) {
            const h=tops[id*1024+32*Math.floor((j+.5)*size)+Math.floor((i+.5)*size)],p=(6*y+j)*600+6*x+i;
            if (!h&&z) continue;
            const top=16*z+h;
            if (z===0||top>base[p]) {base[p]=top;owner[p]=id;level[p]=z}
        }
    }
    const crater=new Map();
    for (let y=0;y<100;y++) for (let x=0;x<100;x++) for (let z=1;z<10;z++) {
        const id=at(x,y,z);
        // Four sprites make one wide crater; the others hold one of their own.
        if (id===35||id===43) crater.set(100*y+x,{x:32*x,y:32*y,r:id===35?17:25,floor:id===35?'lava':'rock',z:16*z,wide:true});
        if (id===39||id===40||id===45||id===46) crater.set(100*y+x,{x:32*x+16,y:32*y+16,r:10,floor:id<41?'lava':'rock',z:16*z});
    }
    // The rock closes over tiles 630 and 631, which only carry a cliff.
    for (let q=0;q<360000;q++) if (base[q]<16&&(owner[q]===630||owner[q]===631||isPit(q))) {base[q]=16;level[q]=0}
    const holes=[...crater.values()];
    const shown=new Float32Array(base);
    for (let q=0;q<360000;q++) {
        const i=q%600,j=Math.floor(q/600),id=owner[q],amount=rough(id),n=hash(i%24,j%24,3);
        if (base[q]<=0) {shown[q]=.5;continue}
        // Lava lies level between the stones.
        if (isLava(id)) {
            const x=(i%6+.5)*size,y=(j%6+.5)*size,c=art.pixel(id,32+x-y,16+(x+y)/2-base[q]+16*level[q]);
            if (c&&c[0]>110&&c[0]-c[2]>50) {shown[q]=base[q];continue}
        }
        // Broken columns on the brink of a cliff.
        const edge=Math.min(i?base[q-1]:0,i<599?base[q+1]:0,j?base[q-600]:0,j<599?base[q+600]:0);
        shown[q]=base[q]+amount*n*n*1.25;
        if (base[q]-edge>24 && n<.42 && !isLava(id)) shown[q]=base[q]-2-26*n;
    }
    for (const {x,y,r,z,wide} of holes) for (let j=Math.floor((y-r-9)/size);j<=(y+r+9)/size;j++) for (let i=Math.floor((x-r-9)/size);i<=(x+r+9)/size;i++) {
        if (i<0||j<0||i>599||j>599) continue;
        const d=Math.hypot((i+.5)*size-x,(j+.5)*size-y),p=600*j+i;
        if (Math.abs(base[p]-z)>4) continue;
        if (d<r-1) shown[p]=z+.4;
        else if (d<r+8) shown[p]=z+(wide?7:5)*(1-(d-r)/9)+2.4*hash(i,j,5);
    }
    /** One tile of rock with the sides that its neighbours leave open. */
    function rock(x,y) {
        const h=(i,j)=>{const a=6*x+i,b=6*y+j;return a<0||b<0||a>599||b>599?0:shown[600*b+a]};
        const cells=[];
        for (let j=0;j<N;j++) for (let i=0;i<N;i++) cells.push(600*(6*y+j)+6*x+i);
        const flat=cells.every(p=>shown[p]===shown[cells[0]]&&owner[p]===owner[cells[0]]&&level[p]===level[cells[0]]);
        const rim=[];
        for (let i=0;i<N;i++) rim.push(h(i,-1),h(i,N),h(-1,i),h(N,i));
        const top=shown[cells[0]];
        // Level ground is one surface; only a lower neighbour adds sides.
        if (flat&&rim.every(v=>v>=top)) return cached(`${owner[cells[0]]}/${top}`,()=>{
            const shape=model(kindOf(owner[cells[0]])),paint=art.tile(owner[cells[0]]),z=top-16*level[cells[0]];
            const corner=(a,b)=>[a-16,b-16,top];
            shape.quad(corner(0,0),corner(32,0),corner(32,32),corner(0,32),(a,b)=>paint(inset(a+16),inset(b+16),z));
            return shape;
        });
        const shape=model();
        for (let j=0;j<N;j++) for (let i=0;i<N;i++) {
            const p=cells[j*N+i],id=owner[p],z=shown[p],cone=id>=35&&id<=46,paint=art.tile(cone?2:id),low=16*level[p];
            const l=i*size,r=l+size,t=j*size,b=t+size,rest=cone?16:base[p]-low,kind=kindOf(id);
            const deep=base[p]<=0||z<.6;
            shape.quad([l-16,t-16,z],[r-16,t-16,z],[r-16,b-16,z],[l-16,b-16,z],deep?dark:(a,c)=>paint(inset(a+16),inset(c+16),rest),deep?material.rock:kind);
            for (const [di,dj,a,c] of [[1,0,[r,t],[r,b]],[-1,0,[l,t],[l,b]],[0,1,[l,b],[r,b]],[0,-1,[l,t],[r,t]]]) {
                const low=h(i+di,j+dj);
                if (z-low<.05) continue;
                const wall=walls[(6*x+i+dj+6*y+j)&1],start=(di?t+32*(y&1):l+32*(x&1))%32;
                for (let high=z;high>low+.01;) {
                    // Sample whole courses so that tall cliffs keep their grain.
                    const next=Math.max(low,Math.ceil(high/16-1)*16),v=16*Math.ceil(high/16);
                    const tile=lavaAt(6*x+i,6*y+j,di,dj,(high+next)/2);
                    const u0=start%27,uv=(s,h)=>wall(u0+s*size,v-h);
                    const [A,B]=[a,c].map(([p,q])=>[p-16,q-16]);
                    if (tile) {
                        const flow=art.tile(tile.id),on=(P,h)=>di?flow(tile.edge,P[1]+16,h-16*tile.z):flow(P[0]+16,tile.edge,h-16*tile.z);
                        shape.quad([...A,high],[...B,high],[...B,next],[...A,next],[on(A,high),on(B,high),on(B,next),on(A,next)],material.lava);
                    } else shape.quad([...A,high],[...B,high],[...B,next],[...A,next],[uv(0,high),uv(1,high),uv(1,next),uv(0,next)],material.rock);
                    high=next;
                }
            }
        }
        smoothLavaRamp(shape.vertices);
        return shape;
    }
    const kindOf=id=>isLava(id)?material.lava:isMoss(id)?material.flora:material.rock;
    /** Lava that runs down a cliff belongs to the thin wall tile in front of it. */
    function lavaAt(i,j,di,dj,z) {
        const k=clamp(Math.floor(z/16),0,9),id=at(Math.floor(i/6),Math.floor(j/6),k);
        const pool=id>=495&&id<=505||id===560||id===566;
        // 567 to 569 face down the map's y axis, 570 to 572 down its x axis.
        if (pool&&(di>0||dj>0)) return {id,z:k,edge:32};
        if (dj>0&&id>=567&&id<=569||di>0&&id>=570&&id<=572) return {id,z:k,edge:4};
    }
    // The columns repeat every four tiles, so most open country shares its shapes.
    const carpet=new Set();
    for (let y=0;y<100;y++) for (let x=0;x<100;x++) {
        if (at(x,y,0)===537) continue;
        const shape=rock(x,y),key=createHash('md5').update(new Float32Array(shape.vertices)).digest('hex');
        // Flora on level ground takes the place of the rock, so no rim shows between tiles.
        if (isFlora(at(x,y,1))&&shape.vertices.length===48&&shape.vertices[2]===16) {carpet.add(100*y+x);continue}
        put(cached(key,()=>shape),x,y);
    }

    for (const {x,y,r,z,floor} of holes) {
        placements.push({shape:piece(`crater/${r}/${floor}`),x,y,z,k:0,radius:r+6});
    }

    // Basalt pillars. A tube they carry runs between the outer columns.
    for (let y=0;y<100;y++) for (let x=0;x<100;x++) {
        let n=0;
        while (holds(at(x,y,n+1))) n++;
        if (!n) continue;
        const over=at(x,y,n+1),tube=over===58?'x':over===61?'y':'',seed=1+Math.floor(4*hash(x,y,2));
        put(piece(`pillar/${n}/${tube}/${seed}`),x,y,16);
    }
    for (let y=0;y<100;y++) for (let x=0;x<100;x++) if (at(x,y,0)===537) put(piece('pit'),x,y);

    // Tubes run edge to edge through z = 3, in a line or round a quarter turn.
    const sideways={51:[[1,0],[-1,0]],50:[[1,0],[-1,0]],58:[[1,0],[-1,0]],53:[[0,1],[0,-1]],54:[[0,1],[0,-1]],61:[[0,1],[0,-1]]};
    const ends={52:[[-1,0],[0,-1]],56:[[1,0],[0,1]],55:[[-1,0],[0,1]],57:[[1,0],[0,-1]]};
    for (let z=1;z<10;z++) for (let y=0;y<100;y++) for (let x=0;x<100;x++) {
        const id=at(x,y,z),variant=Math.floor(4*hash(x,y,z));
        if (!id) continue;
        if (isStone(id)) put(piece(`stone/${id}/${variant}`),x,y,16*z);
        else if (isFlora(id)) {
            const H=z===1&&carpet.has(100*y+x)?0:.4;
            put(piece(`flora/${id}/${variant}/${H}`),x,y,16*z);
        }
        else if (isCrystal(id)&&id!==588&&!isRock(id)) put(piece(`crystal/${id}/${variant}`),x,y,16*z,30);
        else if (id===47||id===48) put(piece(`stem/${id}/${at(x,y,z-1)===47}`),x,y,16*z);
        else if (id===49) put(piece('cap'),x,y,16*z,30);
        if (isTube(id)) {
            put(piece(`tube/${id}`),x,y,16*z);
            for (const [a,b] of sideways[id] ?? ends[id]) if (!isTube(at(x+a,y+b,z))) placements.push({shape:piece('tube/end'),x:32*x+16+15.6*a,y:32*y+16+15.6*b,z:16*z,k:a?0:1,radius:9});
        }
    }
    // Moss on level ground gets the same pile where its sprite shows moss.
    for (let y=0;y<100;y++) for (let x=0;x<100;x++) {
        const id=at(x,y,0);
        if (!isMoss(id)||at(x,y,1)) continue;
        put(piece(`moss/${id}/${(x+y)&1}`),x,y,16);
    }
    return placements;
}
