"""Replaces the 128 marker by a second value per cell for the cutaway. Run on top of collapse-final.py."""
import pathlib
def edit(f, pairs):
    p = pathlib.Path(f); s = p.read_text()
    for a, b in pairs:
        assert s.count(a) == 1, (s.count(a), a)
        s = s.replace(a, b)
    p.write_text(s)
edit('tools/bake_viewer_shaders.mjs', [
("""uint cell(usampler3D cells,vec3 at){return texelFetch(cells,clamp(ivec3(floor(at/vec3(32,32,16))),ivec3(0),ivec3(99,99,9)),0).r;}
""", ""),
("""// A hole with a part of the building over it has 128 more. Where the cutaway lowers that part, the
// hole stays closed and falls along with it. Else one would look through it into the building.
bool closed(){return shown()-drop<160.;}
""", """// The second value counts where the cutaway lowers a building, see closed() in citygl.cpp.
uint cell(usampler3D cells,vec3 at){
 uvec2 value=texelFetch(cells,clamp(ivec3(floor(at/vec3(32,32,16))),ivec3(0),ivec3(99,99,9)),0).rg;
 return shown()-drop<160.?value.g:value.r;
}
"""),
("""bool away(uint value){return value==2u || (value==130u && !closed());}
""", ""),
("  if(away(behind) || (behind==0u && away(cell(gone,world+.5*toward))))discard;",
 "  if(behind==2u || (behind==0u && cell(gone,world+.5*toward)==2u))discard;"),
("""bool part(uint value){return value==wanted || (value==wanted+128u && closed());}
""", ""),
(" if(!(part(behind) || (behind==0u && part(cell(cells,world+.5*toward)))) || leftOut())discard;",
 " if((behind!=wanted && (behind!=0u || cell(cells,world+.5*toward)!=wanted)) || leftOut())discard;"),
])
p = pathlib.Path('game/ui/tileview/citygl.cpp'); s = p.read_text()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
sub("""	// Upload a value for each cell, and for the hand-made surfaces in it that of their owner.
	void upload(Cells &to, const std::vector<uint8_t> &values, const std::vector<int> &owner)
	{
		std::vector<uint8_t> owned(values.size());
		for (size_t i = 0; i < owned.size(); i++)
			owned[i] = owner[i] < 0 ? 0 : values[owner[i]];
""", """	// The cutaway shows a building as a low block. Its columns stay closed while a part of them
	// stands and fall as one, or one would look inside. Give each column with a value above zero
	// that value in all its building parts.
	std::vector<uint8_t> closed(std::vector<uint8_t> values, const std::vector<uint8_t> &columns)
	{
		for (size_t i = 0; i < values.size(); i++)
			if (columns[i % 10000] && city->tiles[city->layout[i]].building)
				values[i] = columns[i % 10000];
		return values;
	}

	// Upload two values for each cell, the second for the cutaway, and for the hand-made
	// surfaces in it those of their owner.
	void upload(Cells &to, const std::vector<uint8_t> &open, const std::vector<uint8_t> &closed,
	            const std::vector<int> &owner)
	{
		std::vector<uint8_t> values(open.size() * 2), owned(values.size());
		for (size_t i = 0; i < open.size(); i++)
		{
			values[2 * i] = open[i];
			values[2 * i + 1] = closed[i];
		}
		for (size_t i = 0; i < owned.size(); i++)
			owned[i] = owner[i / 2] < 0 ? 0 : values[2 * owner[i / 2] + i % 2];
""")
sub("""			glTexImage3D(GL_TEXTURE_3D, 0, GL_R8UI, 100, 100, 10, 0, GL_RED_INTEGER,
""", """			glTexImage3D(GL_TEXTURE_3D, 0, GL_RG8UI, 100, 100, 10, 0, GL_RG_INTEGER,
""")
sub("""	// Leave out the cells that are gone. Returns whether that changed. A hole right under a part
	// gets 128 more, here and in fall(), see closed() in tools/bake_viewer_shaders.mjs.
	static constexpr int layer = 100 * 100;
	std::vector<uint8_t> gone;
	bool pierce(const std::vector<uint8_t> &now, const std::vector<int> &owner, bool falling)
	{
""", """	// Leave out the cells that are gone. Returns whether that changed.
	std::vector<uint8_t> gone;
	std::set<int> fell; // the columns that fell since the mesh was built
	bool pierce(const std::vector<uint8_t> &now, const std::vector<int> &owner,
	            const std::vector<Falling> &falling)
	{
		const auto before = fell.size();
		for (const auto &part : falling)
			fell.insert(part.cell % 10000);
""")
sub("		const bool changed = now != gone;\n", "		const bool changed = now != gone || fell.size() != before;\n")
sub("""				auto values = now;
				for (int part = layer; part < int(now.size()); part++)
					for (int cell = part - layer; now[part] == 1 && cell >= 0 && now[cell] == 2;
					     cell -= layer)
						values[cell] = 2 + 128;
				upload(goneCells, values, owner);
""", """				std::vector<uint8_t> columns(10000);
				for (size_t i = 0; i < now.size(); i++)
					if (now[i] == 1 && city->tiles[city->layout[i]].building)
						columns[i % 10000] = 1;
				for (int column : fell)
					columns[column] = 2;
				upload(goneCells, now, closed(now, columns), owner);
""")
sub("		if (falling || now == sunGone)\n", "		if (!falling.empty() || now == sunGone)\n")
sub("			upload(sunCells, now, owner);\n", "			upload(sunCells, now, now, owner);\n")
sub("""		int id = 1;
		for (const auto &[drop, group] : groups)
		{
			id = std::min(id + 1, 127);
			for (int cell : group)
				values[cell] = id;
		}
		for (const auto &part : parts)
			for (int cell = part.cell - layer; cell >= 0 && gone[cell] == 2 && values[cell] == 1;
			     cell -= layer)
				values[cell] = values[part.cell] + 128;
		upload(fallCells, values, owner);
""", """		int id = 1;
		for (const auto &[drop, group] : groups)
		{
			id = std::min(id + 1, 255);
			for (int cell : group)
				values[cell] = id;
		}
		// A column falls with its highest part, which holds the roof.
		std::map<int, int> highest;
		for (const auto &part : parts)
			highest[part.cell % 10000] = std::max(highest[part.cell % 10000], part.cell);
		std::vector<uint8_t> columns(10000);
		for (const auto &[column, cell] : highest)
			columns[column] = values[cell];
		upload(fallCells, values, closed(values, columns), owner);
""")
sub("			id = std::min(id + 1, 127);\n", "			id = std::min(id + 1, 255);\n")
sub("""		gone.clear();
		last.clear();
""", """		gone.clear();
		fell.clear();
		last.clear();
""")
sub("s.pierce(*gone, *owner, !falling->empty())", "s.pierce(*gone, *owner, *falling)")
p.write_text(s)
edit('docs/solutions/native-tile-renderer.md', [
("""A building that collapses there sinks behind the same cut with its roof on,
and a storey shot out from under it stays closed until it is down.
""", """A building that collapses there sinks behind the same cut with its roof on. Each of its
columns stays closed while any part of it stands and goes down as one piece.
""")])
