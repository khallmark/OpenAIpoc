// The ramps of the car park, from models/source/building_block_25.py. A ramp climbs one
// storey over 2 x 4 tiles, and its head ends one step into the storey above, where the
// next ramp goes on.
export default {
    runs:{25:'250:25F225-236'},
    kinds:[
        {name:'Car park ramp',placed:18,copies:[
            {model:'car-park-ramp',at:[24,48,0],rises:1,cells:{
                '25F234':[0,0,0],'25F236':[1,0,0],'25F233':[0,1,0],'25F235':[1,1,0],
                '25F230':[0,2,0],'25F231':[1,2,0],'25F229':[0,3,0],'25F232':[1,3,0],
            }},
        ]},
        // The lower half. The upper half, 25F221-224, is still drawn from its sprites.
        {name:'Dark car park ramp',placed:9,copies:[
            {model:'car-park-ramp-dark',yaw:180,at:[24,48,0],size:[2,4,1],tile:[0,0,0],cells:{
                '25F226':[0,0,0],'25F227':[1,0,0],'25F225':[0,1,0],'25F228':[1,1,0],
            }},
        ]},
    ],
};
