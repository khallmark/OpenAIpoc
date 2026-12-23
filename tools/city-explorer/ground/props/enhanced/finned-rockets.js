// Small missiles that stand on the arms factory's floors and hulls. Their lowest
// two units sink into a floor slab, and meet the top of a hull where there is no slab.
const surface=key=>({nose:'paint',body:'steel',fin:'steel',band:'steel',pipe:'matte'})[key];
const turn=(k,angles,draw)=>angles.forEach(a=>k.at([0,0],a,draw));

// A rounded nose from a base of radius `base` to its tip.
const ogive=(base,r,z,Z)=>[[base,z],[r,z+(Z-z)*.14],[r*.93,z+(Z-z)*.36],[r*.74,z+(Z-z)*.58],[r*.42,z+(Z-z)*.82],[0,Z]];

// Four spring-out fins: open like a turnstile, or folded up against the body.
function folding(k,open=true) {
    const r=2.1;
    k.lathe([[r,0],[r,11.4]],'body',{sides:21});
    k.lathe(ogive(r,2.25,11.4,15.6),'nose',{sides:21});
    k.lathe([[r,3.3],[2.45,3.5],[2.45,4.9],[r,5.1]],'band',{sides:21});
    turn(k,[0,90,180,270],()=>{
        if (open) k.prism([[2.3,3.7],[11,3.9],[11,4.6],[2.3,4.7]],'y',-.22,.22,'fin');
        else k.prism([[2,3.7],[3,3.7],[3,10.8],[2,11.2]],'y',-.42,.42,'fin');
    });
}

// Two broad fins and, across from them, two narrow strakes.
function finned(k,{r,nose,shoulder,tip,root,fin,reach}={r:2.4,nose:2.35,shoulder:15.2,tip:19.8,root:10.2,fin:8,reach:5.6}) {
    k.lathe([[r*.8,0],[r*.8,2.6]],'pipe',{sides:21});
    k.lathe([[r*.8,2.6],[r,2.9],[r,shoulder-.35],[nose*.93,shoulder]],'body',{sides:21});
    k.lathe(ogive(nose*.93,nose,shoulder,tip),'nose',{sides:21});
    turn(k,[0,180],()=>{
        k.prism([[r-.3,1.6],[reach-.6,0],[reach,0],[reach,fin-.8],[reach-.5,fin],[r-.3,root]],'y',-.28,.28,'fin');
    });
    turn(k,[90,270],()=>{
        k.prism([[r-.3,2.2],[r+.75,2.2],[r+.75,6.4],[r-.3,8]],'y',-.45,.45,'fin');
    });
}

const cell=tag=>({[tag]:[0,0,0]}), at=[12,12,0];
const orange={nose:161,body:240,fin:240,pipe:208}, red={...orange,nose:216};
const large={r:3.1,nose:2.65,shoulder:14.4,tip:19.7,root:9.8,fin:7.4,reach:8};

export default [{
    name:'Folding-fin missile',
    placed:32,
    copies:[{cells:cell('22F114'),at,shape:true},{cells:cell('22F115'),at,shape:false}],
    look:{nose:216,body:129,band:239,fin:221},
    surface,
    build:folding,
},{
    name:'Finned rocket',
    placed:47,
    copies:[
        {cells:cell('22F116'),at,yaw:90,shape:large,look:orange},
        {cells:cell('22F117'),at,shape:large,look:orange},
        {cells:cell('22F118'),at,yaw:90},
        {cells:cell('22F119'),at},
    ],
    look:red,
    surface,
    build:finned,
}];
