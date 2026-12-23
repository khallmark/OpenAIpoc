// A low platform with a flat top and five lipped tiers, from
// models/source/tiered_plinths.py. The middle repeats on some maps, so each tile
// is its own piece. Units walk over it, so each top is at its record's height:
// 12.5 steps in the People Tubes, as drawn, and 15 in the Shopping Mall.
const pieces=(place,tags)=>['front','middle','back'].map((part,i)=>
    ({model:`tiered-plinth-${place}-${part}`,cells:{[tags[i]]:[0,0,0]},at:[12,12,0]}));

export default {
    name:'Tiered plinth',
    placed:30,
    copies:[...pieces('shop',['12F108','12F109','12F110']),...pieces('tubes',['35F172','35F173','35F174'])],
};
