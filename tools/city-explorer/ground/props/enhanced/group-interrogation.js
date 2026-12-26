// The interrogation chair, from models/source/interrogation_chair.py, and three objects
// whose sprites repeat art that the library already models under another tag.
const one=(tag,at,more)=>({cells:{[tag]:[0,0,0]},at,...more});

export default {
    runs:{
        1:'176:01F14',2:'299:02F102-103',4:'173:01F14',7:'258:01F14',10:'230:01F14',11:'120:01F14',14:'92:01F14',
        19:'111:19F7-8',20:'109:20F7-8',22:'180:01F14',30:'142:02F102-103',32:'115:01F14',
    },
    kinds:[
        {name:'Interrogation chair',placed:30,model:'interrogation-chair',copies:[
            one('02F103',[15.6,13]),one('02F102',[12.3,15.4],{yaw:-90,model:'interrogation-chair-mirrored'})]},
        // The pixels of 05F15, four rows lower: the same table, nearer the camera.
        {name:'Round wooden table',placed:21,model:'turned-wood-table',copies:[one('01F14',[14.5,14.5])]},
        // The pixels of 03F160 and 03F161, three rows higher.
        {name:'Tank machine',placed:14,model:'specimen-tank',copies:[one('19F7',[12.5,11.5],{yaw:-5}),one('20F7',[11,11],{yaw:-5})]},
        {name:'Jar machine',placed:11,model:'specimen-jar',copies:[one('19F8',[12,12]),one('20F8',[11,11])]},
    ],
};
