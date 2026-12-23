// A long plank sideboard with two sliding doors, edged in white. The slum copy
// has lost some planks, and one leans in the open bay. The back is plain wood.
import {board, casing, east, halved, south, stud} from './cabinet-parts.js';

const L=22, D=14.8, H=9.3;

function sideboard(k,shape) {
    const {gap,worn}=shape;
    halved(k,shape,on=>{
        casing(k,[-L,.1,0],[L,D,H-.4],'back','inside',[[-L+.7,.8,L-.7,H-.9,D-1]]);
        // Boards run along the top and up the doors and ends.
        for (let i=0;i<4;i++) board(k,[-L,i*(D+.4)/4,H-.4],[L,(i+1)*(D+.4)/4-.06,H],['plank','pale'][i%2],i ? 'b' : 'bf');
        const door=(a,b,y,lost=[])=>{
            const n=Math.round((b-a)/3.4), w=(b-a)/n;
            for (let i=0;i<n;i++) if (!lost.includes(i)) on(a+i*w,a+(i+1)*w,()=>
                board(k,[a+i*w,y,.85],[a+(i+1)*w-.08,y+.4,H-.95],['front','light'][i%2],'btk'));
        };
        const seam=worn ? 1.2 : gap+11;
        door(gap,seam,D-1,worn ? [1] : []);
        door(seam,L-.8,D-.5,worn ? [3] : []);
        if (worn) {
            on(-L,-14,()=>k.prism([[-19.8,.85],[-18.6,.85],[-16,6.4],[-17,6.7]],'y',D-1.6,D-1.2,'light'));
        } else {
            stud(k,gap+1.8,D-.6,6.1,1,'knob');
            stud(k,L-2.4,D-.1,6.1,1,'knob');
        }
        for (const s of [-1,1]) on(s*L-.2,s*L+.2,()=>{
            for (let i=0;i<4;i++) board(k,[Math.min(s*L,s*(L+.2)),i*D/4+.05,.5],[Math.max(s*L,s*(L+.2)),(i+1)*D/4-.05,H-.5],['plank','pale'][i%2],s<0 ? 'rkfbt' : 'lkfbt');
            for (const y of [0,D-.1]) board(k,[s*L-.4,y,0],[s*L+.4,y+.6,H+.05],'trim','b');
            for (const z of [0,H-.45]) board(k,[s*L-.4,.6,z],[s*L+.4,D,z+.5],'trim','kfb');
        });
        for (const z of [.2,H-.45]) board(k,[-L+.4,D-.1,z],[L-.4,D+.5,z+.5],'trim','lr');
        if (!worn) on(gap-.4,gap+.3,()=>board(k,[gap-.4,D-.6,.7],[gap+.3,D+.3,H-.4],'trim','kbt'));
    });
}

const c=25.6, battered={worn:true,gap:-15}, half=part=>({...battered,part,cut:c-24});
const slum={plank:117,pale:174,front:161,light:91,back:118,inside:77,trim:171,knob:162};
export default {
    name:'Plank sideboard',
    placed:73,
    copies:[
        {cells:{'14F120':[0,0,0],'14F121':[1,0,0]},shape:{gap:-6},...south(c)},
        {cells:{'14F122':[0,1,0],'14F123':[0,0,0]},shape:{gap:-15.5},...east(c)},
        {cells:{'28F177':[0,0,0],'28F178':[1,0,0]},shape:battered,...south(c),look:slum},
        {cells:{'28F176':[0,0,0]},shape:half('l'),...east(c-24),look:slum},{cells:{'28F175':[0,0,0]},shape:half('r'),...east(c),look:slum},
    ],
    look:{plank:169,pale:95,front:169,light:95,back:170,inside:180,trim:230,knob:214},
    surface:(key,ink)=>key==='knob' ? 'glaze' : key==='inside' ? 'matte' : ink===230 ? 'paint' : 'wood',
    build:sideboard,
};
