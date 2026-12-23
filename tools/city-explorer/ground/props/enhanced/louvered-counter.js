// The port's one reception counter: a wide top over a front of tilted slats, and
// a body that leans in toward the top at the back.
import {east} from './cabinet-parts.js';

const L=23.7;

function counter(k) {
    k.prism([[2,0],[11.4,0],[11.4,11.4],[8.6,11.4]],'x',-L+.8,L-.8,(b,j)=>j===3 ? 'back' : 'dark');
    for (const s of [-1,1]) k.prism([[1.6,0],[13.6,0],[13.6,11.4],[8.4,11.4]],'x',Math.min(s*L,s*(L-.8)),Math.max(s*L,s*(L-.8)),'end');
    for (let i=0;i<5;i++) {
        const z=.1+i*2.3;
        k.prism([[11.3,z+1],[11.3,z+1.35],[13.7,z+.35],[13.7,z]],'x',-L+.8,L-.8,'slat');
    }
    k.box([-L,0,11.4],[L,14.2,12.3],'top',.15);
    k.box([-L,14.1,11.3],[L,14.8,12.45],'nose',.12);
    for (const y of [.5,11.9]) k.box([-L+.2,y,12.25],[L-.2,y+1.1,12.42],'strip');
}

export default {
    name:'Louvered counter',
    placed:1,
    copies:[{cells:{'08F133':[0,1,0],'08F134':[0,0,0]},...east(24,8.6)}],
    look:{dark:244,back:105,end:100,slat:101,top:105,nose:100,strip:199},
    surface:key=>key==='dark' ? 'matte' : 'paint',
    build:counter,
};
