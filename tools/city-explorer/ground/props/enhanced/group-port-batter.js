// The leaning hull of the Space Port, from models/source/port_batter.py. Its models lean
// towards y, and its corners towards x and y, so one file serves all four ways.
const four=(model,tags)=>tags.split(' ').map((tag,i)=>({model,yaw:90*i,at:[12,12,0],cells:{[tag]:[0,0,0]}}));

export default {
    runs:{8:'235:08F101-108 247:08F113-121 375:08F247-254'},
    kinds:[
        {name:'Port hull, lower storey',placed:2404,copies:[
            ...four('port-batter-foot','08F108 08F106 08F104 08F102'),
            ...four('port-batter-foot-nook','08F116 08F115 08F113 08F114'),
            ...four('port-batter-foot-corner','08F120 08F119 08F117 08F118'),
        ]},
        // It stands on the lower storey, so nothing darkens its foot.
        {name:'Port hull, upper storey',placed:2618,hangs:true,copies:[
            ...four('port-batter-crown','08F101 08F107 08F105 08F103'),
            ...four('port-batter-crown-nook','08F250 08F249 08F247 08F248'),
            ...four('port-batter-crown-corner','08F254 08F253 08F251 08F252'),
        ]},
        {name:'Port hull, core',placed:716,hangs:true,copies:[{model:'port-batter-core',at:[12,12,0],cells:{'08F121':[0,0,0]}}]},
    ],
};
