// Webs of flesh across the openings inside the alien ships, from
// models/source/ufo_webs_torn.py. Each stands for the whole picture of one wall sprite,
// so its block is not drawn. A height of 0 in `at` starts it at the bottom of its storey.
const web=(tag,model)=>({cells:{[tag]:[0,0,0]},model,at:[12,12,0]});

export default {
    runs:{
        53:'92:53R18-21',
        54:'109:53R18-21 113:54R22-23',
        55:'84:53R20-21',
        56:'86:53R20-21',
        58:'111:58L22-23 135:53R18-21 139:54R23',
    },
    kinds:[
        {name:'UFO web',placed:118,wall:true,replaces:true,hangs:true,copies:[
            web('53R18','ufo-web-torn-flap'),web('53R19','ufo-web-torn-hem'),web('53R20','ufo-web-flesh'),web('53R21','ufo-web-dark-right'),
            web('54R22','ufo-web-torn-stump'),web('54R23','ufo-web-torn-post'),
            web('58L22','ufo-web-torn-stump-left'),web('58L23','ufo-web-torn-post-left'),
        ]},
    ],
};
