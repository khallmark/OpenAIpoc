// The nosing at the head of a flight of stairs, from models/source/speck.py. The other
// sprites of its family, 01F182, 35F23, 37F51 and 46F172, are one pixel and show no object.
export default {
    runs:{27:'350:27F232'},
    kinds:[
        // It lies on the storey's zero, as thick as the deck that it carries on.
        {name:'Stair-head nosing',placed:1,copies:[{model:'stair-head-nosing',at:[12,1.5,0],cells:{'27F232':[0,0,0]}}]},
    ],
};
