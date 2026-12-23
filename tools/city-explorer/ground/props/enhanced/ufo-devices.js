// Which library GLB each piece of craft equipment in the UFOs uses, with its size
// and tiles. The map loader for GLBs will turn these plans into prop kinds.
import {row} from './ufo-parts.js';

// The nose points to +y until a copy turns it.
const toward={'+x':270,'-x':90,'+y':0,'-y':180};
const lying=(tags,way,rest={})=>({cells:row(way[1],tags),yaw:toward[way],at:way[1]==='x' ? [tags.length*12,12,0] : [12,tags.length*12,0],...rest});
const standing=(low,high)=>({cells:{[low]:[0,0,0],[high]:[0,0,1]},at:[12,12,0],upright:true,size:[11,11,11],lift:20});
const ringed={'57F204':'53F215','57F203':'53F214','57F205':'53F216'};

// `size` is map units for one unit of the model: across, along the nose and up.
// `middle` is the point of the model that stands at `at`, `lift` how high above
// the floor it goes, all in true lengths. `without` lists parts that the sprites
// lack: they show one tube or bomb of a rack. An `upright` copy stands
// on its tail, with a size and lift of its own.
const device=(name,placed,model,fit,copies,rest={})=>({name,placed,model,...fit,copies,...rest});

// `cut` is where a wall ends a copy: two tiles from its muzzle.
export default [
    device('Teleporter',10,'teleporter',{middle:[0,0,1.02],size:[20.4,20.4,15]},[{at:[36,36,0],swaps:ringed,optional:['53F215'],
        cells:{'53F217':[1,1,0],'53F218':[1,0,0],'53F215':[2,0,0],'53F220':[0,1,0],'53F214':[2,1,0],'53F219':[0,2,0],'53F216':[1,2,0],'53F213':[2,2,0]}}]),
    device('Dimension shifter',14,'dimension-shifter',{middle:[.06,0,0],size:[13,11.2,11.1]},[
        {cells:{...row('x',['57F201','57F199','57F197']),...row('x',['57F200','57F198','57F196'],0,[0,1])},at:[33.5,23,0]},
        {cells:{...row('y',['58F206','58F205','58F204']),...row('y',['58F203','58F202','58F201'],0,[1,0])},at:[24,38,0],yaw:90}]),
    device('Cloaking field',36,'cloaking-field',{middle:[.07,0,0],size:[6.5,7.4,8.4],lift:3},[
        ...[['54F228','54F227'],['55F192','55F191'],['56F206','56F205'],['58F237','58F236']].map(tags=>lying(tags,'+y')),
        ...[['54F226','54F229'],['55F190','55F193'],['56F208','56F207'],['58F239','58F238']].map(tags=>lying(tags,'-y'))]),
    device('Small disruption shield',12,'small-disruption-shield',{size:[8.5,8.5,8.6]},[{cells:{'51F191':[0,0,0]}}]),
    device('Large disruption shield',28,'large-disruption-shield',{size:[11.6,11.5,11.4]},[
        ...[['55F189','55F187','55F185','55F188','55F186','55F184'],['58F235','58F233','58F231','58F234','58F232','58F230']].map(t=>
            ({cells:{...row('x',t.slice(0,3)),...row('x',t.slice(3),0,[0,1])},at:[35,23.3,0]})),
        ...[['56F204','56F203','56F202','56F201','56F200','56F199'],['57F179','57F178','57F177','57F176','57F175','57F174']].map(t=>
            ({cells:{...row('y',t.slice(0,3)),...row('y',t.slice(3),0,[1,0])},at:[23.3,35,0],yaw:90}))]),
    device('Light disruptor beam',32,'light-disruptor-beam',{middle:[-.55,0,-.72],size:[13.6,24,13.6],lift:10.5,without:['tube_l','yoke']},[
        lying(['51F194','51F193','51F192'],'-x',{optional:['51F194']}),lying(['51F200','51F199','51F198'],'+x'),lying(['51F197','51F196','51F195'],'+y'),
        lying(['52F202','52F201'],'-y',{cut:2})]),
    device('Medium disruptor beam',12,'medium-disruptor-beam',{middle:[-.5,0,-.7],size:[12,21.7,12],lift:10.5,without:['tube_l','yoke']},[
        lying(['54F196','54F195','54F194','54F193'],'-x'),lying(['54F204','54F203','54F202','54F201'],'+x'),
        lying(['54F208','54F207','54F206','54F205'],'-y'),lying(['54F200','54F199','54F198','54F197'],'+y')]),
    device('Heavy disruptor beam',43,'heavy-disruptor-beam',{middle:[.68,0,-.7],size:[12.4,16.3,12.4],lift:10.5,without:['frame','tube_2','tube_3','tube_4']},[
        lying(['57F161','57F160','57F159','57F158'],'-x',{optional:['57F159','57F158']}),
        lying(['57F169','57F168','57F167','57F166'],'+x',{swaps:{'58F196':'57F169','58F195':'57F168','58F194':'57F167'}}),
        lying(['58F200','58F199','58F198','58F197'],'-y'),lying(['58F192','58F191','58F190','58F189'],'+y')],{loose:{'57F158':1}}),
    device('Disruptor multi-bomb',129,'disruptor-multi-bomb-launcher',{middle:[0,0,-.74],size:[12,12.2,12],lift:10.5,without:['bomb_2','bomb_3','rack']},[
        lying(['55F204','55F203','55F202'],'+x',{swaps:{'58F218':'55F204'}}),lying(['55F198','55F197','55F196'],'-x'),
        lying(['55F207','55F206','55F205'],'-y'),lying(['55F201','55F200','55F199'],'+y'),
        {...standing('55F195','55F194'),swaps:{'58F215':'55F195'}}]),
    device('Stasis bomb',52,'stasis-bomb-launcher',{middle:[0,-.029,-.74],size:[12,12.2,12],lift:10.5,without:['bomb_2','bomb_3','rack']},[lying(['56F189','56F188','56F187'],'+x',{optional:['56F187']}),standing('56F194','56F193')]),
    device('Disruptor bomb',264,'disruptor-bomb-launcher',{middle:[0,0,-.86],size:[4.6,5.2,4.6],lift:4.4,without:['frame']},[
        lying(['53F208'],'-x'),lying(['53F210'],'+x'),lying(['53F209'],'+y'),lying(['53F211'],'-y'),
        {cells:{'53F212':[0,0,0]},at:[12,12,0],upright:true,size:[4.4,4.5,4.4],lift:6.4}]),
];
