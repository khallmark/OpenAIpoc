// What grows on the walls of alien buildings, from models/source/alien_wall_growths.py.
// These sprites hold no wall, so each model takes the place of its wall part. An entry
// is a wall sprite, how far along the wall the model sits and how high.
const on=list=>Object.entries(list).map(([tag,[along,height]])=>
    ({cells:{[tag]:[0,0,0]},...(tag[2]==='L' ? {at:[0,along,height]} : {at:[along,0,height],yaw:90})}));

export default {
    runs:{39:'61:39L28 66:39R28',43:'72:43R23',44:'75:44L4 86:44R4',47:'55:47L28 66:47R28'},
    kinds:[
        {name:'Alien pipe mouth',placed:3,wall:true,replaces:true,dull:true,model:'alien-pipe-mouth',copies:on({'39L28':[12,14.95],'39R28':[12,14.95]})},
        {name:'Alien wart cluster',placed:5,wall:true,replaces:true,model:'alien-wart-cluster',copies:on({'43R23':[13.8,14]})},
        {name:'Alien tendril orb',placed:5,wall:true,replaces:true,dull:true,model:'alien-tendril-orb',copies:on({'44L4':[12,8.7],'44R4':[12,8.7]})},
        // The hood reaches back to the round side of the hut in the next tile.
        {name:'Alien hut door',placed:12,wall:true,replaces:true,dull:true,over:9,model:'alien-hut-door',copies:on({'47L28':[14,2],'47R28':[14,2]})}
    ],
};
