import pathlib
p = pathlib.Path('tools/bake_viewer_shaders.mjs'); s = p.read_text()
for a, b in [
("""// The second value counts where the cutaway lowers a building, see closed() in citygl.cpp.
uint cell(usampler3D cells,vec3 at){
 uvec2 value=texelFetch(cells,clamp(ivec3(floor(at/vec3(32,32,16))),ivec3(0),ivec3(99,99,9)),0).rg;
 return shown()-drop<160.?value.g:value.r;
}
""", """uvec2 cell(usampler3D cells,vec3 at){return texelFetch(cells,clamp(ivec3(floor(at/vec3(32,32,16))),ivec3(0),ivec3(99,99,9)),0).rg;}
// The value of the part that this surface belongs to. That is the cell just behind it, or the one
// in front when seen from inside. The second value counts where the cutaway lowers a building, see
// closed() in citygl.cpp. There a far wall must not pass for the road behind it, so ask its tile.
uint part(usampler3D cells){
 bool low=shown()-drop<160.;
 vec3 back=world-.5*toward,front=world+.5*toward;
 if(low && column.z==1.){back=vec3(column.xy,world.z-.5);front=vec3(column.xy,world.z+.5);}
 uvec2 value=cell(cells,back);
 if((low?value.g:value.r)==0u)value=cell(cells,front);
 return low?value.g:value.r;
}
"""),
(""" // A surface belongs to the cell just behind it, or to the one in front when seen from inside.
 if(pierced){
  uint behind=cell(gone,world-.5*toward);
  if(behind==2u || (behind==0u && cell(gone,world+.5*toward)==2u))discard;
 }
 if(leftOut())discard;
""", """ if((pierced && part(gone)==2u) || leftOut())discard;
"""),
(""" uint behind=cell(cells,world-.5*toward);
 if((behind!=wanted && (behind!=0u || cell(cells,world+.5*toward)!=wanted)) || leftOut())discard;
""", """ if(part(cells)!=wanted || leftOut())discard;
"""),
]:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p.write_text(s)
