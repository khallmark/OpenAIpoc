// A round black table with a gilt edge on a bent chrome frame, and a metal ice
// bucket on it.
function table(k) {
    k.lathe([[0,10],[7.3,10],[7.75,10.2],[7.9,10.55],[7.75,10.9],[7.3,11.05],[0,11.05]],band=>band>0 && band<5 ? 'gilt' : 'top',{sides:12});
    // Both posts stand at the back. The foot loops round in front.
    const half=[[3.4,-3.6,10.1],[3.4,-3.6,1.5],[3.4,-3.2,.7],[3.4,-2.5,.5],[3.4,1.6,.5],[2.7,3.1,.5],[1.3,3.9,.5]];
    k.tube([...half,...half.map(([x,y,z])=>[-x,y,z]).reverse()],.48,'chrome',4);
    k.lathe([[2.75,11.05],[2.9,11.25],[2.9,13.7],[3.25,13.85],[3.3,14.15],[3.05,14.35],[2.7,14.2],[2.6,12],[0,11.8]],
        band=>band<2 ? 'chrome' : band<6 ? 'gilt' : 'dark',{sides:8});
}

export default {
    name:'Cocktail table',
    placed:59,
    copies:[{cells:{'06F101':[0,0,0]},at:[14,14]}],
    look:{top:243,gilt:176,chrome:234,dark:243},
    surface:key=>({top:'plastic',gilt:'gold',chrome:'chrome',dark:'matte'})[key],
    build:table,
};
