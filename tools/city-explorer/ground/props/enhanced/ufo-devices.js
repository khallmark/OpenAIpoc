// Craft equipment from the model library, standing in the UFOs that carry it.
// The `-fitted` files are light versions from models/source/ufo_devices.py.
import {tall} from '../../shapes.js';
import {row} from './ufo-fittings.js';

// The nose points to +y until a copy turns it.
const toward={'+x':270,'-x':90,'+y':0,'-y':180};
// Along one axis, with the underside `z` map steps above the storey.
const lying=(z,tags,way,rest={})=>({cells:row(way[1],tags),yaw:toward[way],at:way[1]==='x' ? [tags.length*12,12,z] : [12,tags.length*12,z],...rest});
// On its tail through two floors. `axis` is how far the axis is from the underside.
const standing=(axis,low,high,rest={})=>({cells:{[low]:[0,0,0],[high]:[0,0,1]},lean:[90,0],scale:.9,at:[12,12+.9*axis,20],...rest});
// Racks hold tubes and bombs with their axis 10.5 steps up.
const racked=axis=>10.5-axis/tall;

const multi=6.79, stasis=7.36, [light,medium,heavy]=[7.43,8.01,7.52].map(racked);
const wide=(axis,tags)=>axis==='x' ?
    {cells:{...row('x',tags.slice(0,3)),...row('x',tags.slice(3),0,[0,1])},at:[35,23.3,0]} :
    {cells:{...row('y',tags.slice(0,3)),...row('y',tags.slice(3),0,[1,0])},at:[23.3,35,0],yaw:90};

export default [
    // Three sprites of its ring have a version of their own in UFO 7. The maps
    // have no tile behind the column.
    {name:'Teleporter',placed:10,model:'teleporter-fitted',copies:[{optional:['53F215'],swaps:{'57F204':'53F215','57F203':'53F214','57F205':'53F216'},
        cells:{'53F217':[1,1,0],'53F218':[1,0,0],'53F215':[2,0,0],'53F220':[0,1,0],'53F214':[2,1,0],'53F219':[0,2,0],'53F216':[1,2,0],'53F213':[2,2,0]}}]},
    {name:'Dimension shifter',placed:14,model:'dimension-shifter',scale:11.1,copies:[
        wide('x',['57F201','57F199','57F197','57F200','57F198','57F196']),wide('y',['58F206','58F205','58F204','58F203','58F202','58F201'])]},
    {name:'Cloaking field',placed:36,model:'cloaking-field',scale:6.65,copies:[
        ...[['54F228','54F227'],['55F192','55F191'],['56F206','56F205'],['58F237','58F236']].map(tags=>lying(3,tags,'+y',{at:[11.5,24,3]})),
        ...[['54F226','54F229'],['55F190','55F193'],['56F208','56F207'],['58F239','58F238']].map(tags=>lying(3,tags,'-y',{at:[12.5,24,3]}))]},
    {name:'Small disruption shield',placed:12,model:'small-disruption-shield',scale:8.5,copies:[{cells:{'51F191':[0,0,0]}}]},
    {name:'Large disruption shield',placed:28,model:'large-disruption-shield-fitted',copies:[
        wide('x',['55F189','55F187','55F185','55F188','55F186','55F184']),wide('x',['58F235','58F233','58F231','58F234','58F232','58F230']),
        wide('y',['56F204','56F203','56F202','56F201','56F200','56F199']),wide('y',['57F179','57F178','57F177','57F176','57F175','57F174'])]},
    {name:'Light disruptor beam',placed:32,model:'light-disruptor-beam-fitted',copies:[
        lying(light,['51F194','51F193','51F192'],'-x',{optional:['51F194']}),lying(light,['51F200','51F199','51F198'],'+x'),
        lying(light,['51F197','51F196','51F195'],'+y'),
        // A wall ends this one two tiles from its muzzle.
        lying(light,['52F202','52F201'],'-y',{tile:[0,0,0],size:[1,3,1],at:[12,36,light]})]},
    {name:'Medium disruptor beam',placed:12,model:'medium-disruptor-beam-fitted',copies:[
        lying(medium,['54F196','54F195','54F194','54F193'],'-x'),lying(medium,['54F204','54F203','54F202','54F201'],'+x'),
        lying(medium,['54F208','54F207','54F206','54F205'],'-y'),lying(medium,['54F200','54F199','54F198','54F197'],'+y')]},
    {name:'Heavy disruptor beam',placed:43,model:'heavy-disruptor-beam-fitted',loose:{'57F158':1},copies:[
        lying(heavy,['57F161','57F160','57F159','57F158'],'-x',{optional:['57F159','57F158']}),
        lying(heavy,['57F169','57F168','57F167','57F166'],'+x',{swaps:{'58F196':'57F169','58F195':'57F168','58F194':'57F167'}}),
        lying(heavy,['58F200','58F199','58F198','58F197'],'-y'),lying(heavy,['58F192','58F191','58F190','58F189'],'+y')]},
    {name:'Disruptor multi-bomb',placed:129,model:'disruptor-multi-bomb-launcher-fitted',copies:[
        lying(racked(multi),['55F204','55F203','55F202'],'+x',{swaps:{'58F218':'55F204'}}),lying(racked(multi),['55F198','55F197','55F196'],'-x'),
        lying(racked(multi),['55F207','55F206','55F205'],'-y'),lying(racked(multi),['55F201','55F200','55F199'],'+y'),
        standing(multi,'55F195','55F194',{swaps:{'58F215':'55F195'}})]},
    {name:'Stasis bomb',placed:52,model:'stasis-bomb-launcher-fitted',copies:[
        lying(racked(stasis),['56F189','56F188','56F187'],'+x',{optional:['56F187']}),standing(stasis,'56F194','56F193')]},
    {name:'Disruptor bomb',placed:264,model:'disruptor-bomb-launcher-fitted',copies:[
        lying(2,['53F208'],'-x'),lying(2,['53F210'],'+x'),lying(2,['53F209'],'+y'),lying(2,['53F211'],'-y'),
        {cells:{'53F212':[0,0,0]},lean:[90,0],scale:.87,at:[12,12+.87*6.72,8.2]}]},
];
