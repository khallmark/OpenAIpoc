// Lamps that light a wall from below: cup lights on vault doors and wide half bowls.
// As in group-wall-lamps.js, the wall stays as painted and the lamp hangs in front.
const face=3;
const on=list=>Object.entries(list).map(([tag,[along,height,model]])=>
    ({model,cells:{[tag]:[0,0,0]},...(tag[2]==='L' ? {at:[face,along,height]} : {at:[along,face,height],yaw:90})}));
const vault='vault-door-light', bowl='wall-bowl-uplighter', amber='wall-bowl-uplighter-amber';

export default {
    runs:{6:'80:06L26 166:06R28',22:'39:22L1 88:22R1',35:'125:35R26'},
    kinds:[
        {name:'Vault door light',placed:76,wall:true,hangs:true,copies:on({'06L26':[13.5,14.4,vault],'06R28':[13.5,14.4,vault]})},
        {name:'Bowl uplighter',placed:18,wall:true,hangs:true,copies:on({'22L1':[12,17.75,bowl],'22R1':[12,17.75,bowl],'35R26':[11.3,17.75,amber]})}
    ],
};
