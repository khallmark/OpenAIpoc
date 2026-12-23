// Bodies in the Recyclotorium's waste channels. Each is a person from the model
// library, posed to match the sprite by models/source/recycling_bodies.py.
const body=(name,placed,model,copies)=>({
    name, placed, model, copies:Object.entries(copies).map(([tag,copy])=>({cells:{[tag]:[0,0,0]},...copy})),
});

export default {
    runs:{33:'190:33F196-201 198:33F204-207'},
    kinds:[
        body('Crouched body in white',96,'body-white-crouched',{'33F198':{yaw:91.6},'33F199':{yaw:135.5,at:[12.34,11.73]}}),
        body('Crouched body in blue',147,'body-blue-crouched',{'33F205':{yaw:134.6},'33F206':{yaw:178.3,at:[11.73,11.84]}}),
        body('Crouched body in teal',53,'body-teal-crouched',{'33F207':{yaw:0}}),
        body('Body in white, one knee up',36,'body-white-knee-up',{'33F200':{yaw:309.9}}),
        body('Officer, one knee up',61,'body-officer-knee-up',{'33F201':{yaw:322}}),
        body('Officer, arms up',39,'body-officer-arms-up',{'33F204':{yaw:315.4}}),
        body('Cultist, arms up',43,'body-cultist-arms-up',{'33F197':{yaw:314.4}}),
        body('Gangster, arms out',67,'body-gangster-arms-out',{'33F196':{yaw:320.8}}),
    ],
};
