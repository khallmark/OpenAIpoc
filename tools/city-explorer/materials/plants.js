// Lawns, crops, hedges, trees, and the soil under them. See index.js.
// Bare earth has the finish of stone: dull, dry and gritty.
export default {
    finish: {foliage: [.92,.01,0,.08], leaf: [.42,.05,0,.12]},
    grain: {
        // Tufts, with single blades between them. The art already paints the flecks. A
        // tuft is wide enough to stay longer than near, until it is two pixels across.
        foliage: `
        at=mat3(p*.5,p*2.1,vec3(0.));
        shows=vec3(1.-smoothstep(1.,2.2,wide),near,0.);`
    },
    detail: {
        foliage: `
        paint*=1.+.24*(grain.x-.5)*shows.x+.24*(grain.y-.5)*near;`
    },
    inks: {foliage: '41-51 160-171'},
    ground: {
        // Lawns, turf, playing fields and flower beds, then hedges, bushes and trees.
        'foliage':'04G30 04G33 04G78 07G10-13 07G23 07G25 07G35-39 07G42-45 07G104-106 10G47-52 10G54 11G44-45 '+
            '12G102-106 15G2-5 15G8 18G1 18G3-4 28G59 28G63-64 35G76-79 51G22 51G25 51G38-40 51G106-109 52G107 52G109 '+
            '11F167 35F155-166 35F168-171 50F89-90 51F74-79 57F57-62',
        // Golf bunkers. Their sand shares its yellow with the lawn.
        'foliage 6:stone':'07G1-8 07G31-34',
        // Crops stand in a bed of earth.
        'foliage 3:stone 4:stone 7:stone 10:stone':'18G14-29',
        // Banks and hills, with earth on the cut sides.
        'foliage 1:stone 2:stone 3:stone 4:stone 5:stone 7:stone 10:stone 11:stone 15:stone':'07F159-174 07F178-185',
        'foliage 1:stone 2:stone 3:stone 5:stone 7:stone 11:stone 15:stone':'51F119-142',
        // Lawn that ends at a road.
        'foliage 1:stone 2:stone 3:stone 4:stone 15:stone':'28G11 28G17-18 28G22',
        // Bare earth, and earth that the grass has started to cover.
        'stone':'18G9-10 18G12-13',
        'stone 4:foliage 8:foliage 9:foliage':'28G66 51G1-4 51G18-21 51G110-111 52G1-4 52G112-113 52G115 52G117 53G19 55G1-3 56G1-2'
    },
    city: {
        // Lawns and slopes over bare soil.
        'foliage 75-87:stone 123:stone 143-147:stone':'2-12 60-71 171 952',
        // Rough open ground: grass between bare earth and rock.
        'foliage 25-27:stone 56:stone 75-87:stone 107-123:stone 142-147:stone 191-195:stone':'169-170 172-176',
        // Woods, and parks with paths, a pond and a statue. Trunks are wood.
        'foliage 25-27:wood 86-87:wood':'98-109',
        'foliage 19-26:steel 86-87:wood 129-134:glaze 136-147:stone':'94-97 plants'
    }
};
