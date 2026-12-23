// The lower left quarter of the big generator, in the two tiles whose sprites also
// show a shadow. models/source/generator_quarters.py keeps the hull of generator()
// in scenery.js, which draws the other quarters, so the rims meet.
export default {
    name:'Generator quarter',
    placed:73,
    copies:[['front','03F29'],['middle','03F30']].map(([part,tag])=>
        ({model:`generator-lower-left-${part}`,cells:{[tag]:[0,0,0]},at:[12,12,0]})),
};
