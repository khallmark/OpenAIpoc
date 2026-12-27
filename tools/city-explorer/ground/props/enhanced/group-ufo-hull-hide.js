// Blocks of living hull, from models/source/ufo_hull_hide.py. Each fills its tile from the
// storey's zero up, as the shape that it replaces does. A block `hangs`, or each storey of
// a wall would darken towards its foot as if it stood on a floor.
const hull=(tag,model)=>({model,at:[12,12,0],cells:{[tag]:[0,0,0]}});

export default {
    runs:{
        54:'144:54F22-23 148:54F45 149:54F47 150:54F55 151:54F57',
        55:'108:55F11 120:55F45 123:55F53-56',
        56:'98:56F3',
    },
    kinds:[
        {name:'Olive hull block',placed:156,dull:true,hangs:true,copies:[
            hull('54F45','ufo-hull-olive'),hull('54F55','ufo-hull-olive-pale'),
            hull('54F47','ufo-hull-olive-roof'),hull('54F57','ufo-hull-olive-roof-pale'),
        ]},
        {name:'Olive hull half',placed:43,dull:true,hangs:true,copies:[
            hull('54F23','ufo-hull-olive-near-half'),hull('54F22','ufo-hull-olive-far-half'),
        ]},
        {name:'Teal hull block',placed:183,dull:true,hangs:true,copies:[
            hull('55F53','ufo-hull-teal'),hull('55F54','ufo-hull-teal-roof-19'),hull('55F55','ufo-hull-teal-roof-17'),
            hull('55F56','ufo-hull-teal-roof-15'),hull('55F45','ufo-hull-teal-roof-dim'),
        ]},
        {name:'Green hull block',placed:78,dull:true,hangs:true,copies:[hull('55F11','ufo-hull-green')]},
        {name:'Purple hull block',placed:242,dull:true,hangs:true,copies:[hull('56F3','ufo-hull-purple')]},
    ],
};
