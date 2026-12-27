// The pedestrian ramps of the Port, from models/source/port_ramps.py. A ramp is two
// tiles wide and two long and climbs a storey, with a panel and a brass handrail
// against the wall. The rail on the open side is a wall of the maps (group-railings.js).
// A ramp loses its tiles one by one, so every tile is a copy of its own that draws its
// part of the model. The model's deck is the slope the units stand on.
const ramp=(model,yaw,tiles)=>Object.entries(tiles).map(([tag,tile])=>
    ({model,size:[2,2,1],tile:[...tile,0],yaw,cells:{[tag]:[0,0,0]}}));

export default {
    runs:{8:'220:08F74 221:08F76-78 224:08F84 225:08F86-88'},
    kinds:[
        // Climbs toward y-, the wall at x-.
        {name:'Port ramp',placed:4,copies:ramp('port-ramp',0,{'08F74':[0,1],'08F84':[1,1],'08F76':[0,0],'08F86':[1,0]})},
        // Climbs toward x+, the wall at y-.
        {name:'Port ramp turned',placed:4,copies:ramp('port-ramp-short-panel',90,{'08F78':[0,0],'08F77':[1,0],'08F88':[0,1],'08F87':[1,1]})},
    ],
};
