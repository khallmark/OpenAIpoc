// Clumps of thin alien stalks. The same few clumps come back in every alien
// building, with other colors and other tips, so one shape draws them all.
// Each stalk stands where the sprite shows its foot or, for the vines that reach
// the ceiling, its cut end. The sprites hide the far side of each clump.
import {ball, circle, clamp, corner, finish, growth, inside, limb, mix, panel, random, skin, spot} from './alien-parts.js';

// Stalks that end in the room: [u, foot v, tip v, small].
const standing={
    63:[[10,49,20],[18,49,10],[26,49,20],[37,50,18],[24,58,37]],
    64:[[8,49,30,1],[15,55,41,1],[19,49,22],[21,58,46,1],[26,50,27,1],[31,56,37],[35,49,38,1]],
    66:[[11,49,24],[14,55,43,1],[19,47,19],[24,50,10],[19,58,34],[31,57,41,1],[37,50,17]],
    69:[[5,51,22],[10,49,23],[18,47,9],[14,56,33,1],[18,53,22],[24,58,37],[25,49,19],[29,47,17],[30,53,36,1],[32,56,46,1],[36,51,18],[42,53,28]],
    pins:[[10,49,28],[18,49,14],[19,51,28],[25,49,23],[35,50,27],[23,58,41]],
    stubs:[[10,49,33],[18,49,24],[23,58,35],[36,50,32]],
    shoots:[[10,49,35],[21,50,24],[19,58,33],[14,55,46,1],[29,56,46,1],[35,50,31]],
};
// Vines that pass through the ceiling: [u, v] of the cut end, then the height
// of the tassel for those that hang.
const hanging={
    65:[[10,8],[14,14],[22,17],[24,9],[30,15],[36,8],[21,3]],
    67:[[10,8],[18,8],[24,16],[26,6],[36,8]],
    68:[[10,8],[14,5],[16,14],[18,8],[20,4],[24,16],[26,6],[30,5],[30,11],[32,15],[36,8],[40,10],[6,10],[40,13],[22,10]],
    71:[[10,8,12],[18,8,15.5],[26,8,14.5],[24,17,9.5],[36,9,8]],
    72:[[6,10,14.5],[10,8,7],[16,16,9.5],[24,17,13],[32,15,10],[40,12,14],[18,4,0,11],[20,8,0,12],[24,2,0,10],[26,6,0,13],[32,5,0,12],[36,9,0,11]],
    73:[[10,8,3.9],[14,14,9.5],[22,17,3.9],[30,15,10.5],[36,8,3.9],[18,4,0,9],[26,3,0,8],[26,9,0,10]],
    74:[[10,8,3.9],[18,8,10],[26,8,14.5],[24,17,9],[36,9,3.9]],
    75:[[6,10,5],[16,16,10.5],[24,17,7.5],[32,15,4],[40,12,6.5],[36,9,12],[20,8,7.5],[10,8,0,10],[18,4,0,9],[24,2,0,10],[26,6,0,9],[32,5,0,8]],
};

// A knobbly stem from one height to another. It sways, and swells at each joint.
// `cut` ends it at the ceiling, where the section shows once the floor above is
// taken off.
function stem(k,[x,y],from,to,r,rnd,{step=5,foot=true,last=.8,cut=false,sides=4}={}) {
    const top=cut ? 19.99 : to, n=Math.max(2,Math.round((top-from)/step)), rows=[];
    if (foot) rows.push([from,r*1.1,0,0]);
    for (let i=0;i<=n;i++) {
        const swell=i===0 && foot ? 1.6 : i===n ? cut ? 1.35 : last : i%2 ? .74 : 1.3, sway=i===0 || i===n ? .1 : .5;
        rows.push([mix(from+(foot ? .9 : 0),top,i/n),r*swell,(rnd()-.5)*2*sway,(rnd()-.5)*2*sway]);
    }
    // The upper side of each joint is lighter, as in the sprites.
    growth(k,rows,sides,(b,j)=>j<0 ? 'cut' : rows[b+1][1]<rows[b][1] ? 'joint' : 'stem',{at:[x,y],ends:[false,cut],phase:rnd()*2});
}

const tips={
    // A pale candle in a collar of pointed leaves.
    candle(k,[x,y],z,small,rnd) {
        const h=small ? 2.6 : 5, s=small ? .72 : 1, turn=rnd()*2;
        growth(k,[[z-h,.9*s],[z-.6,1.05*s],[z,.3*s]],4,'candle',{at:[x,y],ends:[false,true]});
        for (let i=0;i<3;i++) {
            const a=turn+i*Math.PI*2/3, p=(r,b,d)=>[clamp(x+r*s*Math.cos(a+b),.1,23.9),clamp(y+r*s*Math.sin(a+b),.1,23.9),z-h+d*s];
            panel(k,[p(.5,-.9,-.5),p(3.7,0,i%2 ? -.5 : .4),p(.5,.9,-.5)],'leaf',true);
        }
        growth(k,[[z-h-1.1,.8*s],[z-h+.1,1.8*s]],4,'leaf',{at:[x,y],ends:[false,true]});
        return z-h-.8*s;
    },
    pin:(k,[x,y],z)=>{ ball(k,[x,y,z-1.25],2.05,'bead',{sides:12,rows:7}); return z-2; },
    stub:(k,at,z)=>{ growth(k,[[z-2.2,.8],[z-1.2,1.15],[z-.35,.85],[z,.2]],6,'stem',{at}); return z-2; },
    bud:(k,at,z,small)=>{
        const s=small ? .7 : 1;
        growth(k,[[z-4*s,.6*s],[z-2.6*s,1.35*s],[z-1.3*s,1.05*s],[z,.06]],7,b=>b>1 ? 'glint' : 'bud',{at});
        return z-3.8*s;
    },
    orb:(k,[x,y],z,small)=>glow(k,[x,y],z-(small ? 1.9 : 3)/k.tall,small ? 1.9 : 3)-(small ? 1.2 : 1.9),
};
// A glowing bulb in a dark cup.
function glow(k,at,z,r) {
    const p=at.map(c=>clamp(c,r,24-r));
    k.moving({kind:'lamp'},()=>ball(k,[...p,z],r,'orb',{sides:12,rows:7}));
    growth(k,[[z-r*1.06/k.tall,r*.25],[z-r*.8/k.tall,r*.72],[z-r*.4/k.tall,r*1.05],[z-r*.3/k.tall,r*.93]],8,'cup',{at:p,ends:[true,false]});
    return z;
}
function tassel(k,[x,y],z,rnd) {
    const r=2.7, at=[clamp(x,3,21),clamp(y,3,21)];
    growth(k,[[z-1.3,2.1],[z-.5,2.75],[z+.7,2.1],[z+1.7,.8]],8,b=>b ? 'bulb' : 'leaf',{at,ends:[true,false]});
    for (let i=0;i<7;i++) {
        const a=i*2*Math.PI/7+rnd()*.5, c=[at[0]+r*.72*Math.cos(a),at[1]+r*.72*Math.sin(a)], low=Math.max(2.02,z-1.3-mix(1,2.6,rnd()));
        skin(k,[[...circle(3,b=>[c[0]+.4*Math.cos(b),c[1]+.4*Math.sin(b),low+.01])].map(p=>[mix(c[0],p[0],.1),mix(c[1],p[1],.1),low]),
            circle(3,b=>[c[0]+.4*Math.cos(b),c[1]+.4*Math.sin(b),z-1.1])],'leaf',{ends:[false,false]});
    }
}

function stalks(k,{clump,tip,orbs=[],extra}) {
    const rnd=random(clump.length*977+String(clump).charCodeAt(0)*131+(standing[clump]?.length ?? 0)), pin=tip==='pin';
    if (standing[clump]) for (const [u,v,top,small] of standing[clump]) {
        const at=spot(u,v-1).map(c=>clamp(c,2.6,21.4)), z=Math.min(19.7,(v-top)/2), low=tips[tip](k,at,z,small,rnd);
        if (pin) growth(k,[[1.6,1.45],[low,1.45]],8,'stem',{at,ends:[false,false]});
        else stem(k,at,1.6,Math.max(3,low+.1),small ? .95 : 1.3,rnd,{last:.7});
        continue;
    }
    // A cut end is level with the ceiling, so it shows where the floor above is taken off.
    const ends=hanging[clump] ?? [], drops=orbs.map(([u,v,r])=>{
        const near=[...ends].map(e=>({e,z:20-(v-e[1])/2})).filter(({z})=>z>3.5 && z<17.5).sort((a,b)=>Math.abs(a.e[0]-u)-Math.abs(b.e[0]-u))[0];
        return {at:near.e,z:near.z,r};
    });
    for (const end of ends) {
        const [u,v,bulb,stop]=end, at=spot(u,40+v).map(c=>clamp(c,2.6,21.4));
        const low=extra==='bulb' ? 9 : bulb ? bulb+1.4 : stop ?? 1.6;
        if (pin) {
            growth(k,[[low,1.45],[19.3,1.45]],8,'stem',{at,ends:[false,false]});
            growth(k,[[19.3,1.45],[19.6,1.9],[19.99,1.9]],8,(b,j)=>j<0 ? 'cut' : 'stem',{at,ends:[false,true]});
        } else stem(k,at,low,20,1.3,rnd,{foot:!bulb && !extra,cut:true});
        if (bulb) tassel(k,at,bulb,rnd);
        for (const d of drops) if (d.at===end) glow(k,at.map(c=>c+(c<12 ? .5 : 1)),d.z,d.r);
    }
    if (extra==='stump') {
        // The vines climb a hollow trunk that spreads over the floor.
        const at=[13,13], lobes=a=>1+.09*Math.sin(5*a+1)+.05*Math.sin(11*a);
        growth(k,[[1.6,10.7],[2.4,10.3],[3.6,8.2],[6,6.2],[10,4.8],[15,4.1],[19.99,3.9]],18,b=>b<0 ? 'cut' : b<2 ? 'leaf' : 'stem',{at,lobes,ends:[false,false]});
        growth(k,[[19.97,3.9],[19.99,3.88]],18,'cut',{at,lobes,ends:[false,true]});
    }
    if (extra==='bulb') {
        // A big glossy bulb that the vines grow into.
        const lobes=a=>1+.07*Math.cos(6*a), rows=[[1.7,2.2],[2.5,4.4],[4.6,6.6],[7.4,7],[10.2,5.6],[12.2,3.6],[13,1.6]];
        growth(k,rows,18,'gloss',{lobes});
        for (let i=0;i<6;i++) {
            const a=(i+.5)*Math.PI/3, hs=[2.4,4.6,7.4,10.2,12.4,14.4];
            const o=[Math.cos(a),Math.sin(a),0], p=hs.map((z,j)=>{ const r=j===5 ? 6.3 : rows[Math.min(j+1,5)][1]+.15; return [12+r*o[0],12+r*o[1],z]; });
            limb(k,p.map((q,i)=>[...q,[.3,.55,.7,.65,.5,.12][i]]),4,'stem');
        }
    }
}

const greens={stem:145,joint:142,cut:190,candle:170,leaf:142,bulb:141}, purples={stem:51,joint:219,cup:13,cut:219,bud:190,glint:187,orb:158};
const copy=(tag,shape,look)=>({cells:{[tag]:corner},at:corner,shape:{...shape,clump:String(shape.clump)},look});
const surface=finish({stem:'leaf',joint:'leaf',cup:'leaf',leaf:'leaf',bulb:'leaf',candle:'plastic',bead:'glaze',orb:'glaze',bud:'plastic',glint:'plastic',gloss:'glaze'});

const kind=(name,placed,copies)=>({name,placed,copies,surface,soft:true,build:(k,shape)=>inside(k,k=>stalks(k,shape))});
export default [
    kind('Alien candle stalks',482,[
        ...[63,64,66,69].map(n=>copy(`41F${n}`,{clump:n,tip:'candle'},greens)),
        ...[64,66,69].map(n=>copy(`42F${n}`,{clump:n,tip:'candle'},greens)),
        ...[63,64,66].map(n=>copy(`45F${n}`,{clump:n,tip:'candle'},greens))]),
    kind('Alien vines',1165,[
        copy('39F65',{clump:65},purples),
        ...[65,67,68].flatMap(n=>[copy(`41F${n}`,{clump:n},greens),copy(`42F${n}`,{clump:n},greens),copy(`46F${n}`,{clump:n},purples)])]),
    kind('Alien hanging vines',36,[
        ...[72,73,75].map(n=>copy(`41F${n}`,{clump:n},greens)),...[71,72,73,74,75].map(n=>copy(`42F${n}`,{clump:n},greens))]),
    kind('Alien bead pins',22,[copy('43F63',{clump:'pins',tip:'pin'},{stem:219,bead:172}),copy('43F67',{clump:67,tip:'pin'},{stem:219,cut:187})]),
    kind('Alien bare shoots',15,[copy('44F63',{clump:'stubs',tip:'stub'},greens),copy('44F66',{clump:'shoots',tip:'stub'},greens)]),
    kind('Alien bud stalks',37,[63,64,66,69].map(n=>copy(`46F${n}`,{clump:n,tip:'bud'},purples))),
    kind('Alien glow stalks',13,[64,66,69].map(n=>copy(`47F${n}`,{clump:n,tip:'orb'},purples))),
    kind('Alien glow vines',16,[
        copy('44F69',{clump:68,orbs:[[11,31,2.1],[27,22,2.1],[24,42,1.6]]},{...greens,orb:230,cup:246}),
        copy('44F70',{clump:67,orbs:[[18,37,2.1]]},{...greens,orb:230,cup:246}),
        copy('47F65',{clump:65,orbs:[[10,19,2.2],[14,38,2.2],[31,30,2.2],[28,43,3.3]]},purples),
        copy('47F67',{clump:67,orbs:[[18,30,3],[26,18,1.8],[27,41,2]]},purples),
        copy('47F68',{clump:68,orbs:[[7,20,1.7],[26,22,2.4],[17,46,2.6],[24,43,1.8],[31,39,2.8]]},purples)]),
    kind('Alien rooted vines',6,[copy('44F72',{clump:65,extra:'stump'},greens),copy('44F73',{clump:67,extra:'bulb'},{...greens,gloss:142})]),
];
