// Fences of tall posts with thin rails, from models/source/scaffold_fences.py. A fence
// stands at one edge of its tile, and the model has it at the back. The maps have one
// sprite for a fence on the floor and one for the storey above, which share a file. Posts
// go on through the floor (`hangs`), or each storey would darken toward its foot.
const back=0, right=90, front=180, left=-90;
const along=(model,edges)=>Object.entries(edges).flatMap(([yaw,tags])=>tags.split(' ').map(tag=>({model,cells:{[tag]:[0,0,0]},yaw:Number(yaw)})));

export default {
    runs:{
        5:'142:05F2-7',
        10:'203:10F4-9 209:10F11-12 211:10F16-18 214:10F20-22',
        28:'279:28F40-49',
    },
    kinds:[
        {name:'Log fence',placed:15,hangs:true,copies:along('log-fence',{[back]:'05F5',[right]:'05F7',[front]:'05F6',[left]:'05F4'})},
        {name:'Log frame',placed:102,hangs:true,copies:along('log-frame',{[back]:'05F2 05F3'})},
        {name:'Column pair',placed:40,hangs:true,copies:along('column-pair',{[back]:'10F5 10F9',[right]:'10F7 10F11',[front]:'10F6 10F12',[left]:'10F4 10F8'})},
        {name:'Column fence',placed:64,hangs:true,copies:along('column-fence',{[back]:'10F16 10F20',[right]:'10F18 10F22',[front]:'10F17 10F21'})},
        {name:'Timber fence',placed:113,hangs:true,copies:[
            ...along('timber-fence',{[back]:'28F43 28F47',[front]:'28F44 28F48'}),
            // The sprites have the rails two steps lower here.
            ...along('timber-fence-low',{[right]:'28F45 28F49',[left]:'28F42 28F46'}),
        ]},
        {name:'Slum timber frame',placed:6,hangs:true,copies:along('slum-timber-frame',{[back]:'28F40 28F41'})},
    ],
};
