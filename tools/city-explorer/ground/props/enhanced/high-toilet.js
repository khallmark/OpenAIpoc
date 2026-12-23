// The People Tubes toilets are the finished high-cistern toilet in cream.
import toilet from './toilet.js';
import {lean} from './bath-kit.js';

const copy=(tag,pose)=>({cells:{[tag]:[0,0,0]},...pose});

export default {
    name:'High toilet',
    placed:12,
    copies:[copy('35F17',{at:[12,10]}),copy('35F18',{at:[10.5,14],yaw:270})],
    look:{bowl:230,water:223,seat:18,tank:230,cap:230,pipe:78,metal:235,chain:227,handle:227},
    surface:toilet.surface,
    build:k=>toilet.build(lean(k,{round:12,bar:4,slack:.08})),
};
