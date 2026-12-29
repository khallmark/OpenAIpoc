#pragma once

#include "game/ui/tileview/explorergles.h"
#include "library/colour.h"
#include "library/vec.h"
#ifndef OPENAPOC_IOS_GLES
#include <EGL/egl.h>
#include <SDL.h>
#endif

namespace OpenApoc
{
// Restore the caller's thread-local context even when a render pass fails.
struct RestoreContext
{
#ifdef OPENAPOC_IOS_GLES
	void *previous;
	RestoreContext(const RestoreContext &) = delete;
	RestoreContext &operator=(const RestoreContext &) = delete;
#else
	SDL_Window *window = SDL_GL_GetCurrentWindow();
	SDL_GLContext context = SDL_GL_GetCurrentContext();
	EGLenum api = eglQueryAPI();
#endif
	RestoreContext();
	~RestoreContext();
};

struct ExplorerGL
{
#ifdef OPENAPOC_IOS_GLES
	void *context = nullptr;
	ExplorerGL() = default;
	ExplorerGL(const ExplorerGL &) = delete;
	ExplorerGL &operator=(const ExplorerGL &) = delete;
#else
	EGLDisplay display = EGL_NO_DISPLAY;
	EGLContext context = EGL_NO_CONTEXT;
	EGLSurface surface = EGL_NO_SURFACE;
	EGLConfig config{};
#endif
	Vec2<int> viewport{};
	GLuint frame = 0, color = 0, depth = 0, resolve = 0, resolvedColor = 0;
	GLuint transfer = 0;
	void *lent = nullptr;
	GLsizeiptr lentSize = 0;
	~ExplorerGL();
	bool open();
	bool resize(Vec2<int> size, int samples = 0);
	bool read(Colour *pixels);
	const Colour *lend(GLuint from);
	static GLuint link(const char *vertex, const char *fragment);
};
} // namespace OpenApoc
