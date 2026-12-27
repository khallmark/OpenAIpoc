// The carpeted stairs of the Senate and the Luxury Apartments and the marble steps at
// their ends, from models/source/senate_stairs.py. Each tile is an object of its own,
// so a flight may be any width and lose any part. The models climb along x and count
// their heights from the bottom of the storey. The treads are where they always were.
// The last tread rises a hair into the storey above, to cover the top of the wall under it.
const parts=(yaw,tags)=>Object.entries(tags).map(([tag,model])=>
    ({model,cells:{[tag]:[0,0,0]},yaw,at:[12,12,0],...(/stairs-.*upper/.test(model) && {rises:1})}));

export default {
    runs:{1:'252:01F100 253:01F102-103 255:01F105-117',15:'344:01F100 345:01F102-103 348:01F105-109 353:15F210-217'},
    kinds:[
        {name:'Carpeted stairs',placed:472,copies:[
            ...parts(-90,{'01F100':'carpet-stairs-slate-lower','01F102':'carpet-stairs-slate-upper'}),
            ...parts(180,{'01F103':'carpet-stairs-lower','01F105':'carpet-stairs-upper'}),
            ...parts(90,{'01F107':'carpet-stairs-lower','01F106':'carpet-stairs-upper'}),
            ...parts(0,{'01F109':'carpet-stairs-lower','01F108':'carpet-stairs-upper'}),
        ]},
        // 01F116, 01F117, 15F216 and 15F217 are the upper half of the flight that 114 and 115 begin.
        {name:'Marble stairs',placed:236,copies:[
            ...parts(-90,{'01F111':'marble-stairs-lower','01F113':'marble-stairs-upper','15F211':'marble-stairs-lower','15F213':'marble-stairs-upper'}),
            ...parts(180,{'01F115':'marble-stairs-lower','01F117':'marble-stairs-upper','15F215':'marble-stairs-lower','15F217':'marble-stairs-upper'}),
        ]},
        // The parapet goes on in the storey above. It has no floor of its own to darken its foot.
        {name:'Marble parapet',placed:240,hangs:true,copies:[
            ...parts(-90,{'01F110':'marble-parapet-lower','01F112':'marble-parapet-upper','15F210':'marble-parapet-lower','15F212':'marble-parapet-upper'}),
            ...parts(180,{'01F114':'marble-parapet-lower','01F116':'marble-parapet-upper','15F214':'marble-parapet-lower','15F216':'marble-parapet-upper'}),
        ]},
    ],
};
