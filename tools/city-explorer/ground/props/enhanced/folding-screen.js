// Hinged room screens in two and three leaves, from models/source/folding_screens.py.
// They run from the floor to the storey above, because some are stacked. 06F154 and
// 15F244 stand edge-on and show the plain black back of the wooden screens.
export default {
    name:'Folding screen',
    placed:370,
    copies:[
        {cells:{'03F238':[0,0,0]},model:'folding-screen-lilac',at:[11.8,10.75,0]},
        {cells:{'15F241':[0,0,0]},model:'folding-screen-grey',at:[11.8,10.75,0]},
        {cells:{'15F242':[0,0,0]},model:'folding-screen-teal',at:[11,13,0],yaw:-49},
        {cells:{'06F153':[0,0,0]},model:'folding-screen-oak',at:[10.3,11.7,0],yaw:-28},
        {cells:{'06F154':[0,0,0]},model:'folding-screen-oak',at:[3.95,12.05,0],yaw:83},
        {cells:{'15F243':[0,0,0]},model:'folding-screen-walnut',at:[12.2,9.8,0],yaw:-28},
        {cells:{'15F244':[0,0,0]},model:'folding-screen-walnut',at:[6.8,12.05,0],yaw:83},
        {cells:{'15F240':[0,0,0]},model:'folding-screen-blue',at:[12.6,7.2,0],yaw:-28},
        {cells:{'06F148':[0,0,0]},model:'folding-screen-black',at:[5.3,11.5,0],yaw:-50},
        {cells:{'06F155':[0,0,0]},model:'folding-screen-black-tan',at:[11.6,8.6,0]},
        {cells:{'06F147':[0,0,0]},model:'folding-screen-black-tan',at:[11.6,6.9,0]},
        {cells:{'15F245':[0,0,0]},model:'folding-screen-black-rose',at:[12.7,6.7,0]},
        {cells:{'15F237':[0,0,0]},model:'folding-screen-black-rose',at:[12.7,4.7,0]},
    ],
};
