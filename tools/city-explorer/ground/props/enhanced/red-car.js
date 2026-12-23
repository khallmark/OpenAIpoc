// The city's own Stormdog, parked. It is as wide as the 2 tiles allow, which leaves
// it shorter than the 7 the maps give it, so the end tiles are partly empty. Two sets
// of sprites show the same car facing opposite ways: the nose points up the x axis in
// 12F170-183 and down it in 12F156-169.
const cells=last=>Object.fromEntries(Array.from({length:14},(_,i)=>[`12F${last-i}`,[i>>1,i&1,0]]));

export default {
    name:'Red car',
    placed:8,
    model:'stormdog',
    scale:9.1,
    // The model hangs around its middle. This stands its belly on the floor.
    copies:[{cells:cells(183),yaw:-90,at:[84,24,8.2]},{cells:cells(169),yaw:90,at:[84,24,8.2]}],
};
