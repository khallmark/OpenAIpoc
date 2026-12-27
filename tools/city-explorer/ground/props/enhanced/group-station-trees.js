// Trees, columns and bushes of the People Tubes stations, from models/source/station_trees.py.
// Each stands off the middle of its tile, as its sprite does. Trees and columns run from
// storey to storey, so a stack leaves no gap.
const one=(tag,model,x,y,yaw=0)=>({cells:{[tag]:[0,0,0]},model,at:[x,y,0],yaw});

export default {
    runs:{35:'245:35F155-162'},
    kinds:[
        {name:'Station tree',placed:102,copies:[one('35F155','station-tree-wide',13.75,10.25),one('35F157','station-tree-slim',10.25,13.75)]},
        // Tops stand on the storey below, without a floor.
        {name:'Station tree top',placed:119,hangs:true,copies:[one('35F156','station-tree-wide-top',13.75,10.25),one('35F158','station-tree-slim-top',10.25,13.75)]},
        {name:'Station column',placed:16,copies:[one('35F159','station-column',10.75,13.25)]},
        {name:'Station column top',placed:11,hangs:true,copies:[one('35F160','station-column-top',10.75,13.25)]},
        {name:'Station bush',placed:15,copies:[one('35F161','station-bush',9.75,14.25),one('35F162','station-bush',10.75,13.25,180)]},
    ],
};
