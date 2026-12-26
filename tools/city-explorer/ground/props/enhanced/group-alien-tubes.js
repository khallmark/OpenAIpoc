// The hollow tubes of the alien incubator, from models/source/alien_tubes.py. The
// files are built from the storey's own zero, so that a riser meets the tube below.
const tube=(name,placed,model,yaws)=>({
    name, placed, model,
    copies:Object.entries(yaws).map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},at:[12,12,0],yaw})),
    hangs:true, dull:true,
});

export default {
    breaks:'flesh',
    runs:{39:'157:39F172-191 189:39F204-207'},
    kinds:[
        tube('Alien tube',568,'alien-tube',{'39F176':0,'39F177':90}),
        tube('Alien tube bend',126,'alien-tube-bend',{'39F181':0,'39F178':90,'39F180':180,'39F179':270}),
        tube('Alien tube tee',42,'alien-tube-tee',{'39F183':0,'39F185':90,'39F184':180,'39F182':270}),
        tube('Alien tube cross',23,'alien-tube-cross',{'39F186':0}),
        tube('Alien tube riser',80,'alien-tube-riser',{'39F187':0}),
        tube('Alien tube bend up',46,'alien-tube-bend-up',{'39F174':0,'39F172':90,'39F175':180,'39F173':270}),
        tube('Alien tube bend down',56,'alien-tube-bend-down',{'39F189':0,'39F191':90,'39F188':180,'39F190':270}),
        tube('Alien tube tee up',6,'alien-tube-tee-up',{'39F206':0,'39F207':90}),
        tube('Alien tube tee down',4,'alien-tube-tee-down',{'39F205':0,'39F204':90}),
    ],
};
