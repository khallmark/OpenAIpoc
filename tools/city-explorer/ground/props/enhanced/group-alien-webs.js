// Webs in the corners between the alien buttresses, from models/source/alien_web_cones.py.
// The maps file them as walls. The same picture serves the left and the right wall.
const web=(name,placed,looks)=>({name,placed,wall:true,replaces:true,dull:true,
    copies:Object.entries(looks).flatMap(([model,tags])=>tags.split(' ').map(tag=>({model,cells:{[tag]:[0,0,0]}})))});

export default {
    runs:{'40':'67:40L14-16 77:40R14-16 80:40R18','43':'52:43L15 64:43R14-16 67:43R18','44':'81:44L16 92:44R14-15 94:44R18',
        '45':'58:45L14-15 67:45R14-15','46':'79:45L15 80:46L18 92:45R14-15 94:46R18',
        '47':'50:45L14-15 52:47L16 53:46L18 61:45R14-15 63:47R16 64:46R18'},
    kinds:[
        web('Alien bright web',56,{'alien-web-bright-amber':'40L14 40R14','alien-web-bright-violet':'43R14',
            'alien-web-bright-lime':'44R14','alien-web-bright-olive':'45L14 45R14'}),
        web('Alien streaked web',154,{'alien-web-streaked-amber':'40L15 40R15','alien-web-streaked-violet':'43L15 43R15',
            'alien-web-streaked-lime':'44R15','alien-web-streaked-olive':'45L15 45R15'}),
        web('Alien web on a mound',15,{'alien-web-mound-amber':'40L16 40R16','alien-web-mound-violet':'43R16',
            'alien-web-mound-lime':'44L16','alien-web-mound-olive':'47L16 47R16'}),
        web('Alien overgrown web',19,{'alien-web-overgrown-amber':'40R18','alien-web-overgrown-violet':'43R18',
            'alien-web-overgrown-lime':'44R18','alien-web-overgrown-olive':'46L18 46R18'}),
    ],
};
