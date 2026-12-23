// A hospital drip stand: a brown bottle clamped round a white pole, and a line
// that arches over and hangs down. `arm` turns the line against the four feet.
function stand(k,{arm}) {
    k.lathe([[0,1.35],[.8,1.4],[.95,1.6],[.95,2.2],[.55,2.6],[.55,17.2],[0,17.3]],'pole',{sides:4});
    for (let i=0;i<4;i++) k.at([0,0],i*90,()=>
        k.tube([[.5,0,1.85],[2.2,0,1.9],[3.9,0,1.25],[5,0,.3]],[.45,.45,.42,.36],'pole',3));
    k.lathe([[.55,10.9],[1.3,11.1],[1.45,11.5],[1.45,15.9],[1.2,16.35],[.55,16.55]],'bottle',{sides:5});
    k.at([0,0],arm,()=>k.tube([[0,0,16.9],[.5,0,17.55],[1.6,0,17.6],[4.9,0,17.1],[6.2,0,16.7],[6.7,0,15.9],[6.7,0,11],[6.45,0,10.5],[5.9,0,10.6]],.32,'pole',3));
}

const copy=(tag,x,y,yaw,arm)=>({cells:{[tag]:[0,0,0]},yaw,at:[x,y],shape:{arm}});
export default {
    name:'Drip stand',
    placed:80,
    copies:[copy('03F227',13.6,15,0,0),copy('03F228',14,14.6,0,201),copy('03F229',14,14.6,45,-41)],
    look:{pole:232,bottle:114},
    surface:key=>key==='bottle' ? 'glaze' : 'paint',
    build:stand,
};
