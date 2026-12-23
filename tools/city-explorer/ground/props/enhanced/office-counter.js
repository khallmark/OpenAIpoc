// Leather-topped counter sections: straight runs along either side of a tile and
// the corners that join them. The ends lie on the tile border and meet the next piece.
import {molding} from './table-parts.js';
import {deskFan, letterRack, pictureFrame, printer, telephone} from './table-wares.js';

const E=11.999, D=3;
// Each run hugs one side of its tile. A corner is two runs; its outline starts
// at the notch.
const outlines={
    north:[[[-E,-E],[E,-E],[E,D],[-E,D]],[1,3]],
    south:[[[-E,-D],[E,-D],[E,E],[-E,E]],[1,3]],
    west:[[[-E,-E],[D,-E],[D,E],[-E,E]],[0,2]],
    east:[[[-D,-E],[E,-E],[E,E],[-D,E]],[0,2]],
    'south-east':[[[-D,-D],[-D,-E],[E,-E],[E,E],[-E,E],[-E,-D]],[1,4]],
    'north-west':[[[D,D],[D,E],[-E,E],[-E,-E],[E,-E],[E,D]],[1,4]],
    'south-west':[[[D,-D],[E,-D],[E,E],[-E,E],[-E,-E],[D,-E]],[1,4]],
    'north-east':[[[-D,D],[-E,D],[-E,-E],[E,-E],[E,E],[-D,E]],[1,4]],
};
const T=6;
const things={
    // The sprite's fan has a longer neck and a larger head than the one on the desks.
    fan:([x,y],yaw)=>k=>k.at([x,y,T],yaw,()=>k.within(([x,y,z])=>[x*1.4,y*1.4,z>.65 ? 2.4+z*1.4 : z],()=>deskFan(k))),
    phone:([x,y],yaw)=>k=>k.at([x,y,T],yaw,()=>k.within(([x,y,z])=>[x*1.3,y*1.3,z*1.35],()=>telephone(k))),
    phoneAndPicture:()=>k=>{
        k.at([2.6,2.6,T],-10,()=>k.within(([x,y,z])=>[x*1.2,y*1.2,z*1.3],()=>telephone(k)));
        k.at([-4,-7.6,T],-30,()=>pictureFrame(k));
    },
    printer:([x,y],yaw)=>k=>k.at([x,y,T],yaw,()=>k.within(([x,y,z])=>[x*1.12,y*1.22,z*1.05],()=>printer(k))),
    letters:([x,y],yaw)=>k=>k.at([x,y,T],yaw,()=>letterRack(k)),
};

function counter(k, {run,item,at=[0,0],yaw=0}) {
    const [poly,joints]=outlines[run];
    molding(k,poly,[[1.2,0],[1.2,1.25]],'plinth',{joints});
    molding(k,poly,[[.25,1.25],[.25,3.5],[0,3.55],[0,4.05],[.3,4.15],[.3,4.7],[0,4.8],[0,5.4],[.12,5.5],[.12,5.8],[.4,T]],
        i=>['base','steel','steel','steel','gap','steel','steel','steel','lip','lip'][i],{joints,top:'top',bottom:'plinth'});
    if (item) things[item](at,yaw)(k);
}

const look={top:90,lip:91,steel:236,gap:39,base:89,plinth:243,phone:236,dial:230,handset:221,frame:169,picture:133,
    case:232,dark:241,page:230,tray:240,blotter:171,rack:105,card:227};
const place=(tags,shape,more)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},shape,look:{...look,...more}}));
export default {
    name:'Office counter',
    placed:239,
    copies:[
        ...place('06F55 36F37',{run:'north'}), ...place('06F57',{run:'south'}), ...place('06F56',{run:'west'}), ...place('06F58',{run:'east'}),
        ...place('06F59',{run:'south-east'}), ...place('06F61 36F39',{run:'north-west'}),
        ...place('06F60',{run:'south-west'}), ...place('06F62 36F40',{run:'north-east'}),
        ...place('06F116 36F75',{run:'north',item:'fan',at:[-3.2,-5.2],yaw:-50}),
        ...place('06F118',{run:'south',item:'fan',at:[5.5,5.5],yaw:-95}),
        ...place('06F117',{run:'west',item:'phone',at:[-3.5,-3.5],yaw:-90},{phone:133,handset:241}),
        ...place('06F119',{run:'west',item:'printer',at:[-5.6,1]}), ...place('36F77',{run:'east',item:'printer',at:[3.4,1]}),
        ...place('06F120 36F78',{run:'south-east',item:'phoneAndPicture'},{phone:114}),
        ...place('06F121 36F79',{run:'south-west',item:'letters',at:[-4,5.6]}),
    ],
    surface:(key,ink)=>({top:'leather',lip:'paint',steel:'steel',gap:'matte',base:'wood',plinth:'matte',frame:'gold',picture:'glaze',page:'paper',
        blotter:'leather',rack:'paper',card:'paper',235:'chrome',236:'chrome'})[key] ?? 'plastic',
    build:counter,
};
