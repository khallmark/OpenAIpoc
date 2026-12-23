// Equipment trunks: two sizes bound in steel with a clasp in front, and one plain
// dark case seen from behind. The hidden sides repeat the visible ones.
import {rod, plain} from './film-parts.js';

function trunk(k,[w,d,h,bound]) {
    const W=w/2, D=d/2, lid=h*.7, edge=bound ? 'steel' : 'case', t=bound ? .85 : .5;
    const ring=(z,e)=>[[-W+e,-D+e,z],[W-e,-D+e,z],[W-e,D-e,z],[-W+e,D-e,z]];
    // Panels set back inside the frame, with a dark gap under the lid.
    k.loft([ring(.2,.35),ring(lid,.35)],'case',{caps:false});
    k.loft([ring(lid,.35),ring(h-.03,.35)],'case');
    k.loft([ring(lid-.1,.2),ring(lid+.15,.2)],'seam',{caps:false});
    // Rails round the case at four heights, and posts at its corners.
    for (const [z,Z] of [[.1,.65],[lid-.55,lid-.1],[lid+.15,lid+.6],[h-.5,h]]) {
        const loops=[ring(z,t),ring(z,0),ring(Z,0),ring(Z,t)];
        for (let j=0;j<4;j++) for (let b=1;b<4;b++) {
            const i=(j+1)%4;
            k.face([loops[b-1][j],loops[b-1][i],loops[b][i],loops[b][j]],[0,1,2].map(n=>(loops[0][j][n]+loops[0][i][n]+loops[2][j][n]+loops[2][i][n])/4),edge);
        }
    }
    for (const s of [-1,1]) for (const r of [-1,1]) for (const [z,Z] of [[.65,lid-.55],[lid+.6,h-.5]]) {
        const [x,y,X,Y]=[s*W,r*D,s*(W-t),r*(D-t)], inside=[X,Y,(z+Z)/2];
        k.face([[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]],inside,edge);
        k.face([[x,y,z],[x,Y,z],[x,Y,Z],[x,y,Z]],inside,edge);
        k.face([[X,y,z],[X,r*(D-.35),z],[X,r*(D-.35),Z],[X,y,Z]],[x,y,z],edge);
        k.face([[x,Y,z],[s*(W-.35),Y,z],[s*(W-.35),Y,Z],[x,Y,Z]],[x,y,z],edge);
    }
    plain(k,[-1.5,D-.1,lid-2],[1.5,D+.3,lid+.8],bound ? 'steel' : 'seam');
    plain(k,[-.5,D+.25,lid-1.4],[.5,D+.5,lid-.4],'seam');
    // A carrying handle on each end.
    for (const s of [-1,1]) rod(k,[[s*(W-.4),-2,h*.42],[s*(W+.35),-1.7,h*.36],[s*(W+.35),1.7,h*.36],[s*(W-.4),2,h*.42]],.28,bound ? 'steel' : 'seam',4);
}

export default {
    name:'Film equipment trunk',
    placed:84,
    copies:[
        {cells:{'50F230':[0,0,0]},shape:[19.6,12.8,8.6,true],yaw:-28},
        {cells:{'50F231':[0,0,0]},shape:[20.8,13.4,6.6,false],yaw:-4},
        {cells:{'50F232':[0,0,0]},shape:[16.6,14.2,7.7,true],yaw:13},
    ],
    look:{case:135,steel:234,seam:242},
    surface:key=>({case:'leather',steel:'steel'})[key] ?? 'matte',
    build:trunk,
};
