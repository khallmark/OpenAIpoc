// What the crew and the hulls of the UFOs carry, from models/source/ufo_*.py.
// Every front points to +x until a copy turns it.

// Sprites in map order along one axis, on floor `z` and from tile `first`.
export const row=(axis,tags,z=0,[x,y]=[0,0])=>
    Object.fromEntries(tags.map((tag,i)=>[tag,axis==='x' ? [x+i,y,z] : [x,y+i,z]]));

const one=(tag,rest)=>({cells:{[tag]:[0,0,0]},...rest});
const each=(tags,rest)=>tags.map(tag=>one(tag,rest));
// Each list turns from +x to +y, -x and -y.
const turned=tags=>tags.map((tag,i)=>one(tag,{yaw:i*90}));

// Tubes, ramps and hull weapons start in the storey's slab, not on top of it.
const deep=(tag,model,yaw=0)=>one(tag,{model,yaw,at:[12,12,0]});
const tray=(tags,yaw,swaps={})=>({cells:Object.fromEntries(tags.map((tag,i)=>[tag,[i&1,i>>1,0]])),at:[24,24,0],yaw,swaps});
const ramp=(tags,yaw)=>({cells:row('y',tags),at:[12,24,0],yaw});
const launcher=(axis,yaw,low,high=[],first=0)=>({model:high.length ? 'ufo-bomb-launcher-open' : 'ufo-bomb-launcher',
    cells:{...row(axis,low),...row(axis,high,1,axis==='x' ? [first,0] : [0,first])},at:axis==='x' ? [48,12,0] : [12,48,0],yaw});

// The pair share the sprites of one row, and mirror each other.
const level=(z,...rows)=>Object.assign({},...rows.map((tags,y)=>row('x',tags.map(n=>`56F${n}`),z,[0,y])));
const north={
    ...level(1,[43,255,254],[241,237,233],[217,219,212],[218,220,211],[215,216,210],[214,213,209]),
    '56F44':[2,0,0],'56F246':[2,1,0],'56F229':[0,2,0],'56F228':[1,2,0],'56F227':[2,2,0],
    '56F248':[[0,3,0],[2,3,0],[0,4,0],[2,4,0]],'56F223':[0,5,0],'56F221':[2,5,0],
};
const south={
    ...level(1,[244,240,236],[243,239,235],[242,238,234],[241,237,233],[232,231,230]),
    '56F252':[1,0,0],'56F249':[2,0,0],'56F248':[2,1,0],'56F247':[2,2,0],'56F246':[2,3,0],
    '56F251':[0,4,0],'56F250':[1,4,0],'56F245':[2,4,0],
};

export default [
    {name:'Bone stand',placed:306,model:'ufo-bone-stand',copies:[
        ...each(['51F189','52F189']),...each(['52F188','53F190','57F155'],{model:'ufo-bone-stand-heavy'})]},
    {name:'Bone rail',placed:57,model:'ufo-bone-rail',copies:[one('51F179',{at:[12,3]}),one('51F178',{at:[3,12],yaw:90})]},
    {name:'Bone rack pad',placed:120,model:'ufo-bone-rack-pad',copies:turned(['54F189','54F187','54F186','54F188'])},
    {name:'Horned rack corner',placed:29,model:'ufo-bone-rack-corner',copies:turned(['54F183','54F182','54F185','54F184'])},
    {name:'Bone stool',placed:8,model:'ufo-bone-stool',copies:[one('56F167')]},
    {name:'Bone pillar',placed:4,model:'ufo-bone-pillar',copies:[{cells:{'58F174':[0,0,0],'58F173':[0,0,1]}}]},
    {name:'Eyed console',placed:132,model:'ufo-eyed-console',copies:[
        ...turned(['51F163','51F166','51F164','51F165']),...turned(['52F163','52F166','52F164','52F165'])]},
    {name:'Alien pod chair',placed:106,model:'ufo-pod-chair',copies:turned(['51F159','51F161','51F162','51F160'])},
    {name:'Smoked egg',placed:258,model:'ufo-smoked-egg',copies:each(['51F190','52F190','53F192','54F192'])},
    {name:'Burning wreckage',placed:89,model:'ufo-burning-wreckage',copies:[one('51F25')]},
    {name:'Broken people tube',placed:182,copies:[
        deep('51F210','ufo-tube-foot'),deep('51F209','ufo-tube-foot',180),deep('51F207','ufo-tube-side'),deep('51F208','ufo-tube-side',180),
        deep('51F205','ufo-tube-crown'),deep('51F206','ufo-tube-floor'),deep('57F211','ufo-tube-foot-teal',90),deep('57F210','ufo-tube-foot-teal',270)]},
    {name:'Slatted ramp',placed:8,model:'ufo-slatted-ramp',copies:[ramp(['57F215','57F216'],0),ramp(['57F214','57F213'],180)]},
    // UFO 7 has its own version of some missile box sprites.
    {name:'Roof missile box',placed:100,model:'ufo-roof-missile-box',copies:[
        tray(['53F207','53F205','53F206','53F204'],0,{'57F191':'53F204'}),
        tray(['53F203','53F202','53F221','53F201'],90),
        tray(['53F200','53F198','53F199','53F197'],180,{'57F185':'53F198','57F186':'53F199'}),
        tray(['53F196','53F194','53F195','53F193'],270,{'57F183':'53F196','57F181':'53F194','57F182':'53F195','57F180':'53F193'})]},
    {name:'Hull bomb launcher',placed:34,copies:[
        launcher('x',180,['55F219','55F218','55F217','55F216']),
        {...launcher('x',0,['55F211','55F210','55F209','55F208']),swaps:{'58F222':'55F211','58F221':'55F210','58F220':'55F209'}},
        launcher('y',270,['55F237','55F236','55F235','55F234'],['55F233','55F232','55F231'],1),
        launcher('y',90,['55F251','55F250','55F249','55F248'],['55F247','55F246','55F245']),
        launcher('x',0,['58F229','58F228','58F227','58F226'],['58F225','58F224','58F223'])]},
    // Some low tiles on the far side are missing.
    {name:'Missile gantry',placed:2,trim:.21,copies:[
        {cells:north,model:'ufo-missile-gantry',at:[36,72,0]},{cells:south,model:'ufo-missile-gantry-short',at:[36,60,0],yaw:180}]},
];
