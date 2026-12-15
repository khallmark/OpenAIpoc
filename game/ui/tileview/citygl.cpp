#include "game/ui/tileview/citygl.h"
#include "cityshaders.h"
#include <EGL/egl.h>
#include <GLES3/gl3.h>
#include <SDL.h>
#include <algorithm>
#include <iostream>

namespace OpenApoc
{
using namespace City3D;
namespace
{
// SDL can already own an EGL context on this thread. Never leave the city
// context current when the framework uploads the resulting RGBImage.
struct RestoreContext
{
	SDL_Window *window = SDL_GL_GetCurrentWindow();
	SDL_GLContext context = SDL_GL_GetCurrentContext();
	EGLenum api = eglQueryAPI();
	RestoreContext()
	{
		// GLX and EGL cannot both own this thread, even with separate surfaces.
		if (context)
			SDL_GL_MakeCurrent(window, nullptr);
	}
	~RestoreContext()
	{
		if (auto current = eglGetCurrentDisplay())
			eglMakeCurrent(current, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
		eglBindAPI(api);
		if (context)
			SDL_GL_MakeCurrent(window, context);
	}
};

bool attach(GLuint program, GLenum kind, const char *source)
{
	auto shader = glCreateShader(kind);
	glShaderSource(shader, 1, &source, nullptr);
	glCompileShader(shader);
	GLint compiled = 0;
	glGetShaderiv(shader, GL_COMPILE_STATUS, &compiled);
	if (compiled)
		glAttachShader(program, shader);
	else
	{
		char message[2048]{};
		glGetShaderInfoLog(shader, sizeof(message), nullptr, message);
		std::cerr << "City shader: " << message << '\n';
	}
	glDeleteShader(shader);
	return compiled;
}

template <typename T> void buffer(GLenum target, const std::vector<T> &data)
{
	GLuint name;
	glGenBuffers(1, &name);
	glBindBuffer(target, name);
	glBufferData(target, data.size() * sizeof(T), data.data(), GL_STATIC_DRAW);
}

void attributes(GLenum type, int stride)
{
	for (int i = 0; i < 2; i++)
	{
		glEnableVertexAttribArray(i);
		glVertexAttribPointer(i, 4, type, GL_FALSE, stride,
		                      reinterpret_cast<void *>(i * stride / 2));
	}
}
} // namespace

struct CityGL::State
{
	EGLDisplay display = EGL_NO_DISPLAY;
	EGLContext context = EGL_NO_CONTEXT;
	EGLSurface surface = EGL_NO_SURFACE;
	EGLConfig config{};
	Vec2<int> viewport{};
	GLuint program = 0, detail = 0, frame = 0, color = 0, depth = 0;
	std::vector<Colour> colours;
	struct Batch
	{
		Point center;
		double radius;
		int first, count;
	};
	std::vector<Batch> chunks, instances;

	~State()
	{
		// All GL objects are private to this context. The display may be shared.
		if (surface)
			eglDestroySurface(display, surface);
		if (context)
			eglDestroyContext(display, context);
	}

	GLint uniform(const char *name) const { return glGetUniformLocation(program, name); }

	bool open()
	{
		if (!eglBindAPI(EGL_OPENGL_ES_API))
			return false;
		if (!context)
		{
			display = eglGetDisplay(EGL_DEFAULT_DISPLAY);
			const EGLint format[] = {EGL_SURFACE_TYPE,
			                         EGL_PBUFFER_BIT,
			                         EGL_RENDERABLE_TYPE,
			                         EGL_OPENGL_ES3_BIT,
			                         EGL_RED_SIZE,
			                         8,
			                         EGL_GREEN_SIZE,
			                         8,
			                         EGL_BLUE_SIZE,
			                         8,
			                         EGL_ALPHA_SIZE,
			                         8,
			                         EGL_DEPTH_SIZE,
			                         24,
			                         EGL_NONE};
			EGLint n = 0;
			if (!display || !eglInitialize(display, nullptr, nullptr) ||
			    !eglChooseConfig(display, format, &config, 1, &n) || !n)
				return false;
			const EGLint version[] = {EGL_CONTEXT_CLIENT_VERSION, 3, EGL_NONE};
			context = eglCreateContext(display, config, EGL_NO_CONTEXT, version);
			if (!context)
				return false;
			const EGLint dims[] = {EGL_WIDTH, 1, EGL_HEIGHT, 1, EGL_NONE};
			surface = eglCreatePbufferSurface(display, config, dims);
		}
		return surface && eglMakeCurrent(display, surface, surface, context);
	}

	bool resize(Vec2<int> size)
	{
		if (size == viewport)
			return true;
		if (!frame)
		{
			glGenFramebuffers(1, &frame);
			glBindFramebuffer(GL_FRAMEBUFFER, frame);
			glGenRenderbuffers(1, &color);
			glGenRenderbuffers(1, &depth);
		}
		glBindRenderbuffer(GL_RENDERBUFFER, color);
		glRenderbufferStorage(GL_RENDERBUFFER, GL_RGBA8, size.x, size.y);
		glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, color);
		glBindRenderbuffer(GL_RENDERBUFFER, depth);
		glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH24_STENCIL8, size.x, size.y);
		glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_STENCIL_ATTACHMENT, GL_RENDERBUFFER,
		                          depth);
		viewport = size;
		return glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE;
	}

	void geometry(const CityMesh &mesh)
	{
		// Match the JS order as well as the geometry: coplanar faces use GL_LESS.
		std::array<std::vector<const CityMesh::Face *>, 400> groups;
		for (auto &f : mesh.faces)
			groups[f.cell.y / 5 * 20 + f.cell.x / 5].push_back(&f);
		using RectVertex = std::array<uint16_t, 8>;
		std::vector<RectVertex> vertices;
		std::vector<GLuint> indices;
		vertices.reserve(mesh.faces.size() * 4);
		indices.reserve(mesh.faces.size() * 6);
		for (int i = 0; i < 400; i++)
		{
			chunks.push_back({{i % 20 * 160 + 80, i / 20 * 160 + 80, 0},
			                  114,
			                  int(indices.size()),
			                  int(groups[i].size() * 6)});
			for (auto face : groups[i])
			{
				auto &f = *face;
				GLuint base = vertices.size(), a = base + 1, b = base + 2;
				if (f.direction == 1 || f.direction == 2)
					std::swap(a, b);
				indices.insert(indices.end(), {base, a, b, b, a, base + 3});
				vertices.insert(
				    vertices.end(), 4,
				    RectVertex{uint16_t(f.cell.x), uint16_t(f.cell.y), uint16_t(f.cell.z + f.layer),
				               uint16_t(f.direction + 8 * f.plane), uint16_t(f.u + 32 * f.v),
				               uint16_t(f.width + 64 * f.height), uint16_t(f.tile),
				               uint16_t(f.rear)});
			}
		}
		buffer(GL_ARRAY_BUFFER, vertices);
		buffer(GL_ELEMENT_ARRAY_BUFFER, indices);
		attributes(GL_UNSIGNED_SHORT, sizeof(RectVertex));
		glGenVertexArrays(1, &detail);
		glBindVertexArray(detail);
		using Vertex = std::array<float, 8>;
		std::vector<Vertex> data;
		size_t count = 0;
		for (auto &item : mesh.scene.instances)
			count += item.model->quads.size() * 6;
		data.reserve(count);
		for (auto &item : mesh.scene.instances)
		{
			instances.push_back(
			    {item.center, item.radius, int(data.size()), int(item.model->quads.size() * 6)});
			for (auto &q : item.model->quads)
				for (int j : {0, 1, 2, 0, 2, 3})
				{
					Vec3<float> p = item.world(q.points[j]);
					data.push_back({p.x, p.y, p.z, q.light, q.uv[j].x, q.uv[j].y,
					                float(q.index >= 0), float(item.model->receiveShadows)});
				}
		}
		buffer(GL_ARRAY_BUFFER, data);
		attributes(GL_FLOAT, sizeof(Vertex));
		glBindVertexArray(0);
	}

	void draw(const CityCamera *camera = nullptr, bool reference = false)
	{
		auto visible = [&](const Batch &batch)
		{
			if (!camera)
				return true;
			auto p = camera->project({batch.center.x, batch.center.y, 80});
			double pitch = camera->pitch * pi / 180;
			return std::abs(p.x) <= viewport.x / 2. + camera->scale * batch.radius &&
			       std::abs(p.y) <=
			           viewport.y / 2. + camera->scale * (batch.radius * sin(pitch) +
			                                              80 * sqrt(2. / 3) * cos(pitch));
		};
		for (bool custom : {false, true})
		{
			if (custom && reference)
				break;
			glBindVertexArray(custom ? detail : 0);
			glUniform1i(uniform("detail"), custom);
			if (!custom && camera)
				glEnable(GL_CULL_FACE);
			else
				glDisable(GL_CULL_FACE);
			int first = -1, end = 0;
			auto flush = [&]()
			{
				if (first < 0)
					return;
				if (custom)
					glDrawArrays(GL_TRIANGLES, first, end - first);
				else
					glDrawElements(GL_TRIANGLES, end - first, GL_UNSIGNED_INT,
					               reinterpret_cast<void *>(first * sizeof(GLuint)));
				first = -1;
			};
			for (auto &batch : custom ? instances : chunks)
			{
				if (!visible(batch))
					flush();
				else
				{
					if (first < 0)
						first = batch.first;
					end = batch.first + batch.count;
				}
			}
			flush();
		}
	}

	bool init(const CityMesh &mesh)
	{
		program = glCreateProgram();
		if (!attach(program, GL_VERTEX_SHADER, cityVertex) ||
		    !attach(program, GL_FRAGMENT_SHADER, cityFragment))
			return false;
		glLinkProgram(program);
		GLint linked = 0;
		glGetProgramiv(program, GL_LINK_STATUS, &linked);
		if (!linked)
			return false;
		glUseProgram(program);
		glEnable(GL_DEPTH_TEST);
		glFrontFace(GL_CW);
		geometry(mesh);
		GLuint textures[4];
		glGenTextures(4, textures);
		for (int unit : {0, 1, 3, 2})
		{
			glActiveTexture(GL_TEXTURE0 + unit);
			glBindTexture(GL_TEXTURE_2D, textures[unit]);
			glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER,
			                unit ? GL_LINEAR : GL_LINEAR_MIPMAP_LINEAR);
			if (unit == 2)
				continue;
			for (auto axis : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T})
				glTexParameteri(GL_TEXTURE_2D, axis, GL_CLAMP_TO_EDGE);
			if (unit == 0)
				glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, 3);
			else
				glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, 3200, 3200, 0, GL_RED, GL_UNSIGNED_BYTE,
				             (unit == 1 ? mesh.scene.shade : mesh.scene.referenceShade).data());
		}
		glUniform1i(uniform("sunDepth"), 2);
		glUniform1i(uniform("shadows"), 1);
		constexpr int size = 3376;
		glTexStorage2D(GL_TEXTURE_2D, 1, GL_DEPTH_COMPONENT16, size, size);
		glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE);
		GLuint frame;
		glGenFramebuffers(1, &frame);
		glBindFramebuffer(GL_FRAMEBUFFER, frame);
		glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, textures[2], 0);
		glBindTexture(GL_TEXTURE_2D, 0);
		const GLenum none = GL_NONE;
		glDrawBuffers(1, &none);
		glReadBuffer(GL_NONE);
		if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE)
			return false;
		glViewport(0, 0, size, size);
		glClear(GL_DEPTH_BUFFER_BIT);
		glEnable(GL_POLYGON_OFFSET_FILL);
		glPolygonOffset(1.25, 6);
		glUniform1i(uniform("casting"), 1);
		draw();
		glUniform1i(uniform("casting"), 0);
		glDisable(GL_POLYGON_OFFSET_FILL);
		glBindFramebuffer(GL_FRAMEBUFFER, 0);
		glDeleteFramebuffers(1, &frame);
		glBindTexture(GL_TEXTURE_2D, textures[2]);
		glActiveTexture(GL_TEXTURE0);
		return glGetError() == GL_NO_ERROR;
	}

	void paint(const CityMesh &mesh, const std::vector<Colour> &palette)
	{
		if (colours == palette)
			return;
		colours = palette;
		auto indexed = palette;
		indexed.resize(256);
		indexed[0] = COLOUR_BLACK;
		std::vector<Colour> data(mesh.scene.atlas.size());
		for (size_t i = 0; i < data.size(); i++)
			data[i] = indexed[mesh.scene.atlas[i]];
		// Raw projection distinguishes original sprite pixels from filled gaps.
		for (size_t t = 0; t < mesh.tiles.size(); t++)
			for (int y = 0; y < 49; y++)
				for (int x = 0; x < 65; x++)
					data[(t / 32 * 64 + y + 8) * atlasWidth + t % 32 * 80 + x + 8].a =
					    mesh.tiles[t].sprite[y * 65 + x] ? 255 : 0;
		glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, atlasWidth, atlasHeight, 0, GL_RGBA,
		             GL_UNSIGNED_BYTE, data.data());
		glGenerateMipmap(GL_TEXTURE_2D);
	}
};

bool CityGL::render(const CityMesh &mesh, const CityCamera &camera, Vec2<int> size,
                    const std::vector<Colour> &palette, Colour *pixels, CityMesh::Style style)
{
	if (mesh.scene.atlas.size() != atlasWidth * atlasHeight)
		return false;
	RestoreContext restore;
	if (!state)
		state = mksp<State>();
	auto &s = *state;
	if (!s.open() || (!s.program && !s.init(mesh)) || !s.resize(size))
		return false;
	s.paint(mesh, palette);
	bool upscale = style == CityMesh::Style::Upscaled;
	int mode = style == CityMesh::Style::Projection ? 1 : style == CityMesh::Style::Voxels ? 2 : 0;
	glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, upscale ? GL_LINEAR : GL_NEAREST);
	glViewport(0, 0, size.x, size.y);
	glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
	double yaw = camera.yaw * pi / 180, pitch = camera.pitch * pi / 180;
	glUniform3f(s.uniform("center"), camera.center.x, camera.center.y, camera.center.z);
	glUniform4f(s.uniform("angle"), cos(yaw), sin(yaw), sin(pitch), sqrt(2. / 3) * cos(pitch));
	glUniform2f(s.uniform("scale"), camera.scale * 2 / size.x, camera.scale * 2 / size.y);
	glUniform1i(s.uniform("lighting"), mesh.lighting);
	glUniform1i(s.uniform("dusk"), mesh.dusk);
	glUniform1i(s.uniform("upscale"), upscale);
	glUniform1i(s.uniform("unpainted"), style == CityMesh::Style::Mesh);
	glUniform1i(s.uniform("style"), mode);
	glUniform1i(s.uniform("shadows"), mode ? 3 : 1);
	s.draw(&camera, mode != 0);
	glReadPixels(0, 0, size.x, size.y, GL_RGBA, GL_UNSIGNED_BYTE, pixels);
	for (int y = 0; y < size.y / 2; y++)
		std::swap_ranges(pixels + y * size.x, pixels + (y + 1) * size.x,
		                 pixels + (size.y - 1 - y) * size.x);
	return glGetError() == GL_NO_ERROR;
}
} // namespace OpenApoc
