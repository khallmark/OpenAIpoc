// Map parts that stand alone: rubble, sheds, road legs and single odd parts. Each
// has a node of its own in the City's GLB models, named after its number there.
for(let p=0;p<layout.length;p++){
 const t=layout[p],name=`scenery-${t}`;
 if(!t||replaced.has(p)||!parts.has(name))continue;
 if(!patterns.has(name)){
  ids.add(t);
  patterns.set(name,clad(authored(name,{tile:(u,v)=>[8+80*(t%32)+u,8+64*(t>>5)+v]})));
 }
 place(patterns.get(name),p);
}
