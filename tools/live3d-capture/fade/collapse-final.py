"""The collapse fix on top of 99d2edd08."""
import pathlib
def edit(f, pairs):
    p = pathlib.Path(f); s = p.read_text()
    for a, b, n in pairs:
        assert s.count(a) == n, (s.count(a), a)
        s = s.replace(a, b)
    p.write_text(s)
edit('tools/bake_viewer_shaders.mjs', [
("""        const surface = `
float level(){return clamp(center.z,24.,60.)+4.*max(0.,center.z-200.);}
""", """        // For a part of a falling building the center moves up by `drop`, see State::fall(). The cut
        // stays where it was, so the part sinks behind it with its roof on.
        const surface = `
uniform float drop;
float level(){float z=center.z-drop;return clamp(z,24.,60.)+4.*max(0.,z-200.)+drop;}
""", 1),
("""bool leftOut(){
 if(column.z==2.)return false;
 if(sunk==0.)return world.z>max(level(),slope(column.z==1.?column.xy:world.xy))+.01;
""", """float shown(){return max(level(),slope(column.z==1.?column.xy:world.xy));}
// A hole with a part of the building over it has 128 more. Where the cutaway lowers that part, the
// hole stays closed and falls along with it. Else one would look through it into the building.
bool closed(){return shown()-drop<160.;}
bool leftOut(){
 if(column.z==2.)return false;
 if(sunk==0.)return world.z>shown()+.01;
""", 1),
("""uniform bool pierced;
void main(){
""", """uniform bool pierced;
bool away(uint value){return value==2u || (value==130u && !closed());}
void main(){
""", 1),
("  if(behind==2u || (behind==0u && cell(gone,world+.5*toward)==2u))discard;",
 "  if(away(behind) || (behind==0u && away(cell(gone,world+.5*toward))))discard;", 1),
("""uniform uint wanted;
void main(){
 uint behind=cell(cells,world-.5*toward);
 if((behind!=wanted && (behind!=0u || cell(cells,world+.5*toward)!=wanted)) || leftOut())discard;
""", """uniform uint wanted;
bool part(uint value){return value==wanted || (value==wanted+128u && closed());}
void main(){
 uint behind=cell(cells,world-.5*toward);
 if(!(part(behind) || (behind==0u && part(cell(cells,world+.5*toward)))) || leftOut())discard;
""", 1),
])
edit('game/ui/tileview/citygl.cpp', [
("""	// Leave out the cells that are gone. Returns whether that changed.
	std::vector<uint8_t> gone;
""", """	// Leave out the cells that are gone. Returns whether that changed. A hole right under a part
	// gets 128 more, here and in fall(), see closed() in tools/bake_viewer_shaders.mjs.
	static constexpr int layer = 100 * 100;
	std::vector<uint8_t> gone;
""", 1),
("""			if (any)
				upload(goneCells, now, owner);
""", """			if (any)
			{
				auto values = now;
				for (int part = layer; part < int(now.size()); part++)
					for (int cell = part - layer; now[part] == 1 && cell >= 0 && now[cell] == 2;
					     cell -= layer)
						values[cell] = 2 + 128;
				upload(goneCells, values, owner);
			}
""", 1),
("			id = std::min(id + 1, 255);\n", "			id = std::min(id + 1, 127);\n", 2),
("""				values[cell] = id;
		}
		upload(fallCells, values, owner);
""", """				values[cell] = id;
		}
		for (const auto &part : parts)
			for (int cell = part.cell - layer; cell >= 0 && gone[cell] == 2 && values[cell] == 1;
			     cell -= layer)
				values[cell] = values[part.cell] + 128;
		upload(fallCells, values, owner);
""", 1),
("""		glUniform3f(glGetUniformLocation(fallen, "toward"), toward.x, toward.y, toward.z);
		id = 1;
""", """		glUniform3f(glGetUniformLocation(fallen, "toward"), toward.x, toward.y, toward.z);
		// Mark where a part shows. A wall next to it, moved along with it, can still lie in the
		// plane where it stands, and would be painted over itself.
		glClear(GL_STENCIL_BUFFER_BIT);
		glEnable(GL_STENCIL_TEST);
		id = 1;
""", 1),
("""			glUniform1ui(glGetUniformLocation(fallen, "wanted"), id);
			std::swap(program, fallen);
""", """			glUniform1ui(glGetUniformLocation(fallen, "wanted"), id);
			glUniform1f(glGetUniformLocation(fallen, "drop"), drop);
			glStencilFunc(GL_ALWAYS, id, 255);
			glStencilOp(GL_KEEP, GL_KEEP, GL_REPLACE);
			std::swap(program, fallen);
""", 1),
("""			look(program, from, viewport, false);
			glDepthFunc(GL_EQUAL);
			draw(&from, false, nullptr, 0, &area);
			glDepthFunc(GL_LESS);
		}
		look(program, camera, viewport, false);
""", """			look(program, from, viewport, false);
			glUniform1f(uniform("drop"), drop);
			glDepthFunc(GL_EQUAL);
			glStencilFunc(GL_EQUAL, id, 255);
			glStencilOp(GL_KEEP, GL_KEEP, GL_KEEP);
			draw(&from, false, nullptr, 0, &area);
			glDepthFunc(GL_LESS);
		}
		glDisable(GL_STENCIL_TEST);
		glUniform1f(uniform("drop"), 0);
		look(program, camera, viewport, false);
""", 1),
])
edit('docs/solutions/native-tile-renderer.md', [
("""discard what is left out. Hills are lowered point by point, since they have no walls to
fill a step.
""", """discard what is left out. Hills are lowered point by point, since they have no walls to
fill a step. A building that collapses there sinks behind the same cut with its roof on,
and a storey shot out from under it stays closed until it is down.
""", 1),
])
