// Trees and shrubs of the People Tubes, from models/source/station_shrubs.py.
const one=(tag,model,at)=>({cells:{[tag]:[0,0,0]},model,...(at && {at})});

export default {
    runs:{'35':'253:35F163-166 257:35F168-171'},
    kinds:[
        // These stand on each other, so they run from storey to storey.
        {name:'Station hedge',placed:25,copies:[
            one('35F163','station-hedge-ragged',[12,12,0]),one('35F164','station-hedge',[11.94,12.08,0])]},
        {name:'Station climber',placed:7,copies:[
            one('35F165','station-climber',[10.25,12.75,0]),one('35F166','station-climber-ragged',[11,13,0]),
            one('35F168','station-climber-tip',[10.1,13.4,0])]},
        {name:'Station shrub',placed:53,copies:[
            one('35F169','station-ball',[11.9,12.41]),one('35F170','station-mound',[11,13]),one('35F171','station-shrub',[12.5,13.5])]},
    ],
};
