// The columns of the Temple of Sirius, from models/source/temple_columns.py. They stack, so
// each fills its storey from the very bottom, through the floor slab. `hangs` keeps the shade
// of a floor off the foot, which would show as a step where two storeys meet.
const column=(tag,model)=>({model,at:[12,12,0],cells:{[tag]:[0,0,0]}});

export default {
    runs:{36:'165:36F107-108'},
    kinds:[
        {name:'Temple column',placed:306,hangs:true,copies:[column('36F107','temple-column'),column('36F108','temple-column-lamps')]},
    ],
};
