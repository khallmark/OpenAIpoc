// Curved walls, one tile thick, that the maps join into pipes to walk through
// and round-sided pools. A wall bulges to one side: the Water Company and Sewage
// walls over two floors, the Recycling Plant's over one. Corners join two walls.
import {block, piece, pieces} from './vat-parts.js';
import {blades} from './pedestal-fan.js';

const T=1.633, R=34.3, THICK=2.3, HALF=20*T;
// How far a wall stands out at a true height from its middle, 0 to 24.
const bulge=(r,h)=>Math.max(0,24-R+Math.sqrt(Math.max(0,r*r-h*h)));

// Heights above the widest point, as map units. The last one is the open edge.
const steps=[0,5.5,10.5,14.5,17.6,19.9995];

// A wall is an arm along x, an arm along y, or a corner with both. `x` and `y`
// name the edge each arm reaches (or 'through'), `bx` and `by` which way the
// walls bulge: `by` for the arm along x and `bx` for the arm along y.
function outline({x,y,bx,by},out) {
    const u=bx>0 ? out : 24-out, v=by>0 ? out : 24-out;
    if (x==='through') return [[[0,v],[0,by]],[[24,v],[0,by]]];
    if (y==='through') return [[[u,0],[bx,0]],[[u,24],[bx,0]]];
    // The two arms meet in a round corner that shrinks with their length.
    const dx=x==='+' ? 1 : -1, dy=y==='+' ? 1 : -1, arm=dx>0 ? 24-u : u;
    const ball=dx!==bx, r=Math.min(arm,ball ? 24 : 5), n=ball ? 6 : 3;
    const list=[[[x==='+' ? 24 : 0,v],[0,by]]];
    for (let i=0;i<=n;i++) {
        const a=i/n*Math.PI/2, c=Math.cos(a), s=Math.sin(a);
        list.push([[u+dx*r*(1-s),v+dy*r*(1-c)],[bx*s,by*c]]);
    }
    list.push([[u,y==='+' ? 24 : 0],[bx,0]]);
    return list;
}

function wall(k,shape) {
    const {level,foot,rust}=shape, up=level!=='low';
    const z=h=>up ? h : 20-h;
    const outer=steps.map(h=>outline(shape,bulge(R,h*T)+(h===steps[5] ? .4 : 0))), inner=steps.map(h=>outline(shape,bulge(R-THICK,h*T)));
    const skin=(rows,way,ink)=>{
        for (let i=1;i<rows.length;i++) for (let j=1;j<rows[i].length;j++) {
            const [[a,n],[b,m]]=[rows[i-1][j-1],rows[i-1][j]], [[c],[d]]=[rows[i][j],rows[i][j-1]];
            const quad=[[...a,z(steps[i-1])],[...b,z(steps[i-1])],[...c,z(steps[i])],[...d,z(steps[i])]];
            const mid=[0,1,2].map(q=>quad.reduce((sum,p)=>sum+p[q],0)/4), lean=(steps[i-1]+steps[i])/2/20*(up ? 1 : -1);
            k.face(quad,[mid[0]-way*(n[0]+m[0]),mid[1]-way*(n[1]+m[1]),mid[2]-way*lean],ink);
        }
    };
    skin(outer,1,'shell');
    skin(inner,-1,'lining');
    // The open edge, and the ends for walls that stop in the open.
    const [a,b]=[outer.at(-1),inner.at(-1)];
    const top=z(20), edge=up ? top-.02 : top+.02;
    if (!rust) for (let j=1;j<a.length;j++) k.face([[...a[j-1][0],edge],[...a[j][0],edge],[...b[j][0],edge],[...b[j-1][0],edge]],[12,12,up ? 0 : 20],'shell');
    for (const [j,x,y] of [[0,shape.x==='through' ? -1 : shape.x==='+' ? 1 : shape.x ? -1 : 0,shape.x ? 0 : -1],[-1,shape.x==='through' ? 1 : 0,shape.x==='through' ? 0 : shape.y==='-' ? -1 : 1]])
        for (let i=1;i<steps.length;i++) {
            const quad=[[outer,i-1],[outer,i],[inner,i],[inner,i-1]].map(([rows,q])=>[...rows[q].at(j)[0],z(steps[q])]);
            const mid=[0,1,2].map(q=>quad.reduce((sum,p)=>sum+p[q],0)/4);
            k.face(quad,[mid[0]-x,mid[1]-y,mid[2]],'shell');
        }
    // Pools carry a rusty lip round the top and a rusty weld at the widest point.
    if (rust) {
        const strip=(h,H,from,to)=>{
            const [p,q]=[outline(shape,from),outline(shape,to)];
            for (let j=1;j<p.length;j++) {
                const flat=(rows,h)=>[[...rows[j-1][0],h],[...rows[j][0],h]], way=p[j-1][1].map((v,i)=>v+p[j][1][i]);
                const quad=(a,b,x,y,z)=>{
                    const points=[...a,...b.reverse()], mid=[0,1,2].map(i=>points.reduce((sum,p)=>sum+p[i],0)/4);
                    k.face(points,[mid[0]-x,mid[1]-y,mid[2]-z],'rust');
                };
                quad(flat(q,h),flat(q,H),...way,0);
                quad(flat(p,h),flat(p,H),...way.map(v=>-v),0);
                quad(flat(p,H),flat(q,H),0,0,1);
                quad(flat(p,h),flat(q,h),0,0,-1);
            }
        };
        if (up) strip(18.6,19.96,0,4.6);
        if (level==='half') strip(2,4.4,21.6,23.99);
        if (level==='low') strip(12.6,14.6,20.6,22.8);
    }
    if (foot) {
        const turn=shape.x ? ([a,b,c])=>[a,by(shape.by,b),c] : ([a,b,c])=>[by(shape.bx,b),a,c];
        k.within(turn,()=>{
            block(k,[4,9,2],[20,23.8,2.9],'shell');
            // A web under the curve.
            const web=[[9,2.9],[21,2.9],[19.4,9.5],[14.5,6.2]];
            k.loft([6,18].map(a=>web.map(([b,c])=>[a,b,c])),'shell');
        });
    }
}
const by=(way,v)=>way>0 ? v : 24-v;

// A ship's propeller in the middle of a pipe, on the blades of the pedestal fan.
// The hub's axis is y, and the blades reach 26.5 from it.
function propeller(k,[x,y,z]) {
    k.within(([a,b,c])=>[x+a*5.55,y+(b-2.55)*5.55,z+c*5.55],()=>{
        k.at([0,0],0,()=>blades(k,5));
        const hub=[[.0,1.5],[.8,1.7],[.95,2.1],[.95,2.9],[.7,3.5],[0,3.85]], ring=([r,b])=>Array.from({length:10},(_,i)=>[r*Math.cos(i*Math.PI/5),b,r*Math.sin(i*Math.PI/5)/T]);
        k.loft(hub.map(ring),'hub');
    });
}
// In a pipe along y the propeller spans three tiles. A deck closes the bottom.
function fanAcross(k) {
    propeller(k,[36,15,20]);
    block(k,[0,0,2],[72,24,3],'shell');
}
// The same in a pipe along x, which stands on its curved floor.
function fanAlong(k) {
    k.within(([x,y,z])=>[y,x,z],()=>propeller(k,[36,12,20]));
    block(k,[0,24,2],[24,48,3],'shell');
}

const xwall=(by,level,foot)=>({x:'through',by,level,foot}), ywall=(bx,level,foot)=>({y:'through',bx,level,foot});
const corner=(x,y,bx,by,level)=>({x,y,bx,by,level});
// The Water Company and Sewage sprites come in the same order.
const tall=(set,rust)=>Object.fromEntries(Object.entries({
    138:xwall(1,'up'),139:xwall(1,'low'),140:xwall(-1,'low'),141:xwall(-1,'up'),142:xwall(1,'low',true),143:xwall(-1,'low',true),
    144:ywall(1,'up'),145:ywall(1,'low'),146:ywall(-1,'low'),147:ywall(-1,'up'),148:ywall(1,'low',true),149:ywall(-1,'low',true),
    150:corner('-','-',-1,-1,'up'),151:corner('-','-',-1,-1,'low'),152:corner('+','-',1,-1,'up'),153:corner('+','-',1,-1,'low'),
    154:corner('-','+',-1,1,'up'),155:corner('-','+',-1,1,'low'),156:corner('+','+',1,1,'up'),157:corner('+','+',1,1,'low'),
    158:corner('+','-',-1,1,'low'),159:corner('+','-',-1,1,'up'),160:corner('-','-',1,1,'low'),161:corner('-','-',1,1,'up'),
    162:corner('+','+',-1,-1,'low'),163:corner('+','+',-1,-1,'up'),164:corner('-','+',1,-1,'low'),165:corner('-','+',1,-1,'up'),
}).map(([n,shape])=>[`${set}F${n}`,{...shape,rust}]));
const half=Object.fromEntries(Object.entries({
    58:xwall(1),63:xwall(-1),66:ywall(1),71:ywall(-1),74:corner('-','-',-1,-1),76:corner('+','-',1,-1),78:corner('-','+',-1,1),80:corner('+','+',1,1),
    83:corner('+','-',-1,1),85:corner('-','-',1,1),87:corner('+','+',-1,-1),89:corner('-','+',1,-1),
}).map(([n,shape])=>[`33F${n}`,{...shape,level:'half',rust:true}]));
const fans={
    '20F166':{fan:'across',tile:[2,0,1],...ywall(1,'up')},'20F167':{fan:'across',tile:[1,0,1]},'20F168':{fan:'across',tile:[0,0,1],...ywall(-1,'up')},
    '20F169':{fan:'across',tile:[2,0,0],...ywall(1,'low')},'20F170':{fan:'across',tile:[1,0,0]},'20F171':{fan:'across',tile:[0,0,0],...ywall(-1,'low')},
    '20F172':{fan:'along',tile:[0,2,1],...xwall(1,'up')},'20F173':{fan:'along',tile:[0,1,1]},'20F174':{fan:'along',tile:[0,1,0]},'20F175':{fan:'along',tile:[0,0,1],...xwall(-1,'up')},
};

export default {
    name:'Tunnel wall',
    placed:4016,
    copies:pieces({...tall(19,true),...tall(20),...half,...fans},{shell:226,lining:104,rust:161,blade:237,hub:222}),
    surface:key=>({rust:'matte',blade:'steel',hub:'chrome'})[key] ?? 'paint',
    build:(k,shape)=>{
        if (shape.level) wall(k,shape);
        if (shape.fan) piece(k,`fan ${shape.fan}`,shape.fan==='across' ? fanAcross : fanAlong,shape.tile);
    },
};
