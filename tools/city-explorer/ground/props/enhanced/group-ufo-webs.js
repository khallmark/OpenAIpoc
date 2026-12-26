// Webs of flesh between the rooms of crashed UFOs, from models/source/ufo_webs.py.
// Each takes the place of its wall, in the wall's own slot and from the storey's zero.
const web=(tag,model)=>({model,cells:{[tag]:[0,0,0]},at:[12,12,0]});

export default {
    runs:{53:'60:53L16-21 90:53R16-17',54:'81:53L16-17 83:53L20-21 107:53R16-17',55:'49:53L16-17 51:53L20-21 82:53R16-17',
        56:'60:53L16-17 62:53L20-21 84:53R16-17',58:'105:53L16-21 133:53R16-17'},
    kinds:[{name:'Flesh web',placed:340,wall:true,replaces:true,hangs:true,dull:true,copies:[
        web('53L16','ufo-web-dim'),web('53L17','ufo-web-dim-arch'),web('53L18','ufo-web-torn'),web('53L19','ufo-web-thin'),
        web('53L20','ufo-web-heavy'),web('53L21','ufo-web-dark'),web('53R16','ufo-web-lit'),web('53R17','ufo-web-lit-ring'),
    ]}],
};
