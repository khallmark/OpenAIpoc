// Flexible air ducts, from models/source/flexible_ducts.py. Each rises from the floor
// and bends into the wall behind it: the right wall, or the left one after a turn.
const RIGHT=0, LEFT=-90;
const copy=(tag,yaw,more)=>({cells:{[tag]:[0,0,0]},yaw,...more});
// The white duct goes on through the floor slab.
const low={model:'flexible-duct-white',at:[12,12,0]};

export default {
    runs:{11:'239:11F192-193',19:'110:19F5',20:'107:20F5-6'},
    kinds:[
        {name:'Flexible duct',placed:85,copies:[
            copy('11F192',RIGHT,low),copy('11F193',LEFT,low),
            copy('19F5',RIGHT,{model:'flexible-duct-gray'}),
            copy('20F5',RIGHT,{model:'flexible-duct-blue'}),copy('20F6',LEFT,{model:'flexible-duct-blue'})]},
    ],
};
