// The round orange walls of the People Tubes, from models/source/tube_walls.py. A ring is
// five tiles in radius. Each tile holds a piece of it, turned about the ring's middle.
const radius=120, border=tiles=>Math.asin(tiles*24/radius)*180/Math.PI;
const lengths=['side','bend','turn','corner'].map((name,i)=>[`tube-wall-${name}`,(border(i)+border(i+1))/2]);

// `x` and `y` are the low corner of the tile, in tiles from the middle of the ring.
const panel=(tag,length,x,y)=>{
    // The seventh tile of a quarter is as long as the first, the sixth as the second.
    const [model,turn]=lengths[Math.min(length,6-length)], from=length>3 ? 90-turn : turn;
    const yaw=y<0 ? 270-from : 90+from, a=yaw*Math.PI/180;
    return {model,yaw,at:[radius*Math.cos(a)-24*x,radius*Math.sin(a)-24*y,0],cells:{[tag]:[0,0,0]}};
};
// From the middle of the side of high y, past low x, to the middle of the side of low y.
const quarter=[[-1,4],[-2,4],[-3,4],[-4,3],[-5,2],[-5,1],[-5,0]];

export default {
    runs:{35:'166:35F52-65'},
    kinds:[
        // The ends lie on a radius of the ring, which leads two steps past the tile at its corners.
        {name:'Tube wall',placed:116,over:3,hangs:true,copies:quarter.flatMap(([x,y],i)=>
            [panel(`35F${52+i}`,i,x,y),panel(`35F${65-i}`,i,x,-1-y)])},
    ],
};
