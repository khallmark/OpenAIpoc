// Taped cardboard cartons, alone or stacked in twos, from models/source/cartons.py.
// The art stands them on the storey's own zero, so two just fit under the next floor.
const carton=(name,placed,model,...tags)=>({name,placed,model,copies:tags.map(tag=>({cells:{[tag]:[0,0,0]},at:[12,12,0]}))});

export default {
    runs:{
        21:'114:21F1-10 129:21F16-17',
        22:'266:22F156-157 273:22F163-164 276:21F1 277:22F167-168 279:21F4-5 281:22F171-172 283:22F168',
        23:'306:23F196 307:22F167 308:23F198 309:21F4-5 311:22F171-172 313:22F168 314:22F156 315:23F205 321:21F16 322:23F212',
        26:'291:26F216 292:21F4-5 294:22F171-172 296:22F168 297:22F156 298:26F225 304:21F16 305:23F212',
        27:'261:23F212',
        30:'114:26F216 115:22F167 116:23F198 117:21F4-5 119:22F171-172 121:22F168 122:22F156 123:26F225 129:21F16 130:23F212',
    },
    kinds:[
        carton('Carton',328,'carton-single','21F16','22F163'),
        carton('Marked carton',619,'carton-single-marked','21F17','23F212','22F164'),
        carton('Cartons with turned marked base',1393,'carton-stack-base-marked-askew','21F1','23F196','26F216'),
        carton('Cartons with marked top',1463,'carton-stack-top-marked','21F2','22F167'),
        carton('Cartons with top set left',771,'carton-stack-top-left','21F3','23F198'),
        carton('Cartons with marked base',780,'carton-stack-base-marked','21F4'),
        carton('Cartons with top set back',971,'carton-stack-top-back','21F7','22F172'),
        carton('Cartons with top set back left',981,'carton-stack-top-back-left','21F8','22F168'),
        carton('Cartons with base set right',866,'carton-stack-base-right','21F9','22F156'),
        carton('Cartons with side mark',773,'carton-stack-side-marked','21F10','22F157','23F205','26F225'),
        carton('Cartons with twisted top',1371,'carton-stack-top-twisted','21F6','22F171'),
        carton('Cartons with torn top',465,'carton-stack-top-torn','21F5'),
    ],
};
