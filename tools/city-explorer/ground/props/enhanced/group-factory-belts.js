// Conveyors of the Flyer, Arms and Construction factories, from
// models/source/factory_belts.py. A belt is laid from single tiles: corners and
// sides with the drive, and ends and middles without it. The back of a belt is
// its front turned round. The belt lies at the foot of the next storey, where the
// goods stand, although the Flyer Factory's sprites draw it lower.
export default {
    runs:{22:'157:22F40-42 172:22F55',25:'142:25F100-108',27:'230:27F111'},
    kinds:[
        {name:'Factory belt',placed:200,model:'factory-belt',copies:[
            {cells:{'25F104':[0,0,0]}},
            {cells:{'25F103':[0,0,0]},model:'factory-belt-side'},
            {cells:{'25F105':[0,0,0]},yaw:180,model:'factory-belt-side'},
            {cells:{'25F101':[0,0,0]},model:'factory-belt-end'},
            {cells:{'22F55':[0,0,0]},model:'factory-belt-end'},
            {cells:{'25F107':[0,0,0]},yaw:180,model:'factory-belt-end'},
            {cells:{'22F41':[0,0,0]},yaw:180,model:'factory-belt-end'},
            {cells:{'25F100':[0,0,0]},model:'factory-belt-corner-left'},
            {cells:{'27F111':[0,0,0]},model:'factory-belt-corner-left'},
            {cells:{'25F108':[0,0,0]},yaw:180,model:'factory-belt-corner-left'},
            {cells:{'25F106':[0,0,0]},model:'factory-belt-corner-right'},
            {cells:{'22F40':[0,0,0]},model:'factory-belt-corner-right'},
            {cells:{'25F102':[0,0,0]},yaw:180,model:'factory-belt-corner-right'},
            {cells:{'22F42':[0,0,0]},yaw:180,model:'factory-belt-corner-right'},
        ]},
    ],
};
