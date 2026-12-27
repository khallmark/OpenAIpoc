// Girders, power columns and wall fittings of an X-COM base. Its models, from
// models/source/base_girders.py, base_power_columns.py and base_wall_lamps.py, are
// drawn from the storey's own zero.
const singles=(turns,more)=>Object.entries(turns).map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},at:[12,12,0],yaw,...more}));

export default {
    runs:{37:'119:37L15 148:37L48 193:37L108-109 204:37R6 241:37R50 284:37F11-18'},
    kinds:[
        {name:'Base girder',placed:498,model:'base-girder',copies:singles({'37F12':0,'37F11':90})},
        {name:'Base girder bracket',placed:192,model:'base-girder-bracket',copies:singles({'37F14':0,'37F15':90,'37F16':180,'37F13':-90})},
        {name:'Base power column',placed:238,model:'base-column',copies:[...singles({'37F17':0}),...singles({'37F18':0},{model:'base-column-striped'})]},
        {name:'Base tube lamp',placed:320,wall:true,model:'base-tube-lamp',copies:singles({'37R6':0,'37L15':-90})},
        {name:'Base rail post',placed:5,wall:true,model:'base-rail-clasps',copies:singles({'37L108':0,'37L109':0})},
        // It sits off the middle of its wall, always toward the same corner.
        {name:'Base uplight',placed:49,wall:true,model:'base-uplight',copies:[
            {cells:{'37R50':[0,0,0]},at:[14.2,12,0]},{cells:{'37L48':[0,0,0]},at:[12,14.2,0],yaw:-90}]},
    ],
};
