// Stairs of the Offices and Corporate HQ, from models/source/hall_stairs.py, and the lower half
// of the open steel stairs, from steel_stairs.py. The hall stairs climb toward y=0, the steel ones along x.
// Every half of a flight is a tile of its own, so that it breaks like the tile it stands for.
const stairs=(model,tags,x=12)=>Object.entries(tags).map(([tag,yaw])=>({model,cells:{[tag]:[0,0,0]},yaw,at:[x,12,0]}));

export default {
    runs:{6:'348:06F150 354:06F160-167',7:'210:06F162 211:07F3 214:07F7-8',8:'183:08F35',10:'337:08F35',19:'249:19F181',
        20:'199:08F35',21:'163:08F35',22:'206:06F150',23:'213:08F35',26:'273:08F35',27:'342:06F150',28:'404:19F181',
        32:'169:08F35',33:'163:08F35',50:'290:08F35'},
    kinds:[
        {name:'Hall stairs',placed:192,copies:[
            ...stairs('hall-stairs-low',{'06F162':0,'06F167':180}),
            ...stairs('hall-stairs-high',{'06F163':0,'06F166':180}),
            // A wall fills the first five steps across.
            ...stairs('hall-stairs-low-end',{'06F160':0,'06F164':180},14.5),
            ...stairs('hall-stairs-high-end',{'06F161':0,'06F165':180},14.5),
            ...stairs('hall-stairs-plain-low',{'07F8':180}),
            ...stairs('hall-stairs-plain-high',{'07F3':0,'07F7':180}),
        ]},
        {name:'Steel stairs',placed:283,copies:[
            ...stairs('steel-stairs-gray',{'06F150':180}),
            ...stairs('steel-stairs-blue',{'08F35':180}),
            ...stairs('steel-stairs-olive',{'19F181':180}),
        ]},
    ],
};
