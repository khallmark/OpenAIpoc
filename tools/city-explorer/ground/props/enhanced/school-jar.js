// A squat brown jar with a dark green stopper.
export default {
    name:'School jar',
    placed:3,
    copies:[{cells:{'04F17':[0,0,0]},at:[18.7,18.9]}],
    look:{jar:118,stopper:14},
    surface:()=>'glaze',
    build:k=>k.lathe([[0,0],[3,0],[3.9,.3],[4.25,.85],[3.9,1.45],[2.7,2],[1.95,2.5],[1.85,3.7],[2.4,3.85],[2.5,4.2],[2.3,4.8],[1.5,5],[0,5.05]],
        band=>band<7 ? 'jar' : 'stopper',{sides:12}),
};
