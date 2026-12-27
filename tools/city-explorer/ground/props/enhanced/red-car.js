// It has the Stormdog's shape, but fills the 7 tiles that the maps give it. Two sets
// of sprites show the same car facing opposite ways: the nose points up the x axis in
// 12F170-183 and down it in 12F156-169.
const cells=last=>Object.fromEntries(Array.from({length:14},(_,i)=>[`12F${last-i}`,[i>>1,i&1,0]]));

export default {
    name:'Red car',
    placed:8,
    model:'red-car',
    scale:9.1,
    copies:[{cells:cells(183),yaw:-90,at:[84,24,2]},{cells:cells(169),yaw:90,at:[84,24,2]}],
};
