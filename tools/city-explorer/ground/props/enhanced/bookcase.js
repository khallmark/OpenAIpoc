export default {
    name:'Bookcase',
    surface:key=>typeof key!=='string' ? (key===66 ? 'matte' : 'wood') : /label|page/.test(key) ? 'paper' : 'leather',
};
