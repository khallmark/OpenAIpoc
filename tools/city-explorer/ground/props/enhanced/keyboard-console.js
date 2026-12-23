// A two-tile control desk in nine colors, from models/source/keyboard_consoles.py.
// Lifter Factory maps pair the armory's front with a back of their own.
const desk=(name,front,back,more)=>({model:`keyboard-console-${name}`,cells:{[back]:[0,0,0],[front]:[0,1,0]},at:[12,24,0],...more});

export default {
    name:'Keyboard console',
    placed:59,
    copies:[
        desk('police','02F76','02F77'),
        desk('school','04F149','04F150'),
        desk('corporate','07F127','07F128'),
        desk('astrodome','10F177','10F178'),
        desk('residence','15F90','15F91'),
        desk('armory','22F112','22F113',{swaps:{'26F85':'22F113'}}),
        desk('robotics','23F125','23F126'),
        desk('construction','27F85','27F86'),
        desk('warehouse','30F214','30F215'),
    ],
};
