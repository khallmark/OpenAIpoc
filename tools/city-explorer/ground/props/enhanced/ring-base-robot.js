// A slim robot on a post in a round base, one arm out and one hanging. The
// sprites show it from the front and, mirrored, from the side.
import {arm, bead, block, claw, facing, onSide} from './robot-parts.js';

function robot(k,{mirrored}) {
    facing(k,mirrored,()=>k.within(([x,y,z])=>[x,y,z*.88],()=>{
        k.lathe([[5.2,0],[5.85,.8],[5.3,1.8],[4.2,2.1],[2.7,1.6]],'body',{sides:6});
        k.lathe([[2.7,1.6],[2.7,6.7],[2.3,7],[1.4,7.1]],'post',{sides:5});
        k.lathe([[1.7,6.7],[2.6,7.5],[2.2,8.5],[1.1,9.2],[1.5,10.3],[3.1,12.7],[3,13.8],[1,14.8],[.9,15.8]],
            'body',{sides:5,squash:[1,.85]});
        // A bright yoke carries the shoulders.
        k.tube([[-4.9,0,13.6],[4.9,0,13.6]],1.15,'bright',4);
        onSide(k,[0,2.35,11.9],'y',1,()=>{
            k.lathe([[1.25,-.5],[1.2,.3],[.85,.3]],'seam',{sides:4});
            k.lathe([[.85,.3],[.5,.5],[0,.55]],'lamp',{sides:4});
        });
        k.lathe([[0,15.3],[1.2,15.4],[2.35,17.1],[2.35,18.3],[1.7,19.4],[.7,19.95],[0,20]],'body',{sides:5,squash:[1,1.05]});
        block(k,[-1.5,1.4,17.2],[1.5,2.5,18.1],'seam');
        for (const s of [-1,1]) {
            bead(k,[s*.7,2.5,17.65],.38,'lamp');
            onSide(k,[s*2.2,0,17.5],'x',s,()=>k.lathe([[1.3,0],[1.15,.45],[0,.6]],'bright',{sides:4}));
            bead(k,[s*5.3,0,13.6],1.65,'joint');
        }
        arm(k,[[-5.5,.2,13.4],[-7.6,3.4,11.7],[-7.3,7.1,10.3]],.6,'body','bright');
        bead(k,[-7.3,7.3,10],1.15,'joint');
        claw(k,[-7.3,7.8,9.8],[0,1],1.8,'joint');
        arm(k,[[5.5,0,13.4],[7,.4,9.2],[6.7,1.1,6.2]],.6,'body','bright');
        bead(k,[6.6,1.1,5.8],1.15,'joint');
        claw(k,[6.6,1.6,5.5],[0,1],1.8,'joint');
    }));
}

const front=(tag,at,look)=>({cells:{[tag]:[0,0,0]},at,shape:{},...(look && {look})}), side=(...a)=>({...front(...a),shape:{mirrored:true}});
const tubes={body:102,bright:98,post:206,seam:205,lamp:214,joint:100};
export default {
    name:'Ring-base robot',
    placed:79,
    copies:[front('04F95',[15,14]),front('05F74',[15,14]),front('26F27',[15,14]),front('50F57',[15,14]),front('35F12',[9.7,8.2],tubes),
        side('04F96',[13.9,13.7]),side('05F75',[13.9,13.7]),side('35F13',[8.6,9.7],tubes)],
    look:{body:99,bright:98,post:240,seam:58,lamp:214,joint:225},
    surface:key=>({body:'paint',bright:'chrome',post:'steel',lamp:'glaze',joint:'plastic'})[key] ?? 'matte',
    build:robot,
};
