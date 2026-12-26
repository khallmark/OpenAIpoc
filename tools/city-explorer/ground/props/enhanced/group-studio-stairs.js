// Broad painted stairs of the film studio, from models/source/studio_stairs.py. A flight
// takes two tiles, and the maps set two to six side by side. Each half is an object of its
// own, so the rest of a flight stays when a part of it is shot away. The model climbs
// towards -y and stands on the storey's own zero, as the sprites do. All of them stand .03
// further along x and y. So they meet each other, stay behind the outer face of a wall in
// their own tile, which they would flicker through, and still cover the end of that wall.
const half=(name,placed,model,tags)=>({name,placed,model,over:1,
    copies:Object.entries(tags).map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},yaw,at:[12.03,12.03,0]}))});

export default {
    runs:{50:'175:50F3-10'},
    kinds:[
        half('Studio stairs, lower half',72,'studio-stairs-lower',{'50F3':0,'50F10':90,'50F8':180,'50F5':270}),
        half('Studio stairs, upper half',72,'studio-stairs-upper',{'50F4':0,'50F9':90,'50F7':180,'50F6':270}),
    ],
};
