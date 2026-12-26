// The Offices' columns, from models/source/office_columns.py. The maps stack them, so each
// model fills its storey from its very bottom and meets the next one there.
const part=(tag,model,x=12,y=12)=>({model,at:[x,y,0],cells:{[tag]:[0,0,0]}});

export default {
    runs:{6:'234:06F24-25 241:06F31-32 249:06F39-40 283:06F75-76',36:'110:06F24-25'},
    kinds:[
        {name:'Office column foot',placed:199,copies:[
            part('06F24','office-marble-column-foot',11.5,12.5),
            part('06F31','office-fluted-column-foot'),
            part('06F39','office-gilt-column-lower'),
            part('06F75','office-square-column',12.75,11.25),
        ]},
        // These go on through the floor, so nothing is dark under them.
        {name:'Office column shaft',placed:328,hangs:true,copies:[
            part('06F25','office-marble-column',11.5,12.5),
            part('06F32','office-fluted-column'),
            part('06F40','office-gilt-column-upper'),
            part('06F76','office-square-column',12.75,11.25),
        ]},
    ],
};
