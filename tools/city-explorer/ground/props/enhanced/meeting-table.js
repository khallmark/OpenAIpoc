// Long tables made of middles and ends. Every edge of a middle is the same, so
// a run can turn a corner, and square, so no seam shows where two pieces meet. Some middles stand on a pedestal or carry something.
import {board, block, molding, oval, rect} from './table-parts.js';
import {book, coffeeMaker, folder} from './table-wares.js';

const E=11.999, full=rect([-E,-E],[E,E]);
const eight=r=>Array.from({length:8},(_,i)=>{ const a=(i+.5)*Math.PI/4; return [r*Math.cos(a),r*Math.sin(a)]; });

const T=11.25;
const things={
    report:k=>{
        k.at([-4,-1.6,T],-40,()=>folder(k,'blue',4,3));
        book(k,[-4.8,-2.9,T+.4],-48,[8.4,5,.7],'cover');
        // A spray of green pens.
        [[4.4,-5,40],[5.6,-4.2,75],[6.6,-5.6,15]].forEach(([x,y,yaw])=>k.at([x,y,T],yaw,()=>block(k,[-2.6,-.35,0],[2.6,.35,.35],'pen')));
    },
    tray:k=>{
        k.at([3.5,-3.8,T],0,()=>{
            for (const z of [0,1.1]) board(k,[-2.6,-3.4],[2.6,3.4],[z+.35,z+.65],'page',{ease:.1});
            for (const x of [-2.5,2.1]) for (const y of [-3.3,2.9]) block(k,[x,y,0],[x+.4,y+.4,1.7],'post');
        });
        k.at([-2.4,-1,T],12,()=>block(k,[-2,-2.7,0],[2,2.7,.1],'sheet'));
        // Reading glasses.
        k.at([.2,6.8,T+.3],-40,()=>{
            for (const s of [-1,1]) {
                k.tube(Array.from({length:7},(_,i)=>[s*1.15+.8*Math.cos(i*Math.PI/3),0,.1+.45*Math.sin(i*Math.PI/3)]),.13,'frame',3);
                k.tube([[s*1.9,0,.2],[s*1.7,-2.4,-.15]],.12,'frame',3);
            }
            k.tube([[-.4,0,.2],[.4,0,.2]],.12,'frame',3);
        });
    },
    folder:k=>k.at([.3,0,T],-45,()=>{
        folder(k,'blue',4.6,3.4);
        block(k,[-2,-.5,.4],[2,.5,.44],'label');
    }),
    // The machine would reach through the ceiling at its full size.
    coffee:k=>k.at([3.6,2.6,T],0,()=>k.within(([x,y,z])=>[x*1.1,y*1.1,z*.65],()=>coffeeMaker(k))),
};

function meeting(k, {end,base,item}={}) {
    const steps=[[.35,10.2],[0,10.45],[0,T]];
    molding(k,end ? oval(E,16,14) : full,steps,'edge',{top:'top',bottom:'edge',joints:end ? [14] : []});
    if (base) molding(k,eight(6),[[0,0],[0,.9],[1.1,2.1],[1.1,9.2],[.2,10.2]],'post');
    things[item]?.(k);
}

// The council table: a thick felt slab with a lighter line round its edge.
function council(k, {end,base}={}) {
    const steps=[[.5,9],[0,9.35],[0,10.15],[0,10.45],[0,11]];
    const poly=end ? [[-E,-E],[E,-E],[E,-3.5],[5,3.99],[-5,3.99],[-E,-3.5]] : full;
    molding(k,poly,steps,i=>i===2 ? 'line' : 'edge',{top:'top',bottom:'frame',joints:end ? [0] : []});
    if (!end) block(k,[-9,-9,8.4],[9,9,9],'frame');
    if (!base) return;
    // A square column on four rounded feet, with a band where they meet.
    molding(k,rect([-6,-6],[6,6],1.4),[[0,1.2],[.5,4],[1.2,8.4]],'post');
    for (const yaw of [0,90,180,270]) k.at([0,0],yaw,()=>{
        k.loft([[4,0,2.6],[7,0,2.4],[8,0,1.5],[8.3,0,.6]].map(([y,z,h])=>[[-3,y,z],[3,y,z],[3,y,h*.7],[1.9,y,h],[-1.9,y,h],[-3,y,h*.7]]),'toe');
        block(k,[-3.1,4.6,2.7],[3.1,6.35,3.3],'band');
    });
}

const places=(tags,yaw,shape,look)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},yaw,shape,look}));
const white={top:234,edge:31,post:233,blue:100,label:105,cover:91,pen:153,page:230,sheet:221,frame:67,
    machine:160,trim:114,dark:244,steel:237};
const green={top:107,edge:13,line:103,frame:239,post:240,toe:222,band:103};
export const meetingTable={
    name:'Meeting table',
    placed:330,
    copies:[
        ...places('03F115 03F117',0,{base:true},white), ...places('03F118 07F106',0,{},white),
        ...places('03F121',0,{end:true},white), ...places('03F122',-90,{end:true},white),
        ...places('03F120 06F111',180,{end:true},white), ...places('03F119',90,{end:true},white),
        ...places('06F128',0,{item:'report'},white), ...places('06F129',0,{item:'tray'},{...white,frame:65}),
        ...places('06F130 36F87',0,{item:'coffee'},white), ...places('06F131',0,{item:'folder'},white),
    ],
    surface:key=>({steel:'chrome',page:'paper',sheet:'paper',231:'paper',post:'paint',blue:'leather',label:'leather',cover:'leather',edge:'plastic'})[key] ?? 'plastic',
    build:meeting,
};
export const councilTable={
    name:'Council table',
    placed:181,
    copies:[
        ...places('01F164',0,{end:true},green), ...places('01F163',-90,{end:true},green),
        ...places('01F162',180,{end:true},green), ...places('01F165',90,{end:true},green),
        ...places('01F166 01F169',0,{},green), ...places('01F167 01F168',0,{base:true},green),
    ],
    surface:key=>({post:'steel',frame:'steel',toe:'steel',band:'paint'})[key] ?? 'fabric',
    build:council,
};
