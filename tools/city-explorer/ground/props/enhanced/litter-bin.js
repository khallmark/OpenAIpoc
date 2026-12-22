export default {
    name:'Litter bin',
    surface:(key,ink)=>key==='flap' ? 'matte' : [159,169].includes(ink) ? 'gold' : [9,10].includes(ink) ? 'paint' : 'steel',
};
