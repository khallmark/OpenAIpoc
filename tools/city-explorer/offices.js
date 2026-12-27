// Keep the single-cell matchers in buildings.js and districts.js. Roofs use
// a padded sheet, while recessed windows sample the original tile directly.
function littleRoof([[t]]){
 return authored(`office-${t}`,{sheet:stack(t)});
}
const cornerBays=littleRoof,octagon=littleRoof;

function storey([[t]]){
 ids.add(t);
 return authored(`office-${t}`,{tile:(u,v)=>[8+80*(t%32)+u,8+64*(t>>5)+v]});
}
const cornerOffice=storey;
// A node named tile-951 stands wherever part 951 does, without an entry in any list.
function ownTile([[t]]){
 ids.add(t);
 return authored(`tile-${t}`,{tile:(u,v)=>[8+80*(t%32)+u,8+64*(t>>5)+v]});
}

function officeInk([[t]]){
 return authored(`office-${t}`);
}
const trestle=officeInk,storefront=officeInk,piers=officeInk,gallery=officeInk;

function officeBase(rows){
 return rows[0][0]===162?storey(rows):officeInk(rows);
}
