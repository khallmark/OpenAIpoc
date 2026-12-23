// Three copper pans stacked by size. The lower two have steel handles toward
// +x, the open top one a loop.
function pans(k) {
    const pan=(r,z,Z,open)=>k.lathe([[0,z],[r-.4,z],[r,z+.3],[r,Z-.35],[r+.25,Z-.2],[r+.25,Z],...(open ? [[r-.25,Z],[r-.3,z+.5],[0,z+.5]] : [[0,Z]])],'copper',{sides:24});
    pan(4.9,0,4.6);
    pan(4.1,4.6,8.9);
    pan(3.1,8.9,12.5,true);
    for (const [r,z,X] of [[4.9,3.9,12.6],[4.1,8.2,9.6]]) {
        k.box([r-.2,-.8,z-.35],[r+.8,.8,z+.35],'steel');
        k.tube([[r+.5,0,z],[X-1.5,0,z+.1],[X-.4,0,z+.1],[X,0,z+.1]],[.42,.42,.55,.4],'steel',8);
    }
    k.tube([[3,0,11.8],[4.5,0,11.9],[5.4,0,11.2],[5.4,0,10.4],[4.6,0,9.7],[3,0,9.6]],.4,'steel',8);
}

export default {
    name:'Copper pans',
    placed:1,
    copies:[{cells:{'21F215':[0,0,0]},at:[14.5,13.5],yaw:315}],
    look:{copper:172,steel:234},
    surface:key=>key==='copper' ? 'gold' : 'steel',
    build:pans,
};
