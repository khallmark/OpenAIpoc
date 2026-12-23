// Robots and androids. The models face down the y axis, which points down and left
// in the sprites. A sprite that faces right shows a robot's other arm raised, so it
// has a mirrored model, turned to face down the x axis.

const front=(tag,at,model)=>({cells:{[tag]:[0,0,0]},at,...(model && {model})}), side=(...copy)=>({...front(...copy),yaw:-90});

export default {
    breaks:'metal',
    runs:{
        '3':'110:03F101-102 151:03F151',
        '4':'246:04F93-96',
        '5':'202:04F93-94 204:05F74-75',
        '6':'331:06F133',
        '7':'286:03F102',
        '8':'329:08F198 338:03F101-102',
        '10':'328:03F151',
        '14':'130:14F62-63 159:14F97 160:14F99 167:14F106',
        '15':'214:03F101-102 255:15F108-109 262:15F115 263:14F63 266:15F119',
        '21':'143:06F133',
        '26':'113:26F27',
        '27':'227:27F108',
        '32':'158:32F85',
        '33':'204:33F214',
        '35':'141:35F9-10 143:35F12-13',
        '50':'214:50F55-57 255:50F114 260:50F119',
    },
    kinds:[{
        name:'Factory robot',
        placed:47,
        model:'factory-robot',
        copies:[front('27F108',[12.7,12.5])],
    },{
        name:'Plinth robot',
        placed:113,
        model:'plinth-robot',
        copies:[...['03F151','04F94','06F133','08F198','50F56'].map(tag=>front(tag,[13.8,6.9])),
            ...['04F93','32F85','50F55'].map(tag=>side(tag,[7.5,13.3],'plinth-robot-raised')),side('35F10',[9,16.6],'plinth-robot-teal')],
    },{
        name:'Ring-base robot',
        placed:79,
        model:'ring-base-robot',
        copies:[...['04F95','05F74','26F27','50F57'].map(tag=>front(tag,[15,14])),front('35F12',[9.7,8.2],'ring-base-robot-teal'),
            ...['04F96','05F75'].map(tag=>side(tag,[13.9,13.7],'ring-base-robot-mirrored')),side('35F13',[8.6,9.7],'ring-base-robot-teal-mirrored')],
    },{
        name:'Domed console robot',
        placed:28,
        model:'domed-console-robot',
        copies:[front('14F62',[10.4,11.5]),front('15F115',[10.4,11.5]),side('14F63',[11.5,11.2],'domed-console-robot-mirrored')],
    },{
        name:'Android at a console',
        placed:4,
        model:'console-android',
        copies:[front('14F99',[13,12]),side('14F106',[12,13.2],'console-android-mirrored'),side('15F109',[12,10.6],'console-android-mirrored')],
    },{
        name:'Helmet cleaner',
        placed:22,
        model:'helmet-cleaner',
        copies:[front('15F119',[16.6,14.5]),front('50F114',[16.6,14.5]),front('35F9',[13.5,12.5],'helmet-cleaner-teal')],
    },{
        name:'Tank cleaner',
        placed:16,
        model:'tank-cleaner',
        copies:[front('14F97',[17.4,15.4]),front('15F108',[15.4,11.4]),front('50F119',[16.5,14.5],'tank-cleaner-pink')],
    },{
        // One sprite shows it from the robot's end, the other from the couch's.
        name:'Treatment robot',
        placed:41,
        model:'treatment-robot',
        copies:[side('03F102',[12,13.6]),{...side('03F101',[12,13.6]),yaw:90}],
    },{
        // Taller than a storey. The tile above it is empty.
        name:'Strut robot',
        placed:1,
        model:'strut-robot',
        copies:[{...front('33F214',[12,11.5]),rises:1}],
    }],
};
