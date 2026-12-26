// Railings and wall panels of the X-COM base, from models/source/base_wall_panels.py. Each
// stands in place of its painted wall, and is drawn from the storey's own zero.
const kind=(name,placed,model,copies)=>({name,placed,model,wall:true,replaces:true,copies});
const one=n=>[{cells:{['37R'+n]:[0,0,0]},at:[12,12,0]}];
// One door is two tiles wide and two storeys high. Every quarter breaks by itself.
const door=[[76,0,0],[75,1,0],[77,0,1],[74,1,1]].map(([n,i,k])=>
    ({cells:{['37R'+n]:[0,0,0]},at:[24-24*i,12,-20*k],tile:[i,0,k],size:[2,1,2]}));

export default {
    runs:{37:'253:37R62 258:37R74-77 262:37R82-83 268:37R88-91'},
    kinds:[
        kind('Base railing',202,'base-railing',one(90)),
        kind('Base railing end, left',31,'base-railing-end-left',one(89)),
        kind('Base railing end, right',28,'base-railing-end-right',one(91)),
        kind('Base ramp truss',12,'base-ramp-truss',one(88)),
        kind('Base blast door',156,'base-blast-door',door),
        kind('Base banded cladding',31,'base-banded-cladding',one(62)),
        kind('Base window brace',8,'base-window-brace',one(83)),
        kind('Base store alcove',4,'base-store-alcove',one(82)),
    ],
};
