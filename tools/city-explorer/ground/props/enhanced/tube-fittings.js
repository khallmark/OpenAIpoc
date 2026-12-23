// Two things on the walls of the People Tubes stations: security cameras and the
// cue racks beside the pool tables. The cameras' backs and brackets are guesses.
const T=1.633;

// The camera looks along +y and down. Its arm reaches back to the wall, on the
// side given by `arm`.
function camera(k,{arm,length=1}) {
    const a=11*Math.PI/180, c=Math.cos(a), s=Math.sin(a);
    k.within(([x,y,z])=>[x,c*y*length+s*z,4+(c*z-s*y*length)/T],()=>{
        const shell=(y,w,h)=>[[-w,-h],[w,-h],[w+.3,-h+.6],[w+.3,h-.7],[w-.5,h],[.5-w,h],[-w-.3,h-.7],[-w-.3,-h+.6]].map(([x,z])=>[x,y,z]);
        k.loft([shell(0,2.2,1.6),shell(.5,2.6,1.9),shell(10,2.6,1.9)],'body');
        // A sun shield over the top, open along both sides.
        k.box([-3.3,-.6,2.1],[3.3,11,2.5],'hood',.15);
        for (const e of [-1,1]) k.box([Math.min(e*3,e*3.35),-.4,.9],[Math.max(e*3,e*3.35),10.6,2.2],'edge');
        k.loft([shell(10,2.3,1.6),shell(11,2.1,1.4),shell(14.6,1.7,1)],'nose');
        k.within(([x,y,z])=>[x,14.6+z,y],()=>k.lathe([[1,-.1],[1,.25],[.75,.3],[0,.12]],i=>i<2 ? 'edge' : 'lens',{sides:6}));
        k.lathe([[.55,2.5],[.55,3.1],[0,3.2]],'knob',{at:[0,2],sides:4});
    });
    k.tube([[0,4,2.4],[arm*1.6,3.4,1.7],[arm*3,1.6,1.3],[arm*3,.5,1.3]],.55,'body',5);
    k.within(([x,y,z])=>[arm*3+x,z,1.3+y/T],()=>k.lathe([[0,0],[1.5,0],[1.5,.5],[1,.9],[0,.9]],'knob',{sides:5}));
}

// Six cues of different lengths stand in a notched rail over a slotted foot.
function cueRack(k) {
    const w=7.6;
    k.box([-w,-1.7,0],[w,1.7,.9],'rail',.2);
    k.box([-w,-1.7,7.6],[w,1.2,8.7],'rail',.2);
    for (const s of [-1,1]) k.box([s*(w-.5)-.45,-.5,.7],[s*(w-.5)+.45,.5,8],'rail');
    k.box([1-w,-1.65,.9],[w-1,-1.35,7.6],'board');
    [11.9,15.2,12.8,14.4,13.6,12.4].forEach((z,i)=>{
        const x=-5.5+i*2.2;
        k.lathe([[.5,.9],[.46,5.2],[.42,5.4],[.24,z-.4],[.22,z],[0,z]],band=>['butt','ring','cue','tip','tip'][band],{at:[x,.2],sides:3});
    });
}

export default [
    {
        name:'Wall security camera',
        placed:9,
        copies:[
            {cells:{'35F138':[0,0,0]},at:[3,12.2,0],yaw:-76,shape:{arm:1}},
            {cells:{'35F139':[0,0,0]},at:[7.6,3,0],yaw:4,shape:{arm:1}},
            {cells:{'35F140':[0,0,0]},at:[5.4,5.4,0],yaw:-45,shape:{arm:1,length:.72}},
        ],
        look:{body:200,hood:199,edge:99,nose:233,lens:244,knob:249},
        surface:key=>({nose:'glaze',lens:'glass',knob:'gold'})[key] ?? 'paint',
        build:camera,
    },
    {
        name:'Pool cue rack',
        placed:12,
        copies:[{cells:{'35F179':[0,0,0]},at:[11.7,5.6]},{cells:{'35F180':[0,0,0]},at:[5.6,11.7],yaw:-90}],
        look:{rail:233,board:126,butt:128,ring:230,cue:120,tip:102},
        surface:key=>key==='board' ? 'fabric' : key==='rail' ? 'paint' : key==='ring' ? 'glaze' : 'wood',
        build:cueRack,
    },
];
