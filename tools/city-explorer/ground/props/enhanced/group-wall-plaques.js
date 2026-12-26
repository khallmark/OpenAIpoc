// The headstones of the Slums graveyard. The maps draw each as a wall that stands alone,
// so the model encloses the whole painted slab, a hair past the sides and top of its
// tile. The storey above is open sky, and no two stones stand side by side.
const names=['joe-bloggs','mark-simmons','andy-greene','david-bostock','thad-frogley','steve-moorhouse','nick-gollop','julian-gollop'];

export default {
    runs:{28:'234:28R76-83'},
    kinds:[
        {name:'Headstone',placed:14,wall:true,over:.5,copies:names.map((name,i)=>
            ({model:`wall-plaque-${name}`,cells:{[`28R${76+i}`]:[0,0,0]},at:[12,12,0],rises:1}))}
    ],
};
