// Tube rails and the piers they bow around, on the walls of the Temple of Sirius, from
// models/source/temple_pipework.py. The wall stays as painted behind them. A right wall
// has the picture of a left one with across and down traded.
// Three piers are painted on a block 8 deep. `behind` names a plain wall, 3 deep like
// the walls beside them, to draw in its place.
const behind={'36L69':'36L54','36R51':'36R52','36R53':'36R52'};
const on=(left,right)=>[{cells:{[left]:[0,0,0]},behind:behind[left]},{cells:{[right]:[0,0,0]},behind:behind[right],mirrored:true}];

export default {
    runs:{36:'32:36L53-55 45:36L69 73:36R51-54'},
    kinds:[
        {name:'Temple double rail',placed:1040,wall:true,model:'temple-rail-double',copies:on('36L54','36R52')},
        {name:'Temple single rail',placed:527,wall:true,model:'temple-rail-single',copies:on('36L55','36R54')},
        {name:'Temple pier',placed:1129,wall:true,model:'temple-pier',copies:on('36L53','36R51')},
        {name:'Temple pier capital',placed:543,wall:true,model:'temple-pier-capital',copies:on('36L69','36R53')}
    ],
};
