function slumTile(name,t){
 ids.add(t);
 return authored(`${name}-${t}`,{tile:(u,v)=>[8+80*(t%32)+u,8+64*(t>>5)+v]});
}
function fortress([[t]]){
 return slumTile('fortress',t);
}
function serviceRoof([[t]]){
 return slumTile('service-roof',t);
}
function louvers(){
 // The louver base uses the padded composite sheet.
 return authored('louvers-206',{tile:stack(206)});
}
function bandedTower([[t]]){
 return slumTile('banded-tower',t);
}
