export default {
    name:'Cantilever chair',
    surface:(key,ink)=>[234,31].includes(ink) ? 'chrome' : ink===41 ? 'matte' : 'leather',
};
