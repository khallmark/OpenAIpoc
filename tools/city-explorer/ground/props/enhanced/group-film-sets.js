// Film studio sets, drawn from the library models that models/source/film_*.py build.
const one=(tag,copy)=>({cells:{[`50F${tag}`]:[0,0,0]},...copy});
const tags=(first,last,skip=[])=>Array.from({length:last-first+1},(_,i)=>first+i).filter(tag=>!skip.includes(tag));

// The landmark stands on a board of three by three tiles. Section 04 leaves out the
// rear row or a single tile of some boards, but never the front two on the right.
const board=x=>({'50F140':[x+2,2,0],'50F141':[x+1,2,0],'50F142':[x+2,1,0],'50F143':[x,1,0],'50F144':[x+1,0,0],
    '50F147':[[x,0,0],[x+1,1,0],[x,2,0]],'50F148':[x+2,0,0]});
const optional=['50F143','50F144','50F147','50F148'];

export default {
    // The atlas holds two drawings of 50F183.
    runs:{50:'276:50F140-148 291:50F159-183 316:50F183 317:50F185-190 323:50F192-193 326:50F195-200 337:50F206-207 '+
        '342:50F225-233 352:50F235-236 355:50F239-255'},
    kinds:[
        {name:'Film model landmark',placed:9,copies:[
            // The monster hangs over the edge of the table, so this one is four tiles wide.
            {model:'film-landmark-monster-corner',cells:{...board(1),'50F145':[1,0,1],'50F146':[0,0,1]},optional},
            {model:'film-landmark-monster',cells:{...board(0),'50F145':[1,1,1],'50F146':[0,1,1]},optional},
            {model:'film-landmark',cells:board(0),optional},
        ]},
        {name:'Film model city table',placed:291,copies:tags(159,179).map(tag=>one(tag,{model:`film-city-table-${tag}`}))},
        // The table reaches the next floor, so the blocks stand at height 0.
        {name:'Film model city block',placed:62,copies:tags(180,193,[184,191]).map(tag=>one(tag,{model:`film-city-block-${tag}`,at:[12,12,0]}))},
        // Section 08 swaps the tiles beside the tail.
        {name:'Film grand piano',placed:4,model:'film-grand-piano',copies:[{
            cells:{'50F199':[0,0,0],'50F198':[0,1,0],'50F197':[1,1,0],'50F196':[0,2,0],'50F195':[1,2,0]},
            swaps:{'50F197':'50F199','50F199':'50F197'}}]},
        {name:'Film lighting truss',placed:144,model:'film-truss-spotlight',copies:[one(200)]},
        {name:'Film cot',placed:7,model:'film-cot',copies:[one(206)]},
        {name:'Film prop bench',placed:12,model:'film-prop-bench',copies:[one(207)]},
        {name:'Film studio lamp',placed:44,copies:[
            one(225,{model:'film-lamp-round'}),one(229,{model:'film-lamp-round',yaw:-90}),
            one(235,{model:'film-lamp-boxy',yaw:-90}),one(236,{model:'film-lamp-boxy'})]},
        {name:'Film camera',placed:64,copies:[
            one(226,{model:'film-camera-rear-arm'}),one(227,{model:'film-camera-front-arm',yaw:90}),
            one(228,{model:'film-camera-front-arm',yaw:-135}),one(233,{model:'film-camera-tripod'})]},
        {name:'Film equipment trunk',placed:84,copies:[
            one(230,{model:'film-trunk-tall',yaw:-28}),one(231,{model:'film-trunk-dark',yaw:-4,at:[12,16]}),one(232,{model:'film-trunk-square',yaw:8,at:[12,15]})]},
        // Most files hold the place in the tile. Four were turned or sized unlike their sprites.
        {name:'Film curio',placed:56,copies:Object.entries({soldier:{},hovercraft:{yaw:-30,at:[11.5,12.5]},satellite:{},airliner:{},star:{},box:{},
            slipper:{yaw:-30,scale:1.25,at:[12,14.2]},bear:{},wig:{},insect:{yaw:150,scale:1.1,at:[18,14]},puppet:{yaw:-20,scale:1.4,at:[14,17]}})
            .map(([name,pose],i)=>one(239+i,{model:`film-curio-${name}`,...pose}))},
        // The maps pair any head with any stand, one floor below it.
        {name:'Film wind machine',placed:18,model:'film-wind-machine-head',copies:[[250,0],[252,-90],[254,180]].map(([tag,yaw])=>one(tag,{yaw,at:[12,12,0]}))},
        {name:'Film wind machine stand',placed:17,model:'film-wind-machine-stand',copies:[one(251),one(253),one(255,{yaw:40})]},
    ],
};
