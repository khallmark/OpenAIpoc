// Fittings on the right-hand walls of the X-COM base, from models/source/base_friezes.py,
// base_columns.py and base_wall_gear.py. The wall stays as painted. A model fills
// its tile from the storey's own zero, and its back stands at the wall's face, 3 steps in.
const on=models=>Object.entries(models).map(([n,model])=>({model:'base-'+model,cells:{['37R'+n]:[0,0,0]},at:[12,15,0]}));

export default {
    runs:{37:'212:37R14-15 219:37R22 228:37R35 235:37R44-45 238:37R47-48 242:37R51 244:37R53 246:37R55-59 252:37R61'},
    kinds:[
        {name:'Base cornice',placed:75,wall:true,hangs:true,copies:on({58:'cornice',61:'cornice-end-left',59:'cornice-end-right'})},
        {name:'Base frieze',placed:69,wall:true,hangs:true,copies:on({53:'frieze-falling',57:'frieze-rising',56:'frieze-pilaster',55:'frieze-lantern'})},
        {name:'Base column',placed:63,wall:true,hangs:true,copies:on({44:'column-strut',45:'column-grille',47:'column-hoop',48:'column-drum',51:'column-lamp'})},
        {name:'Base ribbed guard',placed:24,wall:true,hangs:true,copies:on({14:'guard-middle',15:'guard-end-right'})},
        {name:'Base twin tube lamps',placed:14,wall:true,hangs:true,copies:on({22:'twin-tube-lamps'})},
        {name:'Base wall fins',placed:4,wall:true,hangs:true,copies:on({35:'wall-fins'})},
    ],
};
