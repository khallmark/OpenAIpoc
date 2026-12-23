// Suitcases and soft bags waiting at the port, alone or in piles. Sizes are
// true lengths. The far sides repeat the near ones.
const T=1.633;

// One case, standing on its long edge or lying flat: l long, d deep and h high
// when it stands. A soft bag has rounder corners and no buckles.
function bag(k,{at:[x,y,z=0],yaw=0,size:[l,d,h],flat=false,soft=false}) {
    k.at([x,y,z],yaw,()=>k.within(([u,v,w])=>flat ? [u,h/2-w,(v+d/2)/T] : [u,v,w/T],()=>{
        // The upper edges are rolled, more so on a soft bag.
        const c=Math.min(d,h)*(soft ? .34 : .16), a=l/2, b=d/2, e=soft ? c*.6 : c*.3;
        const ring=(w,o,i)=>[[-a+i,-b+o,w],[a-i,-b+o,w],[a-i,b-o,w],[-a+i,b-o,w]];
        k.loft([ring(0,0,0),ring(h-c,0,0),ring(h,c,e)],'hide');
        for (const s of [-1,1]) {
            const u=s*l*.27, belt=[[-b-.1,0],[-b-.1,h-c],[c-b,h+.1],[b-c,h+.1],[b+.1,h-c],[b+.1,0]];
            for (let i=1;i<6;i++) { const [[v,w],[V,W]]=[belt[i-1],belt[i]]; k.face([[u-.55,v,w],[u+.55,v,w],[u+.55,V,W],[u-.55,V,W]],[u,0,h/2],'strap'); }
            if (!soft) k.face([[u-.8,b+.2,h*.6],[u+.8,b+.2,h*.6],[u+.8,b+.2,h*.6+1.5],[u-.8,b+.2,h*.6+1.5]],[u,0,h/2],'buckle');
        }
        k.tube([[-1.8,0,h-.2],[0,0,h+1.1],[1.8,0,h-.2]],.15,'strap',3);
    }));
}

const tan={hide:113,strap:116,buckle:169}, tweed={hide:118,strap:19,buckle:169};
const sky={hide:99,strap:199,buckle:232}, dark={hide:241,strap:240,buckle:236};
const pile=(tag,look,...bags)=>({cells:{[tag]:[0,0,0]},look,shape:{bags}});
const up=(x,y,yaw,...size)=>({at:[x,y],yaw,size});
// Each layer of a pile rests on the one below it.
const stack=(x,y,...layers)=>{
    let z=0;
    return layers.map(([yaw,l,d,h,dx=0,dy=0],i)=>{
        const b={at:[x+dx,y+dy,z/T],yaw,size:[l,h,d],flat:true,soft:i===layers.length-1};
        z+=d;
        return b;
    });
};

export default {
    name:'Port luggage',
    placed:246,
    copies:[
        pile('08F212',tan,up(.5,.3,-69,14,5,12)),
        pile('08F213',tan,...stack(-.5,-1.5,[-56,15,5,9.6],[-22,13.4,5,9],[-50,10.5,4.8,7])),
        pile('08F214',tan,up(1,-2,13,13.4,5,12)),
        pile('08F215',dark,{at:[0,0],yaw:-45,size:[8.6,3.2,11],flat:true,soft:true}),
        pile('08F216',tweed,...stack(0,0,[-45,15,5.6,10],[-58,13,4.8,8.6],[-40,10.4,4.8,7])),
        pile('08F217',tweed,up(-2.3,3.2,7,12.6,4.6,12.2),up(-1.4,-3.2,4,11.4,4.4,11)),
        pile('08F218',tweed,...stack(-1.4,.8,[10,13,5,10],[22,12,5,8.6],[14,9.6,4.8,7])),
        pile('08F219',sky,up(1.6,-1.4,-14,16,4.6,12.2),up(1.6,6,-13,10.8,4.4,8.6)),
        pile('08F220',sky,...stack(.4,2,[-35,13.4,5.2,10],[8,12,4.8,8.6],[0,10,4.6,7])),
        pile('08F221',sky,up(-2,8.4,5,11,3,7)),
    ],
    surface:(key,ink)=>key==='buckle' ? 'gold' : key==='hide' && ink===118 ? 'fabric' : 'leather',
    build:(k,{bags})=>bags.forEach(b=>bag(k,b)),
};
