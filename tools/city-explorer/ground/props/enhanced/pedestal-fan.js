export default {
    name:'Pedestal fan',
    surface:(key,ink)=>key==='metal' ? (ink===232 ? 'chrome' : 'paint') : key==='blade' ? 'plastic' : key==='badge' ? 'glaze' : 'matte',
};
