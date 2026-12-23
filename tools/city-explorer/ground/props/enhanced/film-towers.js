// Miniature tower blocks for the model city. Where a sprite shows a rough brown
// face, the building goes on in the next tile, so it ends flush with the edge
// and carries on there. The far faces repeat the near ones.
import {plain} from './film-parts.js';

// Buildings as [x, y, X, Y, height, facade]. `ribs` have upright fins, `grid`
// rows of windows, `bands` pale balconies and `plain` nothing.
const tiles={
    '50F180':[[7.5,0,20,6.5,13,'ribs']],
    '50F181':[[7.5,8.5,20,24,13,'ribs'],[7.5,1,13.5,8.5,15,'grid'],[14,1,21.5,8.5,6.5,'grid']],
    '50F182':[[1,10.5,11,20.5,20,'grid'],[0,20.5,5.5,24,10.5,'pale'],[14,3,23.5,14,15.5,'grid'],[17,.3,23.5,3,8,'plain']],
    '50F183':[[1,10.5,11,20.5,5,'grid']],
    '50F185':[[6,12,16,22,12.5,'ribs']],
    '50F186':[[0,1,5,16,4.5,'plain'],[0,3,4.5,13,13.5,'grid']],
    '50F187':[[0,12.5,4.5,22,10,'grid']],
    '50F188':[[3,6,14.5,16,8,'ribs'],[3,1.5,12,6,13,'plain'],[15,1,24,16,4.5,'grid'],[17,3,24,13,13.5,'grid']],
    '50F189':[[0,10,9,21.5,8.5,'bands'],[18.5,12.5,24,22,10,'grid']],
    '50F190':[[0,10,9,21.5,8.5,'bands'],[18.5,12.5,24,22,10,'grid'],[7,3,18,8,16,'ribs']],
    '50F192':[[1,10.5,11,20.5,20,'grid'],[13,13,22.5,22,18.5,'grid',2]],
    '50F193':[[1,10.5,11,20.5,5,'grid']],
};

function building(k,[x,y,X,Y,h,facade,c=0]) {
    const top=Math.min(h,19.95), wall=facade==='pale' ? 'pale' : facade==='bands' ? 'trim' : facade==='plain' ? 'dark' : 'wall';
    const ring=z=>(c ? [[x+c,y],[X-c,y],[X,y+c],[X,Y-c],[X-c,Y],[x+c,Y],[x,Y-c],[x,y+c]] : [[x,y],[X,y],[X,Y],[x,Y]]).map(p=>[...p,z]);
    k.loft([ring(0),ring(top)],wall,{caps:false});
    k.face(ring(top),[(x+X)/2,(y+Y)/2,0],'roof');
    if (top<19 && h>12) plain(k,[x+(X-x)*.35,y+(Y-y)*.3,top],[x+(X-x)*.6,y+(Y-y)*.6,top+.7],'dark');
    if (facade==='plain') return;
    // Each face runs along u from a to b, on the side that `at` pushes out.
    const faces=[[x+c,X-c,Y<24,(u,z,d)=>[u,Y+d,z]],[x+c,X-c,y>0,(u,z,d)=>[u,y-d,z]],
        [y+c,Y-c,X<24,(u,z,d)=>[X+d,u,z]],[y+c,Y-c,x>0,(u,z,d)=>[x-d,u,z]]];
    faces.forEach(([a,b,open,at],side)=>{
        if (!open) return;
        const patch=(u,z,U,Z,d,ink)=>k.face([at(u,z,d),at(U,z,d),at(U,Z,d),at(u,Z,d)],at((a+b)/2,h/2,-1),ink);
        const low=.6, high=top-(top<19 ? 1 : .5);
        if (facade==='bands' && side>1) {
            for (let i=0;i<3;i++) {
                const z=1+i*2.4;
                patch(a+.4,z,b-.4,z+1.4,.05,'glass');
                patch(a+.2,z+1.4,b-.2,z+2.1,.1,'pale');
            }
        } else if (facade==='grid') {
            const rows=Math.max(2,Math.round((high-low)/3)), columns=Math.max(2,Math.round((b-a)/3.2));
            for (let i=0;i<rows;i++) {
                const z=low+(high-low)*i/rows;
                patch(a+.4,z+.2,b-.4,z+(high-low)/rows*.72,.04,'glass');
            }
            for (let i=1;i<columns;i++) {
                const u=a+(b-a)*i/columns;
                patch(u-.3,low,u+.3,high,.08,i%2 ? 'trim' : 'wall');
            }
        } else if (facade==='ribs' || facade==='pale') {
            const n=Math.max(2,Math.round((b-a)/2.8));
            for (let i=0;i<n;i++) {
                const u=a+(b-a)*(i+.5)/n, w=(b-a)/n*.28;
                patch(u-w,low,u+w,high,.05,'glass');
            }
        }
    });
}

export default {
    name:'Film model tower block',
    placed:62,
    copies:Object.keys(tiles).map(tag=>({cells:{[tag]:[0,0,0]},shape:tag,at:[0,0,0]})),
    look:{wall:52,trim:240,dark:73,roof:58,glass:135,pale:25},
    surface:key=>key==='glass' ? 'plastic' : 'matte',
    build:(k,tag)=>tiles[tag].forEach(b=>building(k,b)),
};
