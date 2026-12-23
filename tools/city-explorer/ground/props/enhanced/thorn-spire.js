// The Church of Sirius' gilt spire: ribbed blades leaning in to one point, with
// smaller blades at their feet and black thorns behind.
function blade(k,[x,y],[X,Y],w,z,Z,ink,back) {
    // A long leaf with a raised rib, from a wide foot to a point.
    const d=[X-x,Y-y], n=Math.hypot(...d)||1, across=[-d[1]/n,d[0]/n], out=[-d[0]/n,-d[1]/n];
    const at=(t,s,lift)=>[x+d[0]*t+across[0]*s*w+out[0]*lift,y+d[1]*t+across[1]*s*w+out[1]*lift,z+(Z-z)*t];
    const inside=at(.4,0,-3), tip=at(1,0,0), rows=[[0,1,1.5],[.35,.78,1.2],[.75,.38,.7]].map(([t,s,lift])=>[at(t,-s,0),at(t,0,lift),at(t,s,0)]);
    for (let i=1;i<rows.length;i++) for (const j of [0,1]) k.face([rows[i-1][j],rows[i-1][j+1],rows[i][j+1],rows[i][j]],inside,j ? ink : back);
    for (const j of [0,1]) k.face([rows[2][j],rows[2][j+1],tip],inside,j ? ink : back);
    k.face([rows[0][0],rows[1][0],rows[2][0],tip,rows[2][2],rows[1][2],rows[0][2]],at(.4,0,3),back);
}

function spire(k) {
    const eight=(r,z)=>[1,3,5,7,9,11,13,15].map(i=>[r*Math.cos(i*Math.PI/8),r*Math.sin(i*Math.PI/8),z]);
    k.loft([eight(11.2,0),eight(10.8,.45),eight(9,.9)],'thorn');
    k.loft([eight(7.6,.8),eight(3.9,8.5),eight(.3,16.6)],'shade');
    for (let i=0;i<8;i++) {
        const a=(i+.5)*Math.PI/4, c=Math.cos(a), s=Math.sin(a);
        blade(k,[9.4*c,9.4*s],[.2*c,.2*s],2.7,.6,17.85,'gilt','bronze');
    }
    // On either side stand a short blade and two thorns.
    for (const a of [.75,1.75]) {
        const c=Math.cos(a*Math.PI), s=Math.sin(a*Math.PI);
        blade(k,[13.6*c,13.6*s],[9.2*c,9.2*s],2.5,0,8.6,'gilt','bronze');
        k.tube([[5.5*c,5.5*s,4],[8.4*c,8.4*s,9.4],[11.9*c,11.9*s,15.4]],[1.7,1.3,.08],'thorn',4);
        k.tube([[7.5*c,7.5*s,2],[9.4*c,9.4*s,6.4],[12.4*c,12.4*s,11]],[1.6,1.1,.08],'thorn',4);
    }
}

export default {
    name:'Thorn spire',
    placed:42,
    copies:[{cells:{'36F111':[0,0,0]},at:[12,12]}],
    look:{gilt:161,bronze:203,shade:166,thorn:86},
    surface:key=>key==='thorn' ? 'steel' : 'gold',
    build:spire,
};
