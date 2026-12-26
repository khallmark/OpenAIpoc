// Railings of the park, the offices and gray stairs, from models/source/open_railings.py.
// They stand as in group-railings.js: along x on the middle of their tile's edge, one step
// in, so that the ends meet the next railing's.
const rails=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>
    ({model,cells:{[tag]:[0,0,0]},yaw,at:tag[2]==='L' ? [1,13,0] : [13,1,0]}));

export default {
    runs:{
        6:'94:06L48 141:06L158-160 207:06R113-116',
        10:'104:10L28',
        11:'53:11L31 92:11R27',
        20:'57:10L28 58:10L28',
        21:'45:21L13 78:10L28',
        22:'50:06L159',
        26:'54:10L28',
        27:'73:06L158-160 134:06R114',
        30:'24:21L13 25:10L28',
        33:'36:10L28',
        50:'109:10L28',
    },
    kinds:[
        // The knobs of its end posts reach furthest past the tile.
        {name:'Park fence',placed:1023,fence:true,over:3,copies:rails('park-fence',{'11L31':90,'11R27':0})},
        {name:'Office railing',placed:232,fence:true,over:2,copies:rails('office-railing',{'06L48':90,'06R113':0})},
        // They climb along y at 90 and come down along x at 180.
        {name:'Gray stair railing',placed:234,fence:true,over:2,copies:[
            ...rails('gray-railing-stairs',{'06L160':90,'06R116':180}),
            ...rails('gray-railing-stairs-below',{'06L159':90,'06R115':180}),
            ...rails('gray-railing-stairs-above',{'06L158':90,'06R114':180}),
        ]},
        // Two more prints of 02L10, the blue railing where it comes up through a floor. 21L13 is
        // painted two steps lower, but the level railing that goes on from it is not.
        {name:'Deck railing from below',placed:150,fence:true,over:2,copies:rails('deck-railing-stairs-above',{'10L28':90,'21L13':90})},
    ],
};
