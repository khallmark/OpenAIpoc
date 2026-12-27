// Columns of the School, the Rescue Station and the Astrodome, from
// models/source/columns_04_05_10.py. They stand on each other from storey to storey, so
// every piece starts at the bottom of its own. The upper ones go on through the floor.
// With `hangs` they get no shadow at their foot, which would show as a step at each joint.
const column=(model,...tags)=>tags.map(tag=>({model,cells:{[tag]:[0,0,0]},at:[12,12,0]}));

export default {
    runs:{
        4:'210:04F54-55 215:04F59 241:04F88 273:04F148',
        5:'178:05F44-45 229:05F103-104 234:05F108',
        10:'301:10F111-112 353:05F103',
        50:'220:05F103-104',
    },
    kinds:[
        {name:'Inlaid column',placed:156,hangs:true,copies:[
            ...column('inlaid-column-gray','05F45','10F112'),
            ...column('inlaid-column-tan','04F55'),
        ]},
        {name:'Inlaid column, foot',placed:127,copies:[
            ...column('inlaid-column-gray-foot','04F54','05F44','10F111'),
            ...column('inlaid-column-tan-foot','04F59'),
        ]},
        {name:'Tiled pillar',placed:59,hangs:true,copies:[
            ...column('tiled-pillar-white','05F104'),
            ...column('tiled-pillar-cream','04F88'),
        ]},
        // The same pillar on the floor. Its sprites only add the shadow there.
        {name:'Tiled pillar, foot',placed:44,copies:[
            ...column('tiled-pillar-white','05F103'),
            ...column('tiled-pillar-cream','04F148'),
        ]},
        {name:'Thin pole',placed:44,hangs:true,copies:column('thin-pole','05F108')},
    ],
};
