"""The dark panel and the paused rebuild, on top of collapse-scenetile-99d2edd0.patch."""
import pathlib
def edit(f, pairs):
    p = pathlib.Path(f); s = p.read_text()
    for a, b in pairs:
        assert s.count(a) == 1, (s.count(a), a)
        s = s.replace(a, b)
    p.write_text(s)
edit('tools/bake_viewer_shaders.mjs', [
("${surface}\nbool upright=false;", "${surface}\nflat out float base; // where a model starts, or far below\nbool upright=false;"),
(" column=vec3(0.);`);", " column=vec3(0.);base=-1e3;`);"),
("`vertex=modelData(index);\n", "`vertex=modelData(index);base=pose.z;\n"),
("in float sunk;\nflat in vec3 column;\n", "in float sunk;\nflat in vec3 column;\nflat in float base;\n"),
("""// in front when seen from inside. The second value counts where the cutaway lowers a building, see
// closed() in citygl.cpp. There a far wall must not pass for the road behind it, so ask its tile.
""", """// in front when seen from inside. A model within one tile asks that tile, or its far wall would pass
// for the road behind it, and an underside must not pass for the roof below. The second value counts
// where the cutaway lowers a building, see closed() in citygl.cpp.
"""),
(" if(low && column.z==1.){back=vec3(column.xy,world.z-.5);front=vec3(column.xy,world.z+.5);}\n",
 " if(column.z==1.){back=vec3(column.xy,world.z-.5);front=vec3(column.xy,world.z+.5);}\n if(abs(world.z-base)<.01)back=front;\n"),
])
edit('game/ui/tileview/live3d/plugin.cpp', [
("""		// A collapse changes the city many times. Build it once, when that is over.
		if (requested != latest && !pending.valid() && (!this->city || now - changed > 1s))
""", """		// A collapse changes the city many times. Build it once, when that is over. A paused game
		// may hold a building up long after the hit that brings it down.
		const bool falls = std::any_of(frame.objects, frame.objects + frame.objectCount,
		                               [](const OASceneObject &object) { return object.cell; });
		if (requested != latest && !pending.valid() &&
		    (!this->city || (!falls && now - changed > 1s)))
"""),
("""		const bool falls = std::any_of(frame.objects, frame.objects + frame.objectCount,
		                               [](const OASceneObject &object) { return object.cell; });
		if (!falls && pending""", """		if (!falls && pending"""),
])
edit('game/ui/tileview/tileplugin.cpp', [
("""		if (!part->falling || !part->tileObject)
			continue;
		++count.falling;
""", """		if (!part->tileObject || !(part->falling || part->willCollapse()))
			continue;
"""),
("""		                   from.y < 100 && from.z < 10;
""", """		                   from.y < 100 && from.z < 10;
		const int cell = known ? 1 + from.x + 100 * from.y + 10000 * from.z : 0;
		if (!part->falling)
		{
			// It still stands as a part of the city, which needs no picture of it.
			if (cell)
				objects.emplace_back().cell = cell;
			continue;
		}
		++count.falling;
"""),
("""				if (object && known)
					object->cell = 1 + from.x + 100 * from.y + 10000 * from.z;
""", """				if (object)
					object->cell = cell;
"""),
])
edit('game/ui/tileview/tilerenderer.h', [
("""		int32_t cell;      // where a falling part of the city stood, one more than its index in
		                   // the layout; zero for everything else
""", """		int32_t cell;      // where a falling part of the city stood, one more than its index in
		                   // the layout; zero for everything else. A part that still stands but
		                   // is about to fall has no sprite.
"""),
])
