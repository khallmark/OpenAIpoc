// Missiles and ordnance, from models/source/arms_factory_missiles.py.
const kind=(name,placed,copies,shared)=>({name,placed,
    copies:Object.entries(copies).map(([tag,copy])=>({cells:{[tag]:[0,0,0]},...shared,...copy}))});
// The maps stack the stages of the tall missiles in several orders. An upper
// stage starts at the storey's zero, so that it meets the stage below it.
const stage=(name,placed,copies)=>({...kind(name,placed,copies,{at:[12,12,0]}),hangs:true});

export default {
    runs:{22:'227:22F114-119 233:22F122-129'},
    kinds:[
        kind('Spring-fin missile',32,{'22F114':{model:'spring-fin-missile-open'},'22F115':{model:'spring-fin-missile-folded'}}),
        kind('Swept-fin missile',47,{
            '22F116':{model:'swept-fin-missile-amber',yaw:90},'22F117':{model:'swept-fin-missile-amber'},
            '22F118':{model:'swept-fin-missile-red',yaw:90},'22F119':{model:'swept-fin-missile-red'},
        }),
        kind('Missile booster',126,{'22F122':{model:'justice-factory-booster'},'22F124':{model:'retribution-factory-booster'}}),
        stage('Missile stage',62,{'22F126':{model:'retribution-factory-stage'},'22F128':{model:'retribution-factory-plumbed-stage'}}),
        stage('Missile warhead',84,{'22F123':{model:'justice-factory-warhead'},'22F125':{model:'retribution-factory-warhead'}}),
        stage('Missile guidance core',59,{'22F127':{model:'missile-guidance-core'},'22F129':{model:'missile-guidance-core-wired'}}),
    ],
};
