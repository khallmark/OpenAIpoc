// A slot machine in a wooden case, with three big buttons and a lever on the
// player's right. One facing has a white door below, the other a dark grille.
import {above, flat, frame, on, over, picture, quad, right, slope} from '../machines.js';
import {block} from './gym-parts.js';

function machine(k,door='white') {
    const W=7.5;
    k.prism([[-6.8,0],[5,0],[5,17.2],[4.4,17.7],[-6.4,17.7],[-6.8,17.2]],'x',-W,W,'case');
    k.face([[-W,-6.4,17.72],[W,-6.4,17.72],[W,4.4,17.72],[-W,4.4,17.72]],[0,0,0],'roof');
    block(k,[-W,4.9,0],[W,6.2,5.6],'trim');
    k.prism([[4.8,5.5],[6.2,5.5],[8,6.3],[8,7.9],[5.4,10],[4.8,10]],'x',-W-.25,W+.25,'console');
    slope(k,[6.2,.15],[6.2,5.4],n=>{
        frame(k,W-.5,n-.25,.5,.8,.35,'trim');
        quad(k,1.3-W,1-n,W-1.3,n-1,door==='white' ? 'door' : 'grille',.1);
        if (door==='white') quad(k,-4.4,1.7-n,4.4,n-1.7,'inset',.16);
        else for (let i=0;i<5;i++) quad(k,-5.2,1.6-n+i*1.25,5.2,2.1-n+i*1.25,'slat',.2);
    });
    slope(k,[8,7.9],[5.4,10],()=>{
        for (const x of [-4.4,0,4.4]) {
            flat(k,[[-1.7,-1.5],[1.7,-1.5],[1.7,1.5],[-1.7,1.5]].map(([a,b])=>[x+a,b]),'bezel',.06);
            k.lathe([[1.25,0],[1.15,.32],[0,.42]],'button',{at:[x,0],sides:3});
        }
    });
    slope(k,[5,10.1],[5,17.1],n=>{
        frame(k,W-.1,n-.1,.5,1.1,.7,'trim');
        k.moving({kind:'screen'},()=>picture(k,6.3,n-1.1,['bbwbbb','bwwbyb','bdbbwb','dbybbd'],{b:'screen',w:'bright',y:158,d:'dim'},.2));
    });
    // The lever runs in a dark panel.
    on(k,[W,0,0],right,above,()=>quad(k,-4.2,3,6,26.5,'panel',.08));
    block(k,[W,-1,6.3],[W+.7,1.6,8.2],'arm');
    k.tube([[W+1,.3,7.2],[W+1.15,.5,13]],.38,'arm',3);
    k.lathe([[.5,12.6],[1.15,13.3],[.8,14.05],[0,14.25]],'knob',{at:[W+1.15,.5],sides:4});
}

const look={case:166,roof:166,trim:114,console:233,door:230,inset:232,grille:243,slat:239,bezel:234,button:114,screen:99,bright:230,dim:36,panel:78,arm:104,knob:216};
const surface=key=>({case:'wood',roof:'wood',trim:'wood',arm:'chrome',slat:'steel',grille:'matte',panel:'matte'})[key] ?? 'plastic';
const left=tag=>({cells:{[tag]:[0,0,0]},at:[13.9,14.7]}), rightward=tag=>({cells:{[tag]:[0,0,0]},at:[15.2,15.8],yaw:270,shape:'grille',look:{button:216,console:236}});

export default {
    name:'Slot machine',
    placed:69,
    copies:[left('08F190'),left('10F210'),left('28F164'),{...left('35F188'),look:{case:88,roof:88,inset:120}},
        rightward('05F149'),rightward('08F191'),rightward('28F165'),
        {...rightward('35F189'),look:{case:88,roof:88,console:105,bezel:106,button:216,screen:41,bright:235,dim:52}}],
    look,surface,
    build:machine,
};
