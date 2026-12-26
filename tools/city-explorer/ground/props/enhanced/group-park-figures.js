// The marble people of Procreation Park, two floors tall, from models/source/park_figures.py.
// Three of them stand in two directions, with a sprite pair for each.
const two=(low,yaw=0)=>({cells:{[`11F${low}`]:[0,0,0],[`11F${low+1}`]:[0,0,1]},yaw});

export default {
    runs:{11:'223:11F176-189'},
    kinds:[
        {name:'Park officer',placed:37,model:'park-officer',copies:[two(176),two(180,-90)]},
        {name:'Park stout man',placed:22,model:'park-stout-man',copies:[two(178),two(188,-90)]},
        {name:'Park crested youth',placed:18,model:'park-crested-youth',copies:[two(184),two(182,-90)]},
        {name:'Park coated man',placed:17,model:'park-coated-man',copies:[two(186,-90)]},
    ],
};
