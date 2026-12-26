// Framed pictures on walls. The wall stays as painted, and each frame covers the
// painted one. A model hangs its frames at their places on a left wall. The right
// walls show the same pictures the other way round, so they mirror it.
const on=tags=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},at:[3,12,0],mirrored:tag[2]==='R'}));
const kind=(name,placed,model,tags)=>({name,placed,wall:true,hangs:true,model,copies:on(tags)});

export default {
    runs:{6:'95:06L50-51 98:06L54 99:06L51 109:06L72 195:06R78-81',15:'58:15L9',36:'28:06L54 29:36L30 71:06R80 72:06R78'},
    kinds:[
        kind('Small wall picture',12,'wall-picture-small','06L50 06R78'),
        kind('Pair of small wall pictures',6,'wall-picture-small-pair','06L51 06R79'),
        kind('Wide wall picture',16,'wall-picture-wide','06L54 06R80'),
        kind('Tall and small wall pictures',7,'wall-picture-tall-small','36L30 06R81'),
        kind('Grand wall portrait',2,'wall-picture-grand','06L72'),
        kind('Painted wall hanging',10,'wall-picture-scroll','15L9')
    ],
};
