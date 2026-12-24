p='tools/bake_viewer_shaders.mjs'
s=open(p).read()
a=s.index('<<<<<<< Updated upstream\n'); m=s.index('=======\n',a); z=s.index('>>>>>>> Stashed changes\n',m)
up=s[a+len('<<<<<<< Updated upstream\n'):m]; mine=s[m+8:z]
# upstream: drop its dissolve, keep the define and the constants
k=up.index("        extra += '#define CITY_DEPTH"); up=up[k:]
# mine: move the discard tests to the depth pass
i=mine.index("        // Everything the cutaway leaves out is decided here."); j=mine.index("        // A wide model meets the slope")
mine=mine[:i]+r"""        const inputs = `in vec3 world;
in float sunk;
flat in vec3 column;
uniform vec3 center;`;
        // Everything the cutaway leaves out is decided here. Shadows keep the whole building.
        // Only the depth pass needs to know: the city then lights the pixels that are left.
        shaders.cityDepth = `#version 300 es
precision highp float;
precision highp sampler3D;
${inputs}
uniform vec4 angle;
uniform sampler3D voxels;${surface}
bool leftOut(){
 if(sunk==0.)return world.z>max(level(),slope(column.z>0.?column.xy:world.xy))+.01;
 // A tube, a bridge, a tree or a lamp over open ground would only cover the street. Low walls
 // around the lots reach up to 30 and have nothing below them.
 return column.z<2. && world.z>30.1 && textureLod(voxels,vec3(world.xy/3200.,2.5/24.),0.).r>.5 &&
        textureLod(voxels,vec3(world.xy/3200.,3.5/24.),0.).r<.25;
}
void main(){if(leftOut())discard;}`;
        edit('cityFragment', 'in vec3 world;', `${inputs}${surface}`);
"""+mine[j:]
s=s[:a]+mine+up+s[z+len('>>>>>>> Stashed changes\n'):]
open(p,'w').write(s)
