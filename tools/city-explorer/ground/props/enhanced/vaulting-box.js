// A gym vaulting box: five wooden tiers that narrow a little toward a padded top.
import {block, mirror} from './gym-parts.js';

function box(k) {
    const tier=2.02, ring=(a,b,z)=>[[-a,-b,z],[a,-b,z],[a,b,z],[-a,b,z]];
    for (let i=0;i<5;i++) {
        const a=6.75-i*.13, b=11.6-i*.13, z=i*tier;
        k.loft([ring(a,b,z),ring(a,b,z+tier-.3),ring(a-.3,b-.3,z+tier)],b=>b ? 'seam' : i%2 ? 'plank' : 'wood',{caps:false});
    }
    // Battens at the ends hold each tier together.
    mirror(s=>mirror(t=>block(k,[s*4.9-.45,Math.min(t*11.1,t*11.75),.15],[s*4.9+.45,Math.max(t*11.1,t*11.75),9.9],'plank')));
    k.box([-6.6,-11.5,10],[6.6,11.5,12],'pad',.7);
}

export default {
    name:'Vaulting box',
    placed:37,
    copies:[{cells:{'02F68':[0,0,0]},at:[7,12.1]},{cells:{'02F69':[0,0,0]},at:[11.9,13],yaw:90},
        {cells:{'04F40':[0,0,0]},at:[8.9,11.9]},{cells:{'04F41':[0,0,0]},at:[11.9,10.5],yaw:90}],
    look:{wood:174,plank:115,seam:180,pad:24},
    surface:key=>key==='pad' ? 'leather' : 'wood',
    build:box,
};
