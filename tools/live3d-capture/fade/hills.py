p='tools/bake_viewer_shaders.mjs'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("float top=max(level(),slope(column.z>0.?column.xy:p.xy));","float top=max(level(),slope(column.z==1.?column.xy:p.xy));")
r(" // Walls end at that height instead. Lowering one would squeeze its windows.\n"," // Walls end at that height instead. Lowering one would squeeze its windows. Hills are lowered\n // point by point, or neighbours would come apart: they have no walls in between.\n")
r("""distance(pose.xy,middle)<.1)column=vec3(middle,1.);`""","""distance(pose.xy,middle)<.1)column=vec3(middle,1.);
   // The banks of the hills in citymodules.cpp, by their size and their grass or soil.
   vec2 page=floor(modelData(index+1).xy/vec2(80.,64.));
   if(reach==vec2(16.) && (page==vec2(2.,0.)||page==vec2(28.,1.)||page==vec2(29.,1.))){column.z=2.;upright=false;}`""")
r(""" upright=dir<4;
 column=""",""" column=""")
r(""" if(sunk==0.)return world.z>max(level(),slope(column.z>0.?column.xy:world.xy))+.01;""",""" if(column.z==2.)return false;
 if(sunk==0.)return world.z>max(level(),slope(column.z==1.?column.xy:world.xy))+.01;""")
r("return column.z<2. && world.z>30.1","return world.z>30.1")
open(p,'w').write(s)
