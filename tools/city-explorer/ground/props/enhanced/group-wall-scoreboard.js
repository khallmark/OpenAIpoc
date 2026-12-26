// The Astrodome's scoreboard, four tiles wide and two storeys high. Each wall sprite
// hangs its own tile of the one model, so that part goes when its wall does.
const face=3;
const copies=Array.from({length:8},(_,n)=>{
    // The sprites run from left to right, which is down the map, upper row first.
    const y=3-n%4, z=n<4 ? 1 : 0;
    return {cells:{[`10L${82+n}`]:[0,0,0]},tile:[0,y,z],size:[1,4,2],at:[face,48-24*y,-20*z]};
});

export default {
    runs:{10:'141:10L82-89'},
    kinds:[{name:'Scoreboard',placed:16,wall:true,hangs:true,model:'wall-scoreboard',copies}],
};
