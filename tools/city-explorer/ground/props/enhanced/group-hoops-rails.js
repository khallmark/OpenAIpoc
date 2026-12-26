// From models/source/basketball_hoops.py and handrails.py.
export default {
    runs:{3:'79:03R35',5:'118:05R20',10:'185:10R36',15:'0:15G1 141:15R40'},
    kinds:[
        // The model's thin planks cover the hoop that is painted on the wall.
        {name:'Basketball hoop',placed:9,wall:true,hangs:true,copies:Object.entries({
            '15R40':'basketball-hoop-target','10R36':'basketball-hoop-flecked','03R35':'basketball-hoop-ring','05R20':'basketball-hoop-swirl'
        }).map(([tag,model])=>({model,cells:{[tag]:[0,0,0]},at:[12,3,0]}))},
        // This takes the place of a floor. The scrolls reach back over the coping, which
        // belongs to the tile before.
        {name:'Pool scroll rail',placed:5,fence:true,model:'pool-scroll-rail',hangs:true,over:24,copies:[{cells:{'15G1':[0,0,0]},at:[12,12,0]}]},
    ],
};
