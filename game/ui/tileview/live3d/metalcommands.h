#pragma once

#include <cstddef>

// The shared scene traversal uses GLES spelling. These are private C++ commands, not GL
// entry points: the Apple module needs neither GL headers nor a driver or context.
namespace OpenApoc
{
using GLuint = unsigned;
using GLenum = unsigned;
using GLbitfield = unsigned;
using GLint = int;
using GLsizei = int;
using GLfloat = float;
using GLboolean = bool;
using GLsizeiptr = std::ptrdiff_t;
using GLintptr = std::ptrdiff_t;
constexpr GLenum GL_NONE = 0, GL_FALSE = 0, GL_ZERO = 0, GL_NO_ERROR = 0, GL_TRUE = 1, GL_ONE = 1;
constexpr GLenum GL_COLOR_BUFFER_BIT = 1, GL_DEPTH_BUFFER_BIT = 2, GL_STENCIL_BUFFER_BIT = 4;
constexpr GLenum GL_TEXTURE_2D = 0xde1, GL_TEXTURE_3D = 0x806f, GL_TEXTURE_2D_ARRAY = 0x8c1a;
enum : GLenum
{
	GL_TEXTURE0 = 32,
	GL_TEXTURE1,
	GL_TEXTURE2,
	GL_TEXTURE3,
	GL_TEXTURE4,
	GL_TEXTURE5,
	GL_TEXTURE6,
	GL_TEXTURE7,
	GL_TEXTURE8,
	GL_TEXTURE9,
	GL_TEXTURE13 = GL_TEXTURE0 + 13,
	GL_TEXTURE14,
	GL_TEXTURE15,
	GL_TEXTURE_MIN_FILTER,
	GL_TEXTURE_MAG_FILTER,
	GL_TEXTURE_WRAP_S,
	GL_TEXTURE_WRAP_T,
	GL_TEXTURE_WRAP_R,
	GL_TEXTURE_MAX_LEVEL,
	GL_TEXTURE_COMPARE_MODE,
	GL_COMPARE_REF_TO_TEXTURE,
	GL_LINEAR,
	GL_NEAREST,
	GL_LINEAR_MIPMAP_LINEAR,
	GL_CLAMP_TO_EDGE,
	GL_RED,
	GL_RED_INTEGER,
	GL_RG,
	GL_RGB,
	GL_RGBA,
	GL_R8,
	GL_R8UI,
	GL_RG8,
	GL_RGB8,
	GL_SRGB8,
	GL_RGBA8,
	GL_SRGB8_ALPHA8,
	GL_RGBA32F,
	GL_DEPTH_COMPONENT,
	GL_DEPTH_COMPONENT16,
	GL_DEPTH_COMPONENT24,
	GL_DEPTH_STENCIL,
	GL_DEPTH24_STENCIL8,
	GL_UNSIGNED_INT_24_8,
	GL_UNPACK_ALIGNMENT,
	GL_UNSIGNED_BYTE,
	GL_UNSIGNED_INT,
	GL_SHORT,
	GL_UNSIGNED_SHORT,
	GL_FLOAT,
	GL_ARRAY_BUFFER,
	GL_ELEMENT_ARRAY_BUFFER,
	GL_STATIC_DRAW,
	GL_DYNAMIC_DRAW,
	GL_STREAM_DRAW,
	GL_TRIANGLE_STRIP,
	GL_TRIANGLES,
	GL_RENDERBUFFER,
	GL_FRAMEBUFFER,
	GL_DRAW_FRAMEBUFFER,
	GL_READ_FRAMEBUFFER,
	GL_FRAMEBUFFER_COMPLETE,
	GL_COLOR_ATTACHMENT0,
	GL_COLOR_ATTACHMENT1,
	GL_COLOR_ATTACHMENT2,
	GL_DEPTH_ATTACHMENT,
	GL_DEPTH_STENCIL_ATTACHMENT,
	GL_FRAMEBUFFER_BINDING,
	GL_DRAW_FRAMEBUFFER_BINDING = GL_FRAMEBUFFER_BINDING,
	GL_DRAW_BUFFER1,
	GL_CURRENT_PROGRAM,
	GL_MAX_SAMPLES,
	GL_DEPTH_TEST,
	GL_STENCIL_TEST,
	GL_CULL_FACE,
	GL_POLYGON_OFFSET_FILL,
	GL_SCISSOR_TEST,
	GL_BLEND,
	GL_BLEND_SRC_RGB,
	GL_BLEND_DST_RGB,
	GL_BLEND_SRC_ALPHA,
	GL_BLEND_DST_ALPHA,
	GL_CONSTANT_ALPHA,
	GL_ONE_MINUS_CONSTANT_ALPHA,
	GL_DST_ALPHA,
	GL_ONE_MINUS_DST_ALPHA,
	GL_ONE_MINUS_DST_COLOR,
	GL_SRC_ALPHA,
	GL_ONE_MINUS_SRC_ALPHA,
	GL_ALWAYS,
	GL_LESS,
	GL_LEQUAL,
	GL_EQUAL,
	GL_CW,
	GL_INCR,
	GL_KEEP,
	GL_REPLACE
};

void metalResolveTo(GLuint frame, GLuint resolved);
void metalFinishResolve();
void glGenTextures(int, GLuint *);
void glDeleteTextures(int, const GLuint *);
void glActiveTexture(GLenum);
void glBindTexture(GLenum, GLuint);
void glTexParameteri(GLenum, GLenum, int);
void glPixelStorei(GLenum, int);
void glGenerateMipmap(GLenum);
void glTexImage2D(GLenum, int, int, int, int, int, GLenum, GLenum, const void *);
void glTexImage3D(GLenum, int, int, int, int, int, int, GLenum, GLenum, const void *);
void glTexSubImage2D(GLenum, int, int, int, int, int, GLenum, GLenum, const void *);
void glTexSubImage3D(GLenum, int, int, int, int, int, int, int, GLenum, GLenum, const void *);
void glTexStorage2D(GLenum, int, GLenum, int, int);
void glTexStorage3D(GLenum, int, GLenum, int, int, int);
void glGenRenderbuffers(int, GLuint *);
void glBindRenderbuffer(GLenum, GLuint);
void glRenderbufferStorage(GLenum, GLenum, int, int);
void glRenderbufferStorageMultisample(GLenum, int, GLenum, int, int);
void glGenFramebuffers(int, GLuint *);
void glBindFramebuffer(GLenum, GLuint);
void glFramebufferRenderbuffer(GLenum, GLenum, GLenum, GLuint);
void glFramebufferTexture2D(GLenum, GLenum, GLenum, GLuint, int);
GLenum glCheckFramebufferStatus(GLenum);
void glDrawBuffers(int, const GLenum *);
void glReadBuffer(GLenum);
void glInvalidateFramebuffer(GLenum, int, const GLenum *);
void glClear(GLbitfield);
void glClearColor(float, float, float, float);
void glBlitFramebuffer(int, int, int, int, int, int, int, int, GLbitfield, GLenum);
void glGenBuffers(int, GLuint *);
void glDeleteBuffers(int, const GLuint *);
void glBindBuffer(GLenum, GLuint);
void glBufferData(GLenum, GLsizeiptr, const void *, GLenum);
void glGenVertexArrays(int, GLuint *);
void glDeleteVertexArrays(int, const GLuint *);
void glBindVertexArray(GLuint);
void glEnableVertexAttribArray(GLuint);
void glDisableVertexAttribArray(GLuint);
void glVertexAttribPointer(GLuint, int, GLenum, bool, int, const void *);
void glVertexAttribIPointer(GLuint, int, GLenum, int, const void *);
void glVertexAttribDivisor(GLuint, GLuint);
void glVertexAttrib1f(GLuint, float);
void glVertexAttrib3f(GLuint, float, float, float);
void glVertexAttrib3fv(GLuint, const float *);
void glVertexAttrib4f(GLuint, float, float, float, float);
void glVertexAttrib4fv(GLuint, const float *);
void glVertexAttribI4ui(GLuint, GLuint, GLuint, GLuint, GLuint);
void glUseProgram(GLuint);
int glGetUniformLocation(GLuint, const char *);
void glUniform1i(int, int);
void glUniform1ui(int, unsigned);
void glUniform1f(int, float);
void glUniform2f(int, float, float);
void glUniform3f(int, float, float, float);
void glUniform4f(int, float, float, float, float);
void glUniform2fv(int, int, const float *);
void glUniform3fv(int, int, const float *);
void glUniform4fv(int, int, const float *);
void glUniform4iv(int, int, const int *);
void glUniform4uiv(int, int, const unsigned *);
void glUniformMatrix3fv(int, int, bool, const float *);
void glUniformMatrix4fv(int, int, bool, const float *);
void glEnable(GLenum);
void glDisable(GLenum);
void glDepthFunc(GLenum);
void glDepthMask(bool);
void glStencilFunc(GLenum, int, unsigned);
void glStencilOp(GLenum, GLenum, GLenum);
void glBlendFunc(GLenum, GLenum);
void glBlendFuncSeparate(GLenum, GLenum, GLenum, GLenum);
void glBlendColor(float, float, float, float);
void glColorMask(bool, bool, bool, bool);
void glFrontFace(GLenum);
void glPolygonOffset(float, float);
void glViewport(int, int, int, int);
void glScissor(int, int, int, int);
void glGetIntegerv(GLenum, int *);
GLenum glGetError();
void glFlush();
void glDrawArrays(GLenum, int, int);
void glDrawArraysInstanced(GLenum, int, int, int);
void glDrawElements(GLenum, int, GLenum, const void *);
void glDrawElementsInstanced(GLenum, int, GLenum, const void *, int);
} // namespace OpenApoc
