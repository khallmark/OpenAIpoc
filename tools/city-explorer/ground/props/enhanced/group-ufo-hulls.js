// The outer hulls of the UFOs, from models/source/ufo_hulls.py. A file holds every scale of
// one craft: its ten heights from 20 steps down to 2, then those of its other hides. They
// stand on every second tile, five in a row, and a sprite draws the tile with its own scale.
// `rises`: a full scale lies a hair over the top of its storey, to cover the wall beside it.
const hull=(model,tags)=>tags.map((tag,i)=>({model,size:[9,9,1],tile:[2*(i%5),2*Math.floor(i/5),0],
    at:[108-48*(i%5),108-48*Math.floor(i/5),0],cells:{[tag]:[0,0,0]},rises:1}));
// In the order of the file: '51F1-3' is 51F1, 51F2 and 51F3.
const list=runs=>runs.split(' ').flatMap(run=>{
    const [,set,from,to=from]=run.match(/^(\d+F)(\d+)(?:-(\d+))?$/);
    return Array.from({length:to-from+1},(_,i)=>set+(Number(from)+i));
});

export default {
    runs:{
        51:'110:51F1-14',
        52:'92:52F1-5 97:52F7-8 99:52F10 105:52F43',
        53:'105:53F1-14',
        54:'125:54F1-2 127:54F4-12 136:54F14',
        55:'98:55F1-10 109:55F12-14 118:55F43-44 121:55F46 122:55F48',
        56:'97:56F1 99:56F4-11 107:56F13-14 118:56F45-48 122:56F50-54',
        58:'151:58F1-14 172:56F45-46 174:58F49 175:56F54 176:58F55-56',
    },
    kinds:[
        // `hangs`: a wall of scales goes on into the storey below.
        {name:'UFO hull',placed:19324,hangs:true,copies:[
            ...hull('ufo-hull-transporter',list('51F1-14')),
            ...hull('ufo-hull-attack-ship',list('52F1-5 52F7-8 52F10 52F43')),
            ...hull('ufo-hull-destroyer',list('53F1-14')),
            ...hull('ufo-hull-assault-ship',list('54F1-2 54F4-12 54F14')),
            ...hull('ufo-hull-bomber',list('55F1-10 55F12-14 55F43-44 55F46 55F48')),
            ...hull('ufo-hull-escort',list('56F1 56F4-11 56F13-14')),
            ...hull('ufo-hull-mothership',list('58F1-14')),
            ...hull('ufo-hull-red',list('56F45-48 58F49 56F50-54 58F55-56')),
        ]},
    ],
};
