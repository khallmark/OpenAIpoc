// Window panes, domes and glazed tiles. Ordinary glass is smooth, and only a painted
// frame interrupts it. See index.js.
// The inks of glazing inside a City picture.
export const trim = '6-11:glass 124-135:glass 224-229:glass';
export default {
    finish: {glass: [.03,.26,0,0], glaze: [.05,.2,0,0]},
    inks: {glass: '6-11 124-135 224-229'},
    ground: {
        'glass':'15F31-34 15L78 15R61',
        'glass/paint 6:glass':'02L36-37 02L56-57 02R36-37',
        'glaze':'15G41'
    }
};
