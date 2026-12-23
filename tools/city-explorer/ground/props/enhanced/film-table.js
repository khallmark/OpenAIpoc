// The table the model city stands on: a wooden rim around a pale street plan with
// gray blocks, on round columns and steel trusses. The sprites show the trusses
// along the near sides only. The far sides and their column repeat them.
import {rod} from './film-parts.js';

const TOP=19.2, UNDER=17.6;

// Edges of the table a tile holds, its gray blocks as [x, y, X, Y], and which way its brace climbs.
const tiles={
    '50F159':['se',[[0,0,6.5,7]]], '50F160':['e',[[0,0,6.5,24]],1], '50F161':['e',[[0,0,5.5,18],[0,22,6.5,24]]],
    '50F162':['e',[[0,0,5.5,18],[0,22,6.5,24]],1], '50F163':['e',[[0,9,5.5,24]]], '50F164':['ne',[]],
    '50F165':['s',[[0,0,24,7]]], '50F166':['',[[0,0,24,24]]], '50F167':['',[[0,0,24,18],[0,22.5,24,24]]],
    '50F168':['',[[0,9,24,24]]], '50F169':['n',[]], '50F170':['s',[[0,0,21.5,7]],1], '50F171':['',[[0,0,21.5,24]]],
    '50F172':['n',[],1], '50F173':['s',[[15,0,24,7]]], '50F174':['',[[15,0,24,24]]], '50F175':['',[[15,0,24,24]]],
    '50F176':['n',[]], '50F177':['sw',[]], '50F178':['w',[]], '50F179':['nw',[]],
};

// A raised slab. Neighbors carry it on, so it has no side on the edge of the tile.
function slab(k,[x,y,X,Y],z,Z,ink) {
    const middle=[(x+X)/2,(y+Y)/2,z-1];
    k.face([[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]],middle,ink);
    for (const [a,b] of [[[x,y],[X,y]],[[X,y],[X,Y]],[[X,Y],[x,Y]],[[x,Y],[x,y]]])
        if (![0,1].some(i=>a[i]===b[i] && (a[i]===0 || a[i]===24)))
            k.face([[...a,z],[...b,z],[...b,Z],[...a,Z]],middle,ink);
}

function table(k,tag) {
    const [edges,blocks,climbs]=tiles[tag], has=e=>edges.includes(e);
    const x=has('w') ? 10.5 : 0, X=has('e') ? 23.7 : 24, y=has('n') ? 8 : 0, Y=has('s') ? 23.7 : 24;
    // Where the street plan ends inside the rim.
    const street=[has('w') ? 15.5 : 0,has('n') ? 13 : 0,has('e') ? 13 : 24,has('s') ? 13.5 : 24];
    k.face([[x,y,UNDER],[X,y,UNDER],[X,Y,UNDER],[x,Y,UNDER]],[12,12,UNDER+1],'under');
    if (has('n')) slab(k,[x,y,X,street[1]],UNDER,TOP,'wood');
    if (has('s')) slab(k,[x,street[3],X,Y],UNDER,TOP,'wood');
    if (has('w')) slab(k,[x,street[1],street[0],street[3]],UNDER,TOP,'wood');
    if (has('e')) slab(k,[street[2],street[1],X,street[3]],UNDER,TOP,'wood');
    slab(k,street,UNDER,TOP+.3,'street');
    for (const block of blocks) slab(k,block,TOP+.3,TOP+.6,'block');

    // Trusses run along each edge between the columns.
    const from=has('w') ? 15 : 0, to=has('e') ? 20 : 24, low=has('n') ? 13 : 0, high=has('s') ? 20 : 24;
    const truss=(a,b,at,near)=>{
        const bar=(p,q,r,sides=4)=>rod(k,[at(...p),at(...q)],r,'steel',sides);
        bar([a,5],[b,5],.6);
        if (near) bar([a,11.3],[b,11.3],.5,3);
        if (b-a<20) return;
        for (const u of [6,18]) bar([u,5],[u,UNDER],.75,3);
        bar([a+.6,climbs ? 5 : UNDER],[b-.6,climbs ? UNDER : 5],.5,3);
    };
    if (has('s')) truss(from,to,(u,z)=>[u,20,z],true);
    if (has('n')) truss(from,to,(u,z)=>[u,13,z]);
    if (has('e')) truss(low,high,(u,z)=>[20,u,z],true);
    if (has('w')) truss(low,high,(u,z)=>[15,u,z]);
    if (edges.length===2) k.lathe([[3.9,2],[3.9,2.5],[2,3.2],[1.9,UNDER]],'column',
        {at:[has('w') ? 15 : 20,has('n') ? 13 : 20],sides:3});
}

export default {
    name:'Film model city table',
    placed:291,
    copies:Object.keys(tiles).map(tag=>({cells:{[tag]:[0,0,0]},shape:tag,at:[0,0,0]})),
    look:{wood:174,street:233,block:25,under:167,steel:232,column:233},
    surface:key=>({wood:'wood',steel:'steel'})[key] ?? (key==='column' ? 'paint' : 'matte'),
    build:table,
};
