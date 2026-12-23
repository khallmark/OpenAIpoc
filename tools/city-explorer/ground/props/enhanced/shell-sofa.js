// Upholstered seats in a blue shell, as an armchair or a two-tile sofa. Every
// sprite, from both sides, shows one arm and one open end, so the model has the
// same. The sofa's middle cushion crosses the joint between its two sections.
import {leaned, slab} from './sofa-parts.js';

const rake=-.26;
const seat=[[-5.4,2.5],[7.3,2.5],[8,3.1],[8,4.1],[7,4.7],[-5.4,4.7]], base=[[-6.4,.8],[7.3,.8],[7.3,2.9],[-6.4,2.9]];
const back=leaned([[-6.4,3.2],[-3.1,3.2],[-3.1,9.2],[-4.1,10.1],[-5.6,10.1],[-6.4,9.6]],rake,4.5), shell=leaned([[-7.5,2.6],[-6,2.6],[-6,10.6],[-7.2,10.6],[-7.5,10.3]],rake,4.5);

// `side` is the way the section's end points. A section starts at a joint; the
// armchair starts at its open end.
function sofa(k,shape='chair left') {
    const [part,way]=shape.split(' '), s=way==='left' ? -1 : 1, chair=part==='chair', arm=part!=='open';
    const length=chair ? 17.6 : 18, x=u=>s*(u-(chair ? length/2 : 12)), room=arm ? length-3.7 : length;
    const run=(outline,u,U,ink,ends,ease)=>slab(k,outline,s>0 ? [x(u),x(U)] : [x(U),x(u)],ink,{closed:s>0 ? ends : [...ends].reverse(),ease});
    run(base,chair ? .3 : 0,length-.3,'shell',[chair,true],0);
    run(shell,0,length,'shell',[chair,true],0);
    const seams=chair ? [.5,room] : [0,5.6,room-(arm ? 0 : .5)];
    for (let i=1;i<seams.length;i++) {
        const ends=[chair || i>1,true];
        run(seat,seams[i-1],seams[i],'cloth',ends,.55);
        run(back,seams[i-1],seams[i]+(arm && i===seams.length-1 ? 3.2 : 0),'cloth',ends,.75);
    }
    if (arm) {
        run([[-5.5,2.6],[7.2,2.6],[7.2,6.1],[6.1,6.9],[-5.5,6.9]],room,length,'cloth',[true,true],1);
        run([[7,2.8],[7.7,2.8],[7.7,5.9],[7,6]],room+.8,length-.8,'shell',[true,true],0);
    }
    if (!arm || chair) {
        // The open end: a blue side with a short raised corner, and blue edging up the back.
        const u=chair ? 0 : length-.5, plate=outline=>run(outline,u,u+.5,'shell',[true,true],0);
        plate([[-6.4,.9],[7.7,.9],[7.7,3.3],[-6.4,3.3]]);
        plate([[4.6,3.3],[8.1,3.3],[8.1,4.7],[7.7,4.9],[5.2,4.9]]);
        plate(leaned([[-7.3,3.3],[-5.6,3.3],[-5.6,10.3],[-7.3,10.3]],rake,4.5));
    }
    for (const u of chair ? [1.6,length-1.6] : [length-1.6]) for (const y of [-5.2,6.2])
        k.prism([[y-.45,0],[y+.45,0],[y+.45,.9],[y-.45,.9]],'x',x(u)-.45,x(u)+.45,'leg');
}

const one=(tag,shape,yaw,at,look)=>({cells:{[tag]:[0,0,0]},shape,yaw,at,...(look && {look})});
const grey={cloth:222,shell:101,leg:179};
export default {
    name:'Shell sofa',
    placed:73,
    copies:[
        one('14F50','chair left',0,[13,11.5]),one('14F51','chair right',270,[11,13.5]),one('15F117','chair left',0,[13.5,15]),one('15F118','chair right',270,[14.5,15]),one('50F113','chair right',270,[11,13.5],grey),
        one('14F48','arm left',0,[12,12.5]),one('14F49','open right',0,[12,12.5]),one('14F39','arm right',270,[12,12]),one('14F38','open left',270,[12,12]),
        one('50F104','arm left',0,[12,12.5],grey),one('50F105','open right',0,[12,12.5],grey),one('50F103','arm right',270,[12,12],grey),
        one('05F142','arm left',0,[12,14.5],grey),one('05F143','open right',0,[12,14.5],grey),one('05F133','arm right',270,[12,12],grey),one('05F132','open left',270,[12,12],grey),
    ],
    look:{cloth:19,shell:101,leg:179},
    surface:key=>key==='leg' ? 'wood' : 'fabric',
    build:sofa,
};
