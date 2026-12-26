// The planted beds of the Hydro Farm, from models/source/hydro_crops.py. They are
// ground sprites: each takes the place of its whole tile, soil and all.
const bed=(tag,model)=>({model,cells:{[tag]:[0,0,0]},at:[12,12,0]});

export default {
    runs:{18:'8:18G14-21'},
    kinds:[
        {name:'Hydro farm seedlings',placed:631,fence:true,hangs:true,copies:[
            bed('18G14','hydro-sprouts-1'),bed('18G15','hydro-sprouts-2'),bed('18G16','hydro-sprouts-3'),bed('18G17','hydro-sprouts-4')]},
        {name:'Hydro farm crops',placed:192,fence:true,hangs:true,copies:[
            bed('18G18','hydro-crop-yellow-1'),bed('18G19','hydro-crop-green'),bed('18G20','hydro-crop-yellow-2'),bed('18G21','hydro-crop-dusky')]},
    ],
};
