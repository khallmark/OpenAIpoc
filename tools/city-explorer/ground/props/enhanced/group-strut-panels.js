// The strut panels of the factories, the warehouses and the works, from
// models/source/strut_panels.py. The file is a board of samples: a column for each
// colour, and a row each for the lower panel with feet, once for right walls and once for
// left ones, the lower panel without feet and the upper one. Each wall sprite draws one
// tile of it.
const colours=['rust','blue','grey','red','teal','green','olive','navy','cobalt','amber','yellow'];
const rows=['feet R','feet L','plain','upper'], forms=['feet','plain','upper'];

// Where the panels stand on the board. The first one is at its origin.
const APART=30;
// Two walls that meet in a corner share the plane of their tops, so left ones lie lower.
const HAIR=.004;
// A panel lies along its tile's edge, and its back stands out by half a step.
const over=1;
const panel=(tag,colour,form)=>{
    const across=APART*colours.indexOf(colour), down=APART*rows.indexOf(form==='feet' ? `feet ${tag[2]}` : form);
    // A quarter turn points the front of a left wall, and the rows of the board, along x.
    return {cells:{[tag]:[0,0,0]},tile:[0,0,0],over,...(tag[2]==='L' ? {yaw:-90,at:[-down,12+across,-HAIR]} : {at:[12-across,-down,0]})};
};

// The first of three sprites on each side, in the order of the rows, and their colours.
// 23L32 is no panel.
const sets=[['19L17','19R17','rust'],['20L17','20R17','blue'],['21L32','21R32','grey'],['22L31','22R32','red'],['23L32','23R32','teal'],
    ['25L29','25R30','green'],['26L29','26R31','navy','cobalt'],['30L33','30R33','amber','yellow'],['33L28','33R27','olive']];
const skipped=['23L32'];
const all=form=>sets.flatMap(([left,right,colour,lit=colour])=>[[left,colour],[right,lit]].map(([first,colour])=>
    [first.slice(0,3)+(Number(first.slice(3))+forms.indexOf(form)),colour])).filter(([tag])=>!skipped.includes(tag)).map(([tag,colour])=>panel(tag,colour,form));

export default {
    runs:{
        19:'54:19L17-19 87:19R17-19',
        20:'53:20L17-19 85:20R17-19',
        21:'62:21L32-34 107:21R32-34',
        22:'64:22L31-33 111:22R32-34',
        23:'63:23L33-34 108:23R32-34',
        25:'54:25L29-31 84:25R30-32',
        26:'43:26L29-31 82:26R31-33',
        27:'69:21L32-34 125:21R32 126:21R34 127:21R33',
        30:'27:30L33-35 48:30R33-35',
        33:'41:33L28-30 63:33R27-29',
    },
    kinds:[
        {name:'Strut panel with feet',placed:10496,fence:true,over,model:'strut-panels',copies:all('feet')},
        // Most of these stand on another panel, where no floor darkens their lower edge.
        {name:'Strut panel',placed:28070,fence:true,over,hangs:true,model:'strut-panels',copies:[...all('plain'),...all('upper')]},
    ],
};
