// Red seat cushions with gilt ends, on the Senate's marble steps and in two
// piles. The back of a cushion is plain gold cloth, as the one leaning on the
// taller pile shows.
const stations=[[-7,.8,.35],[-6.75,.95,.8],[-5.9,1,1],[-4.75,.97,.82],[-4,.97,1],[4,.97,1],[4.75,.97,.82],[5.9,1,1],[6.75,.95,.8],[7,.8,.35]];

function cushion(k) {
    const n=10, square=v=>Math.sign(v)*Math.abs(v)**.5;
    const rings=stations.map(([x,w,h])=>Array.from({length:n},(_,j)=>{
        const a=(j+.5)*2*Math.PI/n;
        return [x,6.6*w*square(Math.cos(a)),.95+.95*h*square(Math.sin(a))];
    }));
    k.loft(rings,(band,j)=>j<0 || band<3 || band>5 ? 'gilt' : j<5 || j===9 ? 'red' : 'back');
}

const thick=1.62;
const piles={
    // [x, y, turn] from the bottom up.
    low:[[1,.8,-45],[.8,.7,-10],[1.1,.6,-24],[1,.8,-14],[1.2,.7,-8]],
    tall:[[1.8,-1.8,-8],[1.6,-1.5,-13],[1.9,-1.7,-7],[1.6,-1.8,-15],[1.8,-1.5,-9],[1.5,-1.7,-17],[1.7,-1.8,-12]],
};

function seat(k,shape) {
    if (typeof shape==='string') {
        piles[shape].forEach(([x,y,turn],i)=>k.at([x,y,i*thick],turn,()=>cushion(k)));
        if (shape==='tall') k.within(([x,y,z])=>{
            // One more leans on the pile, back outward.
            const a=62*Math.PI/180, h=z*k.tall, c=Math.cos(-.17), s=Math.sin(-.17);
            const u=x, v=9.1-(y+6.6)*Math.cos(a)+h*Math.sin(a), w=.05+((y+6.6)*Math.sin(a)+h*Math.cos(a))/k.tall;
            return [-.6+c*u-s*v,-.2+s*u+c*v,w];
        },()=>k.within(([x,y,z])=>[x*.98,y,1.9-z],()=>cushion(k)));
        return;
    }
    // The step takes its paint from the sprite, so it matches the steps beside it.
    // Its top is one clean texel, because the sprite's top holds the old cushion.
    const [h,x,y,turn,top]=shape;
    k.face([[-12,-12,h],[12,-12,h],[12,12,h],[-12,12,h]],[0,0,0],{uv:Array(4).fill(top)});
    for (const s of [-1,1]) for (const across of [false,true]) {
        const edge=[[-12,0],[12,0],[12,h],[-12,h]];
        k.face(edge.map(([t,z])=>across ? [t,12*s,z] : [12*s,t,z]),[0,0,h/2],
            {uv:edge.map(([t,z])=>[Math.min(47.4,Math.max(.6,across ? 12+t : 36-t)),58+t/2-2*z+(z ? .7 : -.7)])});
    }
    k.at([x,y,h],turn,()=>cushion(k));
}

const step=(tag,...shape)=>({cells:{[tag]:[0,0,0]},shape,at:[12,12,0]});
export default {
    name:'Senate cushion',
    placed:71,
    copies:[step('01F40',15,-1.5,-1,0,[21.5,30.5]),step('01F41',11,.3,1.3,-24,[34.5,35.5]),step('01F42',7,1.8,1.8,-9,[18.5,46.5]),
        {cells:{'01F59':[0,0,0]},shape:'low'},{cells:{'01F60':[0,0,0]},shape:'tall'}],
    look:{red:163,gilt:169,back:162},
    surface:()=>'matte',
    build:seat,
};
