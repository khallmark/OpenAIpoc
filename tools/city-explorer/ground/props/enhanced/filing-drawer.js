// The green filing cabinet with one drawer instead of three, a little broader.
import filingCabinet, {drawer} from './filing-cabinet.js';
import {relief} from './parts.js';

function single(k) {
    k.box([-6.1,-6,0],[6.1,5.9,1],241);
    k.box([-6.45,-6.25,.6],[6.45,6.1,6.4],'paint',.6);
    k.box([-6.6,-6.4,6.1],[6.6,6.35,6.95],'paint',.45);
    for (const [yaw,reach,wide] of [[90,6.45,5.3],[-90,6.45,5.3],[180,6.25,5.4]]) k.at([0,0],yaw,()=>
        relief(k,[-wide,1.4],[wide,5.7],[[0,reach-.1],[0,reach+.02],[.35,reach+.16],[.8,reach+.16],[1.15,reach+.03]],'paint'));
    drawer(k,1.05);
}

export default {
    name:'Filing drawer',
    placed:3,
    copies:[{cells:{'11F69':[0,0,0]},yaw:285,at:[14,15.1]}],
    look:{paint:103,front:221},
    surface:filingCabinet.surface,
    build:k=>k.within(([x,y,z])=>[x*1.12,y*1.12,z*1.17],()=>single(k)),
};
