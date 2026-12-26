// The low mound of the alien nest, from models/source/alien_mound.py. It is ground that
// units walk on, so its model takes the place of the floor, tile by tile. The model has
// every tile once, on five by five. Its straight sides repeat on the maps, and the front
// edge, 40G170, also lies in a row as a bank.
const copies=[180,175,170,165,160].flatMap((first,x)=>[0,1,2,3,4].map(y=>
    ({model:'alien-mound',size:[5,5,1],tile:[x,y,0],at:[60-24*x,60-24*y,0],cells:{[`40G${first+4-y}`]:[0,0,0]}})));

export default {
    runs:{40:'23:40G160-184'},
    kinds:[{name:'Alien mound',placed:57,fence:true,dull:true,copies}],
};
