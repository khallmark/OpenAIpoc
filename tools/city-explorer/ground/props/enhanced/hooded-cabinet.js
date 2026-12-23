// The hooded arcade cabinet of arcade.js, in tilesets where vanilla has no shape
// for it. The People Tubes paint theirs blue all over.
import arcade from './arcade.js';

const build=k=>arcade.build(k,'hooded');
const blue={98:100,103:100,117:201,135:201,179:201};

export const hoodedCabinet={
    name:'Hooded cabinet',
    placed:3,
    copies:[{cells:{'05F157':[0,0,0]},at:[14.5,16.5]}],
    surface:arcade.surface,
    build,
};
export const blueCabinet={
    name:'Blue hooded cabinet',
    placed:6,
    copies:[{cells:{'35F186':[0,0,0]},at:[14.5,16.5],yaw:270},{cells:{'35F187':[0,0,0]},at:[14.5,16.5]}],
    surface:(key,ink)=>blue[ink] ? ['paint',blue[ink]] : arcade.surface(key,ink),
    build,
};
