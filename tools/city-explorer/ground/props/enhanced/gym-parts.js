// Pieces shared by the gym, casino and shooting range models.
import {turned} from '../machines.js';

export const mirror=draw=>[-1,1].forEach(draw);

// A square-edged block of 12 triangles. k.box rounds its edges, which costs
// five times as much and does not show on parts this small.
export const block=(k,[x,y,z],[X,Y,Z],ink)=>k.prism([[x,y],[X,y],[X,Y],[x,Y]],'z',z,Z,ink);

// A round weight that faces along y toward `s`. Its outer side has a raised rim
// and a hub; the inner side is plain. Small ones leave out the rim.
export function plate(k,[x,y,z],r,t,ink,hub,s=1) {
    const h=t/2, small=r<5;
    const line=small ? [[0,-h],[r,-h],[r,h-.3],[r*.85,h],[r*.32,h],[0,h+.1]]
        : [[0,-h],[r-.3,-h],[r,.3-h],[r,h-.3],[r*.84,h],[r*.76,h-.25],[r*.34,h-.25],[r*.3,h],[0,h]];
    k.within(([a,b,c])=>[x+a,y+s*b,z+c],()=>turned(k,[0,0,0],line,b=>b===line.length-2 ? hub : ink,small ? 5 : 7));
}
