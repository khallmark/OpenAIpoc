// An upright open pipe that stacks from floor to floor. It keeps the radius and
// wall of the upright pipe in ground/scenery.js.
const ring=(r,z)=>Array.from({length:16},(_,i)=>[r*Math.cos(i*Math.PI/8),r*Math.sin(i*Math.PI/8),z]);
export default {
    name:'Steel pipe',
    placed:75,
    copies:[{cells:{'26F118':[0,0,0]},at:[12,12,0]}],
    look:{steel:221,inside:239},
    surface:()=>'steel',
    build:k=>{
        k.loft([ring(7,0),ring(7,19.9995)],'steel',{caps:false});
        const [a,b,c]=[ring(7,19.9995),ring(6,19.9995),ring(6,0)];
        a.forEach((p,i)=>{
            const n=(i+1)%16;
            k.face([p,a[n],b[n],b[i]],[0,0,0],'steel');
            k.face([b[i],b[n],c[n],c[i]],p.map((v,j)=>j<2 ? v*2 : 10),'inside');
        });
    },
};
