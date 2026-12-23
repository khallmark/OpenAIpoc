// A white tub with a deep collar, at two sizes. The sprites show it empty.
const line=[[0,0],[7.1,0],[7.7,.3],[7.8,8.1],[7.2,8.45],[7.2,9.05],[9.7,9.15],[10.3,9.6],[10.4,13],[10.1,13.6],[9.6,13.8],[9,13.55],[8.5,12.6],[6,7],[0,7]];

const tag=(name,size,...at)=>({cells:{[name]:[0,0,0]},shape:size,at});
export default {
    name:'White tub',
    placed:88,
    copies:[tag('01F186',1,13,13),tag('50F67',1,12.6,13.5),tag('03F225',.51,15.5,14.5)],
    look:{glaze:230},
    surface:()=>'glaze',
    build:(k,size)=>k.lathe(line.map(([r,z])=>[r*size,z*size]),'glaze',{sides:12}),
};
