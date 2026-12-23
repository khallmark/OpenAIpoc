// The Church of Sirius' square altar. A gilt feather in high relief covers each
// face, and curled horns rise at two corners. One altar holds a red bowl, the
// other a red pyramid.
const half=6.3, high=11.2;

function altar(k) {
    k.box([-half-.7,-half-.7,0],[half+.7,half+.7,.8],'dark',.2);
    k.box([-half+.5,-half+.5,.8],[half-.5,half-.5,high-.6],'dark');
    k.box([-half-.1,-half-.1,high-.7],[half+.1,half+.1,high],'gilt',.25);
    for (let turn=0;turn<4;turn++) k.at([0,0],turn*90,()=>{
        // Barbs hang from the feather's spine, each row over the next.
        for (let row=0;row<6;row++) for (const side of [-1,1]) {
            const y=half-.5, z=high-.7-row*1.36, root=[0,y+.75,z], low=[0,y+.6,z-2.2], rib=[side*2.7,y+1,z-1.35], tip=[side*(half-.75),y+.12,z-2.9];
            k.face([root,rib,tip],[0,0,z-2],'gilt');
            k.face([low,rib,tip],[0,0,z-2],'bronze');
            k.face([root,low,rib],[0,0,z-2],'gilt');
        }
        k.at([half-.1,half-.1],45,()=>{
            k.tube([[0,0,.8],[0,0,high]],.55,'dark',4);
            if (turn%2===0) return;
            k.tube([[-.4,0,high-.1],[1.1,0,high+1.2],[2,0,high+3],[1.6,0,high+5],[.2,0,high+6.1],[-1.2,0,high+5.9]],[.65,.6,.55,.45,.35,.08],'horn',5);
            k.tube([[.2,0,high-.4],[1.8,0,high+.1],[2.4,0,high+1.3]],[.4,.3,.05],'horn',4);
        });
    });
}

function brazier(k,top) {
    altar(k);
    if (top==='pyramid') k.loft([[4.9,high],[4.9,high+.35],[.04,17.85]].map(([r,z])=>[[r,r,z],[-r,r,z],[-r,-r,z],[r,-r,z]]),'red');
    else k.lathe([[2.8,high],[1.7,high+.4],[1.8,high+.7],[4,high+1.4],[6,high+2.7],[7.1,high+4.3],[7.4,high+5.4],[7,high+5.5],[6.1,high+4.3],[3.8,high+2.9],[0,high+2.4]],'red',{sides:11});
}

export default {
    name:'Temple brazier',
    placed:100,
    copies:[
        {cells:{'36F109':[0,0,0]},shape:'bowl',at:[12,12]},
        {cells:{'36F110':[0,0,0]},shape:'pyramid',at:[12,12]},
    ],
    look:{dark:78,gilt:161,bronze:162,horn:86,red:164},
    surface:key=>key==='gilt' || key==='bronze' ? 'gold' : key==='red' ? 'glaze' : key==='horn' ? 'steel' : 'matte',
    build:brazier,
};
