// Fire extinguishers on walls, and the racks and the vat corner that the maps keep
// among the walls. From fire_extinguishers.py and armory_racks.py in models/source.
// The racks and the corner replace their wall sprite. An extinguisher is painted on its
// wall too, so `paint` names the plain wall to draw behind the model. Each entry
// is a wall sprite, that plain wall, how far along the wall the
// bottle hangs and how high its foot is. Its hose is on the far side of the
// right walls, so those hold the mirror image.
const face=3;
const hang=(tag,paint,along,foot,model)=>({model,paint,cells:{[tag]:[0,0,0]},at:[face,along,foot],...(tag[2]==='R' && {mirrored:true})});

const stand=tag=>({cells:{[tag]:[0,0,0]},at:[0,12,2],...(tag[2]==='R' && {mirrored:true})});

export default {
    runs:{2:'96:02L24 118:02L46-47 168:02R25 189:02R46-47',4:'59:04L10 120:04R9',19:'48:19L7'},
    kinds:[
        {name:'Fire extinguisher',placed:65,wall:true,hangs:true,model:'fire-extinguisher',copies:[
            hang('02L24','02L25',13.9,5.7),hang('02R25','02R27',11.7,5.9),
            hang('04L10','04L4',19.25,5.9,'fire-extinguisher-banded'),hang('04R9','04R5',12.8,5.7)
        ]},
        {name:'Pistol rack',placed:22,wall:true,replaces:true,model:'pistol-rack',copies:['02L46','02R46'].map(stand)},
        {name:'Breathing set rack',placed:17,wall:true,replaces:true,model:'breathing-set-rack',copies:['02L47','02R47'].map(stand)},
        // The front corner of the sewage vat in group-vats.js. The maps keep it among
        // the walls, so the wall sprite goes and the vat's own corner stands there.
        {name:'Round vat corner',placed:20,wall:true,replaces:true,model:'round-vat-grate',copies:[
            {size:[5,5,1],tile:[4,4,0],cells:{'19L7':[0,0,0]}}
        ]},
    ],
};
