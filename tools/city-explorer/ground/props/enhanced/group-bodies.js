// Bodies in the Recyclotorium's waste channels. Each is a person from the model
// library, posed to match the sprite by models/source/recycling_bodies.py. The sprites are drawn
// 1.39 times larger than the people who walk around, so the bodies are too. Each lies
// where its sprite does, which is partly over the edge of its tile.
const body=(name,placed,model,copies)=>({
    name, placed, model, scale:1.39, over:16, copies:Object.entries(copies).map(([tag,copy])=>({cells:{[tag]:[0,0,0]},...copy})),
});

export default {
    runs:{33:'190:33F196-201 198:33F204-207'},
    kinds:[
        body('Crouched body in white',96,'body-white-crouched',{'33F198':{yaw:91.6,at:[17.2,16.2]},'33F199':{yaw:135.5,at:[19.1,17.4]}}),
        body('Crouched body in blue',147,'body-blue-crouched',{'33F205':{yaw:134.6,at:[19.4,17.1]},'33F206':{yaw:178.3,at:[19.5,18.5]}}),
        body('Crouched body in teal',53,'body-teal-crouched',{'33F207':{yaw:0,at:[13.6,12.4]}}),
        body('Body in white, one knee up',36,'body-white-knee-up',{'33F200':{yaw:309.9,at:[13.9,16.1]}}),
        body('Officer, one knee up',61,'body-officer-knee-up',{'33F201':{yaw:322,at:[12.8,15.8]}}),
        body('Officer, arms up',39,'body-officer-arms-up',{'33F204':{yaw:315.4,at:[10.9,14.1]}}),
        body('Cultist, arms up',43,'body-cultist-arms-up',{'33F197':{yaw:314.4,at:[11.1,14.4]}}),
        body('Gangster, arms out',67,'body-gangster-arms-out',{'33F196':{yaw:320.8,at:[14.5,14.5]}}),
    ],
};
