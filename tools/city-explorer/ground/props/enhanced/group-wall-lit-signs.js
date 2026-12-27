// The gilt rail on top of the glass around the Senate's stairwells. These sprites were
// listed as lit signs, but nothing in them shines. The rail hides the painted one, and
// the map still draws the glass below it. `over` lets its back pass the glass, and its
// far end turn the corner to a rail that starts in another tile. The right wall mirrors
// the left one. It sits a hair inside, so that no two faces share a plane at a corner.
// Both stand .15 behind the wall, or its paint shows through their backs from afar.
export default {
    runs:{1:'115:01L50 154:01R35'},
    kinds:[
        {name:'Gallery rail',model:'wall-lit-sign-gallery-rail',placed:320,wall:true,hangs:true,over:3.1,copies:[
            {cells:{'01L50':[0,0,0]},at:[-.15,12,0]},
            {cells:{'01R35':[0,0,0]},at:[-.17,11.98,-.02],mirrored:true}
        ]}
    ],
};
