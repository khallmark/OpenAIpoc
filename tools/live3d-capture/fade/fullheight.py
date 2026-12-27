import pathlib,re
def sub(f,pairs):
    p=pathlib.Path(f);s=p.read_text()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    p.write_text(s)
def cut(f,start,end,new=''):
    """Replace from `start` up to, not including, `end`."""
    p=pathlib.Path(f);s=p.read_text(); assert s.count(start)==1,(f,s.count(start),start[:80])
    i=s.index(start);k=s.index(end,i); p.write_text(s[:i]+new+s[k:])
U='game/ui/tileview/'; M='tools/bake_viewer_shaders.mjs'
# shaders
cut(M,"    // The live view moves the camera's center to where the cutaway","    if (mode === 'live') {","""    // A falling part is drawn with a moved center, see State::fall() in citygl.cpp. Its haze and
    // street lamps still belong around the point the player looks at.
""")
cut(M,"        // Lower what stands in front of that point to the street","        edit('cityVertex', 'int dir=int(cell.w)&7;'","""        edit('cityVertex', 'void main(){', `// The middle of a tile, and 1 for a model that stays within it.
flat out vec3 column;
flat out float base; // where a model starts, or far below
void main(){
 column=vec3(0.);base=-1e3;`);
        edit('cityVertex', 'vertex=modelData(index);', `vertex=modelData(index);base=pose.z;
   int corner=index-gl_VertexID%3*2;
   vec3 a=modelData(corner).xyz,b=modelData(corner+2).xyz,c=modelData(corner+4).xyz;
   vec2 reach=max(max(abs(a.xy),abs(b.xy)),abs(c.xy)),middle=floor(pose.xy/32.)*32.+16.;
   if(max(reach.x,reach.y)<17. && distance(pose.xy,middle)<.1)column=vec3(middle,1.);`);
""")
cut(M,"        edit('cityVertex', 'int dir=int(cell.w)&7;'","        shaders.cityDepth = `","""        // Only the depth passes need to know what is gone: the city then lights the pixels that
        // are left.
        const cells = `#version 300 es
precision highp float;
precision highp usampler3D;
in vec3 world;
flat in vec3 column;
flat in float base;
uniform vec3 toward;
uint cell(usampler3D cells,vec3 at){return texelFetch(cells,clamp(ivec3(floor(at/vec3(32,32,16))),ivec3(0),ivec3(99,99,9)),0).r;}
// The value of the part that this surface belongs to. That is the cell just behind it, or the one
// in front when seen from inside. A model within one tile asks that tile, or its far wall would pass
// for the road behind it, and an underside must not pass for the roof below.
uint part(usampler3D cells){
 vec3 back=world-.5*toward,front=world+.5*toward;
 if(column.z==1.){back=vec3(column.xy,world.z-.5);front=vec3(column.xy,world.z+.5);}
 back.z=max(back.z,base+.01);
 uint value=cell(cells,back);
 return value==0u?cell(cells,front):value;
}`;
""")
sub(M,[("shaders.cityDepth = `${cutaway}","shaders.cityDepth = `${cells}"),
("shaders.cityFallen = `${cutaway}","shaders.cityFallen = `${cells}"),
(" if((pierced && part(gone)==2u) || leftOut())discard;"," if(pierced && part(gone)==2u)discard;"),
(" if(part(cells)!=wanted || leftOut())discard;"," if(part(cells)!=wanted)discard;")])
cut(M,"        edit('cityFragment', 'in vec3 world;', `${inputs}${surface}`);","        extra += '#define CITY_DEPTH")
# renderer
G=U+'citygl.cpp'
cut(G,"	// The cutaway shows a building as a low block.","	// Leave out the cells that are gone. Returns","""	// Upload a value for each cell, and for the hand-made surfaces in it that of their owner.
	void upload(Cells &to, const std::vector<uint8_t> &values, const std::vector<int> &owner)
	{
		std::vector<uint8_t> owned(values.size());
		for (size_t i = 0; i < owned.size(); i++)
			owned[i] = owner[i] < 0 ? 0 : values[owner[i]];
		for (int i = 0; i < 2; i++)
		{
			if (!to[i])
				to[i] = texture(8, GL_TEXTURE_3D, GL_NEAREST);
			glActiveTexture(GL_TEXTURE8);
			glBindTexture(GL_TEXTURE_3D, to[i]);
			glTexImage3D(GL_TEXTURE_3D, 0, GL_R8UI, 100, 100, 10, 0, GL_RED_INTEGER,
			             GL_UNSIGNED_BYTE, (i ? owned : values).data());
		}
		glActiveTexture(GL_TEXTURE0);
	}

""")
sub(G,[("	std::set<int> fell; // the columns that fell since the mesh was built\n",""),
("""		const auto before = fell.size();
		for (const auto &part : falling)
			fell.insert(part.cell % 10000);
""",""),
("now != gone || fell.size() != before;","now != gone;"),
("""			if (any)
			{
				std::vector<uint8_t> columns(10000);
				for (size_t i = 0; i < now.size(); i++)
					if (now[i] == 1 && city->tiles[city->layout[i]].building)
						columns[i % 10000] = 1;
				for (int column : fell)
					columns[column] = 2;
				upload(goneCells, now, closed(now, columns), owner);
			}
""","""			if (any)
				upload(goneCells, now, owner);
"""),
("upload(sunCells, now, now, owner);","upload(sunCells, now, owner);"),
("""			glUniform1f(glGetUniformLocation(fallen, "drop"), drop);\n""",""),
("""			glUniform1f(uniform("drop"), drop);\n""",""),
("""		glUniform1f(uniform("drop"), 0);\n""",""),
("""			glUniform1i(glGetUniformLocation(p, "tops"), 10);\n""",""),
("owner, falling, tops] = settings;","owner, falling] = settings;"),
("	s.stand(tops);\n",""),
("""		for (auto p : {program, nearest, fallen})""","""		for (auto p : {nearest, fallen})"""),
("""			glUniform1i(glGetUniformLocation(p, "voxels"), 6); // see prepareLight()
			if (p != program)
				glUniform1i(glGetUniformLocation(p, p == nearest ? "gone" : "cells"), 8);
""","""			glUniform1i(glGetUniformLocation(p, p == nearest ? "gone" : "cells"), 8);
""")])
cut(G,"	// How high each building may stand.\n","	// Draw parts of the city some way below")
cut(G,"		// A column falls with its highest part","		const auto toward = camera.toward();","		upload(fallCells, values, owner);\n")
sub(U+'citygl.h',[("		// With `gone`: OASceneFrame::tops.\n		const float *tops = nullptr;\n","")])
# module and its interface
P=U+'live3d/plugin.cpp'
sub(P,[("		                        frame.cut,\n",""),("&falling, frame.tops})","&falling})"),
("""		// The renderer clips 5000 units before the center. Moving the center along the
		// view does not change the picture otherwise.
		camera.center = focus + camera.toward() * (frame.cut - 5000);
""","""		// The renderer clips 5000 units before and behind the center. The whole city is nearer
		// than that from any point in it, so nothing is ever cut open.
		camera.center = focus;
""")])
sub(U+'tilerenderer.h',[("""		// Orthographic. 45, 30 and sqrt(2) reproduce the classic projection. Nothing
		// farther than `cut` toward the viewer may be drawn: buildings that would hide the
		// street from a low camera. See CityCamera::depth.
		double yaw, pitch, scale, center[3], cut;
		// 100 x 100. How high the building on this tile may stand, above zero, so that all of
		// it is lowered as one. Zero where there is no building and the cutaway decides.
		const float *tops;
""","""		// Orthographic. 45, 30 and sqrt(2) reproduce the classic projection. The city keeps
		// its full height from every angle, whatever it hides.
		double yaw, pitch, scale, center[3];
""")])
T=U+'tileplugin.cpp'
cut(T,"float TilePlugin::top(Vec2<int> tile) const","bool TilePlugin::scene(")
sub(T,[("""                       const CityCamera &camera, double cut,
                       const std::function<double(Vec2<double>)> &open, const Palette &palette,
                       const SceneLook &look, SceneCount &count)""","""                       const CityCamera &camera, const Palette &palette, const SceneLook &look,
                       SceneCount &count)"""),
("	                   cut,\n	                   tops.data(),\n","")])
cut(T,"	// A building is as low as its lowest tile would be.","	const auto bytes = [](const Palette")
sub(U+'tileplugin.h',[("	std::vector<float> tops;\n",""),("#include <functional>\n",""),
("""	           double cut, const std::function<double(Vec2<double>)> &open, const Palette &palette,
	           const SceneLook &look, SceneCount &count);
	// How high the building on this tile stood in the last scene, in voxels, or zero for none.
	float top(Vec2<int> tile) const;
""","""	           const Palette &palette, const SceneLook &look, SceneCount &count);
""")])
# host
sub(U+'citytileview.cpp',[("""				const auto cut = camera.center + camera.toward() * this->sceneCut();
				const auto corner = Vec3<double>{20, 20, 1} * Vec3<double>(map.voxelMapSize);
				camera.center -= corner;
				scene3d = tilePlugin->scene(
				    r, state, dpySize, camera, 5000 + this->sceneCut(), [&](Vec2<double> at)
				    { return openTop(cut, {at.x + corner.x, at.y + corner.y}, 0) - corner.z; },
				    *pal, {dynamicLight, weather, *day_palette, *twilight_palette}, sceneCount);
""","""				camera.center -= Vec3<double>{20, 20, 1} * Vec3<double>(map.voxelMapSize);
				scene3d = tilePlugin->scene(
				    r, state, dpySize, camera, *pal,
				    {dynamicLight, weather, *day_palette, *twilight_palette}, sceneCount);
""")])
V=U+'tileview.cpp'
cut(V,"// Where the cutaway meets the middle of the screen","std::pair<Vec3<float>, Vec3<float>> TileView::clickRay")
sub(V,[("""			const auto start = top, first = top + way * from, last = top + way * to;
			for (float at = from; at < to;)
			{
				const auto [begin, end] = shown(start, way, at, to);
				top = start + way * begin;
				if (end >= to || map.findCollision(top, start + way * end,
				                                   {Type::Scenery, Type::Vehicle}, nullptr, true))
					break;
				at = end;
			}
			bottom = last;
			// Vehicles are never cut away.
			if (top != first)
				if (auto hit = map.findCollision(first, top, {Type::Vehicle}, nullptr, true))
					return {hit.position, bottom};
""","""			bottom = top + way * to;
			top += way * from;
"""),("map.findCollision(first - lower, bottom - lower,","map.findCollision(top - lower, bottom - lower,")])
H=U+'tileview.h'
cut(H,"	// The next stretch of a line down into the map","	// The camera in voxels, centered on")
cut(H,"	// How far in front of the middle of the screen the 3D view starts","	void drawIsometric(")
sub(U+'cityexplorer.cpp',[("""	// The two lowest storeys do not count: the street view leaves them standing, and a plaza
	// would join the towers around it.""","""	// The two lowest storeys do not count: a plaza would join the towers around it.""")])
D='docs/solutions/native-tile-renderer.md'
cut(D,"Close to the street, buildings in front of the point looked at are lowered","The city is not rebuilt while a part falls","""The city keeps its full height from every angle. Nothing is lowered, cut open or left out
to show a vehicle, whether the view follows it or not, so a building or a hill can hide
one. Turn or tilt the view then. A click hits the nearest thing on the screen.

""")
cut(D,"The overpass and its ramps stay whole (`CityInput::bridges`)","Ground vehicles stand on the drawn road")
sub('tests/test_tile_renderer.cpp',[("	frame.cut = 2000;\n	std::vector<float> tops(10000);\n	frame.tops = tops.data();\n","")])
