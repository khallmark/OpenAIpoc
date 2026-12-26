// The glowing stalk of the alien chambers, from models/source/alien_glow_posts.py.
// Its sprites sit in wall slots but show no wall, so the model takes the place of the
// old block. The right wall has the mirror image of the left one.
const left={at:[2.75,12.25,2]}, right={at:[2,10,2],mirrored:true};
const post=(model,tags)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},model,...(tag[2]==='L' ? left : right)}));

export default {
    runs:{42:'91:42L20-21',43:'54:43L20-22 69:43R20-22',46:'82:46L21 96:46R21'},
    kinds:[
        {name:'Alien glow post',placed:24,wall:true,replaces:true,over:5,copies:[
            ...post('alien-glow-post-amber','42L21'),...post('alien-glow-post-cap-amber','42L20'),
            ...post('alien-glow-post-green','43L21 43R21'),...post('alien-glow-post-cap-green','43L20 43R20'),
            ...post('alien-glow-post-olive','46L21 46R21'),
            ...post('alien-glow-post-root-left','43L22'),...post('alien-glow-post-root-right','43R22'),
        ]},
    ],
};
