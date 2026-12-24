# Timing switches for the old fade (3974a4f03). OA_HAZE: see timing.md. Never commit it.
import pathlib
p=pathlib.Path('game/ui/tileview/citygl.cpp'); s=p.read_text()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
sub('struct CityGL::State : ExplorerGL\n{','''static int hazeStage()
{
	static const char *text = getenv("OA_HAZE");
	static const int stage = text ? atoi(text) : 9;
	return stage;
}

struct CityGL::State : ExplorerGL
{''')
sub('glUniform1i(uniform("pierced"), !faded.empty());','glUniform1i(uniform("pierced"), !faded.empty() && hazeStage() > 0);')
sub('if (faded && !s.haze(','if (faded && hazeStage() > 1 && !s.haze(')
sub('''		const auto toward = camera.toward();
		glUseProgram(fallen);
		look(fallen, camera, viewport, false);
		glUniform3f(glGetUniformLocation(fallen, "toward"), toward.x, toward.y, toward.z);
		glUniform1f(glGetUniformLocation(fallen, "drop"), 0);
''','''		if (hazeStage() == 2)
			return true;
		const auto toward = camera.toward();
		glUseProgram(fallen);
		look(fallen, camera, viewport, false);
		glUniform3f(glGetUniformLocation(fallen, "toward"), toward.x, toward.y, toward.z);
		glUniform1f(glGetUniformLocation(fallen, "drop"), 0);
''')
sub('''			glBlendColor(0, 0, 0, fade.opacity);
			draw(&camera, false, nullptr, 0, &area->second);
''','''			glBlendColor(0, 0, 0, fade.opacity);
			// 4 rasterizes the colour pass without its light: the mask shader once more.
			if (hazeStage() == 4)
			{
				glUseProgram(fallen);
				std::swap(program, fallen);
				cells = &hazeCells;
				glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE);
				draw(&camera, false, nullptr, 0, &area->second);
				glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);
				cells = nullptr;
				std::swap(program, fallen);
				glUseProgram(program);
			}
			else if (hazeStage() > 4)
				draw(&camera, false, nullptr, 0, &area->second);
''')
p.write_text(s)
