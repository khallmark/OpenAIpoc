// Open frames of posts and bars under decks, from models/source/post_frames.py. The maps
// line them up and stack them. The model's foot is the foot of the storey, so the floor
// hides it, and a frame on another one meets it without a gap.
const FRONT=0, SIDE=90, BACK=180, FAR=-90;
const on=(tags,yaw=FRONT)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]}));
// A post goes on through the floor, so its foot has no shade of its own.
const kind=(name,placed,model,...copies)=>({name,placed,model,hangs:true,copies:copies.flat()});

export default {
    runs:{
        8:'373:08F245-246',
        18:'142:18F93-94 146:18F115-117 149:18F120-122',
        20:'213:20F221 216:18F115 217:18F117 218:20F235-236 220:18F121-122',
        28:'271:18F115-117 274:20F235-236 276:18F120-122',
        50:'272:50F134-136 275:50F138',
    },
    kinds:[
        // Each side of a tile has its own sprite: two posts and the crossed rods between them.
        kind('Braced steel frame',570,'steel-brace',
            on('18F117 18F121',FRONT),on('18F115 20F236',SIDE),on('18F116 18F120',BACK),on('20F235 18F122',FAR)),
        kind('Steel posts',2,'steel-posts',on('20F221')),
        kind('Timber frame',128,'timber-frame',on('18F93 18F94')),
        kind('Rusty scaffold',115,'rusty-scaffold',on('50F134 50F135')),
        kind('Rusty scaffold side',10,'rusty-scaffold-side',on('50F136 50F138')),
        kind('Port scaffold',12,'port-scaffold',on('08F245 08F246')),
    ],
};
