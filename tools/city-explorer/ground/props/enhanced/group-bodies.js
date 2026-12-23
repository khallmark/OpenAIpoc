// Bodies in the Recyclotorium's waste channels. Each is a person from the model
// library at the size they walk around in, posed by library/body-*.json to match the
// sprite. Copies are recolored where the sprite and the library differ.
import {library} from './library.js';
import whiteCrouched from './library/body-white-crouched.js';
import blueCrouched from './library/body-blue-crouched.js';
import tealCrouched from './library/body-teal-crouched.js';
import whiteKneeUp from './library/body-white-knee-up.js';
import officerKneeUp from './library/body-officer-knee-up.js';
import officerArmsUp from './library/body-officer-arms-up.js';
import cultistArmsUp from './library/body-cultist-arms-up.js';
import gangsterArmsOut from './library/body-gangster-arms-out.js';

const white={'cloth.suit/1':232,'cuff.dark/0':235,'belt.dark/0':240,'boots.trim/1':235};
const blue={'jacket.suit/0':111,'jacket.suit/1':201,'lapel.suit/0':201,'cap.suit/1':201};
const grey={'trousers.suit/0':123,'trousers.suit/1':122,'tunic.suit/0':232,'flap.suit/0':233,'sleeve.suit/0':233,'crown.suit/0':226};
// The officers' hands are bare in the sprites.
const officer={'glove.grip/0':113,'breeches.suit/0':202,'boot.grip/0':241,'tunic.suit/0':242};
const cultist={'robe.suit/0':151,'edge.suit/0':153,'edge.suit/1':151,'boot.grip/0':153,'shirt.suit/0':190};
const gangster={'coat.suit/0':219,'silk.suit/0':108,'lapel.suit/0':235,'trousers.suit/0':23,'shoe.grip/0':72,'shoe.grip/1':72};

// The light copies have small gaps where layers of clothing meet. `core` runs from
// hips to neck, and a plain bar along it fills them in the color of the main garment.
function body(name,placed,data,look,core,ink,copies) {
    const model=library(data);
    return {
        name, placed, soft:true, surface:model.surface, look:{...model.look,...look},
        copies:Object.entries(copies).map(([tag,copy])=>({cells:{[tag]:[0,0,0]},...copy})),
        build:k=>{
            model.draw(k);
            k.tube(core,1.6,ink,3);
        },
    };
}

export default {
    runs:{33:'190:33F196-201 198:33F204-207'},
    kinds:[
        body('Crouched body in white',96,whiteCrouched,white,[[2.4,.5,3.4],[1.9,4.1,3.7],[1,7.4,2.4]],'cloth.suit/0',
            {'33F198':{yaw:91.6},'33F199':{yaw:135.5,at:[12.34,11.73]}}),
        body('Crouched body in blue',147,blueCrouched,blue,[[2.1,.5,3.4],[1.6,4.1,3.7],[.6,7.4,2.5]],'jacket.suit/0',
            {'33F205':{yaw:134.6},'33F206':{yaw:178.3,at:[11.73,11.84]}}),
        body('Crouched body in teal',53,tealCrouched,grey,[[2.3,.3,3.5],[1.8,3.9,3.8],[.9,7.2,2.5]],'tunic.suit/0',{'33F207':{yaw:0}}),
        body('Body in white, one knee up',36,whiteKneeUp,white,[[-1.2,2.7,1.7],[1.6,5.1,1.3],[5.2,6.7,1.1]],'cloth.suit/0',{'33F200':{yaw:309.9}}),
        body('Officer, one knee up',61,officerKneeUp,officer,[[-.6,2.3,1.8],[2.1,4.7,1.4],[5.7,6.4,1.2]],'tunic.suit/0',{'33F201':{yaw:322}}),
        body('Officer, arms up',39,officerArmsUp,{...officer,'breeches.suit/1':202,'knee.paint/0':222,'knee.paint/1':222},
            [[-.7,.4,1.9],[-4.2,-.6,1.5],[-7.2,-3,2.3]],'tunic.suit/0',{'33F204':{yaw:315.4}}),
        body('Cultist, arms up',43,cultistArmsUp,cultist,[[-.6,.4,1.8],[-4.1,-.6,1.4],[-7,-2.9,2.1]],'shirt.suit/0',{'33F197':{yaw:314.4}}),
        body('Gangster, arms out',67,gangsterArmsOut,gangster,[[1,.7,1.8],[.1,4.2,1.6],[-2.1,7.5,1.4]],'coat.suit/0',{'33F196':{yaw:320.8}}),
    ],
};
