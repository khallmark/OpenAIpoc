// The flyer factory's loose turbines, the feet of the rescue station's poles, and a
// low stool. From models/source/flyer_turbine.py, pole_base.py and drum_stool.py.
export default {
    runs:{5:'233:05F107',15:'194:15F44',25:'92:25F2-3'},
    kinds:[
        // One engine, on its side with the gearbox behind, or on its nozzle. It is longer than a tile.
        // Most lying ones are on a belt, whose top is two steps lower than a floor's, so their height is in between.
        {name:'Flyer turbine',placed:15,model:'flyer-turbine',over:4,copies:[
            {cells:{'25F2':[0,0,0]},at:[-1.3,11.3,5.6],lean:[-90,0],yaw:-90},
            {cells:{'25F3':[0,0,0]},at:[7.65,16.35],yaw:135},
        ]},
        {name:'Pole base',placed:12,model:'pole-base',copies:[{cells:{'05F107':[0,0,0]}}]},
        {name:'Dark drum stool',placed:1,model:'dark-drum-stool',copies:[{cells:{'15F44':[0,0,0]}}]},
    ],
};
