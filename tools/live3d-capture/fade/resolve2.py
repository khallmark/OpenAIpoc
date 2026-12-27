p='tools/bake_viewer_shaders.mjs'; s=open(p).read()
a=s.index('<<<<<<< '); m=s.index('=======\n',a); z0=s.index('>>>>>>> ',m); z=s.index('\n',z0)+1
mine=s[m+8:z0]
def r(x,y):
    global mine
    assert mine.count(x)==1,(mine.count(x),x); mine=mine.replace(x,y)
r('precision highp sampler3D;\n','precision highp sampler3D;\nprecision highp usampler3D;\n')
r('uniform sampler3D voxels;','uniform sampler3D voxels;\nuniform usampler3D gone;\nuniform bool pierced;\nuniform vec3 toward;')
r('bool leftOut(){','uint cell(vec3 at){return texelFetch(gone,clamp(ivec3(floor(at/vec3(32,32,16))),ivec3(0),ivec3(99,99,9)),0).r;}\nbool leftOut(){')
r('void main(){if(leftOut())discard;}','''void main(){
 // A surface belongs to the cell just behind it, or to the one in front when seen from inside.
 if(pierced){
  uint behind=cell(world-.5*toward);
  if(behind==2u || (behind==0u && cell(world+.5*toward)==2u))discard;
 }
 if(leftOut())discard;
}''')
open(p,'w').write(s[:a]+mine+s[z:])
