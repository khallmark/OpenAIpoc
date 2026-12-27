// Basalt of the alien gate's cavern, from models/source/basalt_blocks.py. These tiles
// stand by the thousand, so sprites of the same shape and tone share one object: each
// run of one object is one draw. `hangs` leaves out the shade that a floor casts on
// the foot of a prop, which would draw a line at every storey.
const same=(model,yaw,tag,...others)=>({model,yaw,cells:{[tag]:[0,0,0]},swaps:Object.fromEntries(others.map(other=>[other,tag]))});

export default {
    runs:{48:'64:48F87-89 69:48F92-95 74:48F97-100 79:48F103-105 82:48F107-118'},
    kinds:[
        {name:'Basalt block',placed:7894,hangs:true,dull:true,copies:[
            same('basalt-block-pale',0,'48F87','48F89'),
            same('basalt-block',0,'48F92','48F94','48F95'),
            same('basalt-block-dim',0,'48F97','48F99','48F100'),
            same('basalt-block-dark',0,'48F104','48F105'),
        ]},
        {name:'Basalt slant',placed:64,hangs:true,dull:true,copies:[
            same('basalt-slant-pale',0,'48F88'),
            same('basalt-slant',0,'48F93'),
            same('basalt-slant-dim',0,'48F98'),
            same('basalt-slant-dark',0,'48F103'),
        ]},
        {name:'Basalt ledge',placed:107,hangs:true,dull:true,copies:[
            same('basalt-ledge-pale',270,'48F107','48F108'),
            same('basalt-ledge-pale',90,'48F109','48F110'),
            same('basalt-ledge',270,'48F111','48F112'),
            same('basalt-ledge',90,'48F113','48F114'),
            same('basalt-ledge-dim',270,'48F115','48F116'),
            same('basalt-ledge-dim',90,'48F117','48F118'),
        ]},
    ],
};
