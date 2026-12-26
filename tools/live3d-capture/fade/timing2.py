# Timing switches for 1058c8bf3. OA_HAZE stops after a step, OA_FAST turns on trial shortcuts. Never commit it.
import pathlib
p=pathlib.Path('game/ui/tileview/citygl.cpp'); s=p.read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
sub('struct CityGL::State : ExplorerGL\n{','''static int hazeStage()
{
	static const char *text = getenv("OA_HAZE");
	static const int stage = text ? atoi(text) : 9;
	return stage;
}
static bool fastTrial(char what)
{
	static const char *text = getenv("OA_FAST");
	return text && strchr(text, what);
}
static std::string trialShader(const char *source, bool haze)
{
	std::string text = source;
	const auto swap = [&](const std::string &from, const std::string &to)
	{
		const auto at = text.find(from);
		if (at == std::string::npos)
			std::cerr << "TRIAL: missing " << from << std::endl;
		else
			text.replace(at, from.size(), to);
	};
	if (fastTrial('c'))
		swap("uniform bool inMotion;", haze ? "const bool inMotion=true;" : "const bool inMotion=false;");
	if (fastTrial('l'))
		swap("i<lampSlots;i++", "i<(inMotion?0:lampSlots);i++");
	if (fastTrial('s'))
		swap("if(!inMotion && night>0. && world.z<20.)", "if(false)");
	return text;
}
// Give one program the uniforms of another.
static void copyUniforms(GLuint from, GLuint to)
{
	GLint count = 0;
	glGetProgramiv(to, GL_ACTIVE_UNIFORMS, &count);
	for (int i = 0; i < count; i++)
	{
		char name[128];
		GLint size;
		GLenum type;
		glGetActiveUniform(to, i, sizeof(name), nullptr, &size, &type, name);
		std::string base = name;
		if (const auto at = base.find('['); at != std::string::npos)
			base.resize(at);
		for (int k = 0; k < size; k++)
		{
			const auto one = size > 1 ? base + "[" + std::to_string(k) + "]" : base;
			const GLint a = glGetUniformLocation(from, one.c_str()), b = glGetUniformLocation(to, one.c_str());
			if (a < 0 || b < 0)
				continue;
			float f[16];
			GLint n = 0;
			switch (type)
			{
				case GL_FLOAT: glGetUniformfv(from, a, f); glUniform1fv(b, 1, f); break;
				case GL_FLOAT_VEC2: glGetUniformfv(from, a, f); glUniform2fv(b, 1, f); break;
				case GL_FLOAT_VEC3: glGetUniformfv(from, a, f); glUniform3fv(b, 1, f); break;
				case GL_FLOAT_VEC4: glGetUniformfv(from, a, f); glUniform4fv(b, 1, f); break;
				default: glGetUniformiv(from, a, &n); glUniform1i(b, n);
			}
		}
	}
}

struct CityGL::State : ExplorerGL
{
	GLuint hazeProgram = 0;''')
sub('program = link(cityVertex, cityFragment);','''program = link(cityVertex, trialShader(cityFragment, false).c_str());
		if (fastTrial('c'))
			hazeProgram = link(cityVertex, trialShader(cityFragment, true).c_str());''')
sub('if (faded && !s.haze(','if (faded && hazeStage() > 0 && !s.haze(')
sub('''		glUniform1i(uniform("inMotion"), true);
		glEnable(GL_DEPTH_TEST);
''','''		if (hazeStage() == 2)
			return true;
		const GLuint usual = program;
		if (hazeProgram)
		{
			glUseProgram(hazeProgram);
			copyUniforms(program, hazeProgram);
			program = hazeProgram;
		}
		glUniform1i(uniform("inMotion"), true);
		glEnable(GL_DEPTH_TEST);
''')
sub('''			glBlendColor(0, 0, 0, fade.opacity);
			show(fade.number);
''','''			glBlendColor(0, 0, 0, fade.opacity);
			if (hazeStage() == 4)
				lookFirst(camera, [&] { show(fade.number); });
			else if (hazeStage() > 4)
				show(fade.number);
''')
sub('''		glUniform1i(uniform("inMotion"), false);
		// Nobody''','''		glUniform1i(uniform("inMotion"), false);
		program = usual;
		glUseProgram(program);
		// Nobody''')
for inc in ('cstring','cstdlib','string'):
    if f'#include <{inc}>' not in s: s=s.replace('#include <algorithm>',f'#include <algorithm>\n#include <{inc}>',1)
p.write_text(s)
