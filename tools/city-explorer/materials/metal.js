// Steel, chrome, gold and brass. See index.js.
export default {
    finish: {steel: [.38,.42,1,0], chrome: [.1,.62,1,0], gold: [.24,.55,1,0]},
    detail: {
        steel: `
        // Brushed along the sheet.
        vec2 brush=vec2(p.x+p.y,abs(n.z)>.7 ? p.x-p.y : p.z);
        float hair=grain2(brush*vec2(.35,9.))*.6+grain2(brush*vec2(1.1,23.))*.4-.5;
        paint*=1.+.1*hair*near;
        m.x+=.25*hair*near;`
    },
    inks: {steel: '20-27', gold: '65-75'},
    ground: {
        'steel':'01F96 01G5 02F221 02F223 02G9 02L41-43 02R41-43 10F2'
    },
    city: {
        'steel 28-39:paint 178-183:paint 76-87:stone 136-147:stone':'132-133'
    }
};
