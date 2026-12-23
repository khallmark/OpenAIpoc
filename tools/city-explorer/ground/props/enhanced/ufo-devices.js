// Craft equipment from the model library, standing in the UFOs that carry it:
// disruptor beams, bombs, shield generators, cloaks, shifters and teleporters.
import {tall} from '../../shapes.js';
import {library} from './library.js';
import {row} from './ufo-parts.js';
import teleporterData from './library/teleporter.js';
import shifterData from './library/dimension-shifter.js';
import cloakData from './library/cloaking-field.js';
import smallShieldData from './library/small-disruption-shield.js';
import largeShieldData from './library/large-disruption-shield.js';
import lightBeamData from './library/light-disruptor-beam.js';
import mediumBeamData from './library/medium-disruptor-beam.js';
import heavyBeamData from './library/heavy-disruptor-beam.js';
import multiBombData from './library/disruptor-multi-bomb-launcher.js';
import stasisBombData from './library/stasis-bomb-launcher.js';
import disruptorBombData from './library/disruptor-bomb-launcher.js';

// Draw a model about its own `middle`, stretched by `size` across, along the
// nose and up. Heights here are true lengths. `upright` stands it on its tail.
function fit(k,model,{middle:[a,b,c]=[0,0,0],size:[p,q,r],lift=0,upright=false}) {
    k.within(([x,y,z])=>{
        const [u,v,w]=[(x-a)*p,(y-b)*q,(z*tall-c)*r];
        return upright ? [u,-w,lift+v/tall] : [u,v,lift+w/tall];
    },()=>model.draw(k));
}
// Leave out the faces with an ink, or that lie outside a limit.
const without=(k,test)=>({...k,face:(points,inside,ink,both)=>test(points,ink) || k.face(points,inside,ink,both)});

const device=(name,placed,model,build,copies,look={},rest={})=>
    ({name,placed,copies,...rest,look:{...model.look,...look},surface:model.surface,build});

// The nose points to +y until a copy turns it.
const toward={'+x':270,'-x':90,'+y':0,'-y':180};
const lying=(tags,way,rest={})=>({cells:row(way[1],tags),yaw:toward[way],at:way[1]==='x' ? [tags.length*12,12,0] : [12,tags.length*12,0],...rest});

const beam=(data,middle,length,girth)=>[library(data),(k,shape)=>{
    const model=library(data), limit=shape?.short ? 11.98 : Infinity;
    // A wall cuts one UFO 2 beam off two tiles from its muzzle.
    k.within(([x,y,z])=>[x,Math.max(-limit,y)+(shape?.short ? -12 : 0),z],()=>
        fit(without(k,points=>points.every(p=>p[1]<=-limit)),model,{middle,size:[girth,length,girth],lift:10.5}));
}];
const [light,drawLight]=beam(lightBeamData,[-.55,0,-.72],24,13.6);
const [medium,drawMedium]=beam(mediumBeamData,[-.5,0,-.7],21.7,12);
const [heavy,drawHeavy]=beam(heavyBeamData,[.68,0,-.7],16.3,12.4);

const multi=library(multiBombData), stasis=library(stasisBombData), disruptor=library(disruptorBombData);
const bomb=(model,along=0)=>(k,{upright})=>fit(k,model,{middle:[0,along,-.74],size:upright ? [11,11,11] : [12,12.2,12],lift:upright ? 20 : 10.5,upright});
const standing=(low,high)=>({cells:{[low]:[0,0,0],[high]:[0,0,1]},at:[12,12,0],shape:{upright:true}});
const lay={shape:{upright:false}};
export const multiBomb={look:multi.look,surface:multi.surface,
    draw:(k,length,girth)=>fit(k,multi,{middle:[0,0,-.74],size:[girth,length,girth]})};

const teleporter=library(teleporterData), shifter=library(shifterData), cloak=library(cloakData);
const smallShield=library(smallShieldData), largeShield=library(largeShieldData);

// The UFO's teleporter rests on its ring, so its feet are left out. The maps have
// no tile behind its pillar. The ring stops there, with a cap on each end.
const RING=1.02, ground=(RING+.005)/tall, wide=20.4, edge=-11.98/wide;
// Where the line from a to b crosses the edge of the missing tile on one axis.
const meet=(a,b,axis)=>a.map((v,n)=>v+(edge-a[axis])/(b[axis]-a[axis])*(b[n]-v));
function drawTeleporter(k) {
    const ends=[[],[]], hollow={...k,face:(points,inside,ink,both)=>{
        const p=points.map(([x,y,z])=>[x,y,Math.max(ground,z)]);
        for (const i of [0,1]) {
            const j=1-i, line=p.flatMap((a,m)=>a[i]<edge!==p[(m+1)%3][i]<edge ? [meet(a,p[(m+1)%3],i)] : []);
            if (line.some(q=>q[j]<edge)) ends[i].push(line.map((q,m)=>q[j]<edge ? q : meet(q,line[1-m],j)));
        }
        if (p.some(q=>q[2]>ground)) k.face(p,inside,ink,both);
    }};
    fit(k,{draw() {
        teleporter.draw(hollow);
        ends.forEach((cuts,i)=>{
            const top=Math.max(...cuts.flat().filter(q=>q[1-i]>edge-1e-6).map(q=>q[2]));
            cuts.push([[edge,edge,ground],[edge,edge,top]]);
            const all=cuts.flat(), mid=[0,1,2].map(n=>all.reduce((sum,q)=>sum+q[n],0)/all.length);
            for (const [a,b] of cuts) k.face([mid,a,b],mid.map((v,n)=>n===i ? v+1 : v),'dark/0');
        });
    }},{middle:[0,0,RING],size:[wide,wide,15]});
}
const ringed={'57F204':'53F215','57F203':'53F214','57F205':'53F216'};

export default [
    device('Teleporter',10,teleporter,drawTeleporter,[{at:[36,36,0],swaps:ringed,optional:['53F215'],
        cells:{'53F217':[1,1,0],'53F218':[1,0,0],'53F215':[2,0,0],'53F220':[0,1,0],'53F214':[2,1,0],'53F219':[0,2,0],'53F216':[1,2,0],'53F213':[2,2,0]}}],{},{trim:.05}),
    device('Dimension shifter',14,shifter,k=>fit(k,shifter,{middle:[.06,0,0],size:[13,11.2,11.1]}),[
        {cells:{...row('x',['57F201','57F199','57F197']),...row('x',['57F200','57F198','57F196'],0,[0,1])},at:[33.5,23,0]},
        {cells:{...row('y',['58F206','58F205','58F204']),...row('y',['58F203','58F202','58F201'],0,[1,0])},at:[24,38,0],yaw:90}]),
    device('Cloaking field',36,cloak,k=>fit(k,cloak,{middle:[.07,0,0],size:[6.5,7.4,8.4],lift:3}),[
        ...[['54F228','54F227'],['55F192','55F191'],['56F206','56F205'],['58F237','58F236']].map(tags=>lying(tags,'+y')),
        ...[['54F226','54F229'],['55F190','55F193'],['56F208','56F207'],['58F239','58F238']].map(tags=>lying(tags,'-y'))],{'grey.hide/0':148}),
    device('Small disruption shield',12,smallShield,k=>fit(k,smallShield,{size:[8.5,8.5,8.6]}),[{cells:{'51F191':[0,0,0]}}],{'jade.paint/0':225}),
    device('Large disruption shield',28,largeShield,k=>fit(k,largeShield,{size:[11.6,11.5,11.4]}),[
        ...[['55F189','55F187','55F185','55F188','55F186','55F184'],['58F235','58F233','58F231','58F234','58F232','58F230']].map(t=>
            ({cells:{...row('x',t.slice(0,3)),...row('x',t.slice(3),0,[0,1])},at:[35,23.3,0]})),
        ...[['56F204','56F203','56F202','56F201','56F200','56F199'],['57F179','57F178','57F177','57F176','57F175','57F174']].map(t=>
            ({cells:{...row('y',t.slice(0,3)),...row('y',t.slice(3),0,[1,0])},at:[23.3,35,0],yaw:90}))],{'jade.paint/0':226}),
    device('Light disruptor beam',32,light,drawLight,[
        lying(['51F194','51F193','51F192'],'-x',{optional:['51F194']}),lying(['51F200','51F199','51F198'],'+x'),lying(['51F197','51F196','51F195'],'+y'),
        lying(['52F202','52F201'],'-y',{shape:{short:true}})]),
    device('Medium disruptor beam',12,medium,drawMedium,[
        lying(['54F196','54F195','54F194','54F193'],'-x'),lying(['54F204','54F203','54F202','54F201'],'+x'),
        lying(['54F208','54F207','54F206','54F205'],'-y'),lying(['54F200','54F199','54F198','54F197'],'+y')]),
    device('Heavy disruptor beam',43,heavy,drawHeavy,[
        lying(['57F161','57F160','57F159','57F158'],'-x',{optional:['57F159','57F158']}),
        lying(['57F169','57F168','57F167','57F166'],'+x',{swaps:{'58F196':'57F169','58F195':'57F168','58F194':'57F167'}}),
        lying(['58F200','58F199','58F198','58F197'],'-y'),lying(['58F192','58F191','58F190','58F189'],'+y')],{},{loose:{'57F158':1}}),
    device('Disruptor multi-bomb',129,multi,bomb(multi),[
        lying(['55F204','55F203','55F202'],'+x',{...lay,swaps:{'58F218':'55F204'}}),lying(['55F198','55F197','55F196'],'-x',lay),
        lying(['55F207','55F206','55F205'],'-y',lay),lying(['55F201','55F200','55F199'],'+y',lay),
        {...standing('55F195','55F194'),swaps:{'58F215':'55F195'}}]),
    device('Stasis bomb',52,stasis,bomb(stasis,-.029),[lying(['56F189','56F188','56F187'],'+x',{...lay,optional:['56F187']}),standing('56F194','56F193')]),
    device('Disruptor bomb',264,disruptor,(k,{upright})=>fit(without(k,(_,ink)=>ink.startsWith('frame')),disruptor,
        {middle:[0,0,-.86],size:upright ? [4.4,4.5,4.4] : [4.6,5.2,4.6],lift:upright ? 6.4 : 4.4,upright}),[
        lying(['53F208'],'-x',lay),lying(['53F210'],'+x',lay),lying(['53F209'],'+y',lay),lying(['53F211'],'-y',lay),
        {cells:{'53F212':[0,0,0]},at:[12,12,0],shape:{upright:true}}]),
];
