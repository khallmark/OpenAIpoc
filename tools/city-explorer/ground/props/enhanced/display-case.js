// A wooden case on steel legs with a sloping-edged glass lid.
import {block, corners, molding, rect} from './table-parts.js';

function display(k) {
    block(k,[-7.8,-4,2.8],[7.8,4,6],'box');
    molding(k,rect([-9.2,-5.2],[9.2,5.2]),[[1.3,5.6],[0,5.9],[0,6.6],[.3,6.8],[1.3,6.8],[1.6,6.45]],'rim',{top:'glass'});
    corners(6.7,3,([x,y])=>k.tube([[x,y,0],[x,y,3]],.42,'leg',3));
}

const at=(tags,yaw,x,y,z=1)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},yaw,at:[x,y,z]}));
export default {
    name:'Display case',
    placed:92,
    copies:[...at('05F158',90,12,12.5), ...at('08F188',90,11,13.5), ...at('05F159 30F187',0,12.5,12), ...at('08F189',0,13.5,11),
        ...at('10F209',0,10.3,9.8,2), ...at('12F144',0,11.5,13)],
    look:{box:170,rim:169,glass:98,leg:234},
    surface:key=>({glass:'glass',leg:'chrome'})[key] ?? 'wood',
    build:display,
};
