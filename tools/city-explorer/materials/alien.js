// The ground and the life of the Alien Dimension. Its models name these themselves,
// see material in ../alien/shapes.mjs, so no picture or ink maps to them. See index.js.
export default {
    finish: {basalt: [.62,.05,0,0], magma: [.6,.04,0,0], crystal: [.17,.2,0,0], flesh: [.5,.07,0,.34], fungus: [.6,.03,0,.22]},
    detail: {
        basalt: `
        // Pitted stone with damp patches that catch the light.
        float pits=grain3(p*.8)*.55+grain3(p*2.7)*.45-.5, damp=smoothstep(.52,.72,grain3(p*.055));
        paint*=(1.+.5*pits*near)*mix(1.,.74,damp);
        m.x=mix(m.x,.24,damp)+.3*pits*near;
        m.y+=.09*damp;`,
        crystal: `
        // Cloudy inside, clear at the skin.
        paint*=.84+.34*grain3(p*.32+n*3.);`,
        flesh: `
        // Wet skin over a net of veins.
        float vein=abs(grain3(p*.42)-.5), pores=grain3(p*2.3)-.5;
        paint*=mix(.7,1.,smoothstep(0.,.07,vein))*(1.+.16*pores*near);
        m.x+=.14*pores*near;`,
        fungus: `
        paint*=1.+.22*(grain3(p*1.6)-.5)*near;`
    }
};
