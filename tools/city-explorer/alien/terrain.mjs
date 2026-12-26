import {createHash} from 'node:crypto';
import {isPod} from './organisms.mjs';
import {hash} from './shapes.mjs';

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

/** The insides in models/cuts.glb, in the order in which the scene lists their places. */
export const cuts = ['stone','flesh','pulp','tube'];
// The incubators, megapods and gates are green outside, too.
const isGreen = either(between(109,191),between(403,439));
/** Which of them a tile shows where damage cuts it open. The game asks. */
export const cutOf = id => isTube(id)?'tube':isGreen(id)?'pulp':isPod(id)?'flesh':'stone';

/** Set the ground and the models that stand on it. */
export function terrain({layout,tops},piece) {
    const placements=[];
    const at=(x,y,z)=>x<0||y<0||x>99||y>99||z<0||z>9?0:layout[z*10000+100*y+x];
    const put=(shape,x,y,z=0,radius=24,k=0)=>placements.push({shape,x:32*x+16,y:32*y+16,z,k,radius});
    const crater=new Map();
    for (let y=0;y<100;y++) for (let x=0;x<100;x++) for (let z=1;z<10;z++) {
        const id=at(x,y,z);
        // Four sprites make one wide crater; the others hold one of their own.
        if (id===35||id===43) crater.set(100*y+x,{x:32*x,y:32*y,r:id===35?17:25,floor:id===35?'lava':'rock',z:16*z});
        if (id===39||id===40||id===45||id===46) crater.set(100*y+x,{x:32*x+16,y:32*y+16,r:10,floor:id<41?'lava':'rock',z:16*z});
    }
    // The rock is one height field. Six by six stone columns share a tile.
    const n=600,base=new Int16Array(n*n),owner=new Int16Array(n*n),level=new Int16Array(n*n);
    for (let q=0;q<n*n;q++) {
        const i=q%n,j=Math.floor(q/n),x=Math.floor(i/6),y=Math.floor(j/6),spot=32*Math.floor((j%6+.5)*32/6)+Math.floor((i%6+.5)*32/6);
        for (let z=0;z<10;z++) {
            const id=at(x,y,z),h=tops[id*1024+spot];
            if (isRock(id)&&(h||!z)&&(!z||16*z+h>base[q])) {base[q]=16*z+h;owner[q]=id;level[q]=z}
        }
        // The rock closes over tiles 630 and 631, which only carry a cliff.
        if (base[q]<16&&(owner[q]===630||owner[q]===631||at(x,y,0)===537)) {base[q]=16;level[q]=0}
    }
    /** The rock of a tile is named after all that shapes it: the columns up to two away, the craters near it and its lava. See source/ground.py. */
    function rock(x,y) {
        const around=[x&3,y&3];
        for (let z=0;z<10;z++) around.push(isLava(at(x,y,z))?at(x,y,z):0);
        for (let j=6*y-2;j<6*y+8;j++) for (let i=6*x-2;i<6*x+8;i++) around.push(...i<0||j<0||i>=n||j>=n?[-1,-1,-1]:[base,owner,level].map(a=>a[n*j+i]));
        for (const c of crater.values()) {
            const dx=c.x-32*x-16,dy=c.y-32*y-16;
            if (Math.max(Math.abs(dx),Math.abs(dy))<64) around.push(dx,dy,c.r,c.z);
        }
        return piece(`ground/${createHash('md5').update(new Int16Array(around)).digest('hex').slice(0,12)}`);
    }
    const carpet=new Set();
    for (let y=0;y<100;y++) for (let x=0;x<100;x++) {
        if (at(x,y,0)===537) continue;
        const shape=rock(x,y);
        // Flora on level ground takes the place of the rock, so no rim shows between tiles.
        if (isFlora(at(x,y,1))&&shape.vertices.length===48&&Math.abs(shape.vertices[2]-16)<.001) {carpet.add(100*y+x);continue}
        put(shape,x,y);
    }

    for (const {x,y,r,z,floor} of crater.values()) {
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
