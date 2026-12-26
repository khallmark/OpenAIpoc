// The fence of bars around the Spawning Chamber's nest. A bar stands on the outer edge of
// its tile, three pixels wide and every six along the wall. You can see between them, so
// the model takes the whole wall's place: a wall left behind it would show in the gaps.
// The last bar lies .3 past the tile's end, as in the sprite. The fence goes on through the
// floors, so `hangs` keeps the foot of each storey as light as its top.
const model='wall-energy-bars', edge=.4, along=13.9;

export default {
    runs:{40:'61:40L6 71:40R6'},
    kinds:[
        {name:'Energy bars',placed:186,fence:true,hangs:true,over:1,copies:[
            {model,cells:{'40L6':[0,0,0]},at:[edge,along,0]},
            {model,cells:{'40R6':[0,0,0]},at:[along,edge,0],yaw:90}
        ]}
    ],
};
