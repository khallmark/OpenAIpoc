export default {
    name:'Sculpture',
    surface:(key,ink)=>typeof key==='string' || ink===132 ? 'marble' : [169,249,176,203,182].includes(ink) ? ['gold',176] : ['glaze',242],
};
