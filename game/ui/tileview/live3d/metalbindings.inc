// Scene commands use the context selected by ExplorerGL::open, restored on scope exit.
void metalResolveTo(GLuint frame, GLuint resolved) { current->frames[frame].resolve = resolved; }
void metalFinishResolve() { current->finish(true); }
void glGenTextures(int n, GLuint *p) { current->glGenTextures(n, p); }
void glDeleteTextures(int n, const GLuint *p) { current->glDeleteTextures(n, p); }
void glActiveTexture(GLenum unit) { current->glActiveTexture(unit); }
void glBindTexture(GLenum t, GLuint id) { current->glBindTexture(t, id); }
void glTexParameteri(GLenum t, GLenum k, int v) { current->glTexParameteri(t, k, v); }
void glPixelStorei(GLenum k, int v) { current->glPixelStorei(k, v); }
void glGenerateMipmap(GLenum t) { current->glGenerateMipmap(t); }
void glTexImage2D(GLenum t, int l, int f, int w, int h, int b, GLenum fmt, GLenum type,
                  const void *p)
{
	current->glTexImage2D(t, l, f, w, h, b, fmt, type, p);
}
void glTexImage3D(GLenum t, int l, int f, int w, int h, int d, int b, GLenum fmt, GLenum type,
                  const void *p)
{
	current->glTexImage3D(t, l, f, w, h, d, b, fmt, type, p);
}
void glTexSubImage2D(GLenum t, int l, int x, int y, int w, int h, GLenum f, GLenum type,
                     const void *p)
{
	current->glTexSubImage2D(t, l, x, y, w, h, f, type, p);
}
void glTexSubImage3D(GLenum t, int l, int x, int y, int z, int w, int h, int d, GLenum f,
                     GLenum type, const void *p)
{
	current->glTexSubImage3D(t, l, x, y, z, w, h, d, f, type, p);
}
void glTexStorage2D(GLenum t, int levels, GLenum f, int w, int h)
{
	current->glTexStorage2D(t, levels, f, w, h);
}
void glTexStorage3D(GLenum t, int levels, GLenum f, int w, int h, int d)
{
	current->glTexStorage3D(t, levels, f, w, h, d);
}
void glGenRenderbuffers(int n, GLuint *p) { current->glGenRenderbuffers(n, p); }
void glBindRenderbuffer(GLenum t, GLuint id) { current->glBindRenderbuffer(t, id); }
void glRenderbufferStorage(GLenum t, GLenum f, int w, int h)
{
	current->glRenderbufferStorage(t, f, w, h);
}
void glRenderbufferStorageMultisample(GLenum t, int samples, GLenum f, int w, int h)
{
	current->glRenderbufferStorageMultisample(t, samples, f, w, h);
}
void glGenFramebuffers(int n, GLuint *p) { current->glGenFramebuffers(n, p); }
void glBindFramebuffer(GLenum t, GLuint id) { current->glBindFramebuffer(t, id); }
void glFramebufferRenderbuffer(GLenum t, GLenum a, GLenum type, GLuint id)
{
	current->glFramebufferRenderbuffer(t, a, type, id);
}
void glFramebufferTexture2D(GLenum t, GLenum a, GLenum type, GLuint id, int level)
{
	current->glFramebufferTexture2D(t, a, type, id, level);
}
GLenum glCheckFramebufferStatus(GLenum t) { return current->glCheckFramebufferStatus(t); }
void glDrawBuffers(int n, const GLenum *p) { current->glDrawBuffers(n, p); }
void glReadBuffer(GLenum b) { current->glReadBuffer(b); }
void glInvalidateFramebuffer(GLenum t, int n, const GLenum *p)
{
	current->glInvalidateFramebuffer(t, n, p);
}
void glClear(GLbitfield bits) { current->glClear(bits); }
void glClearColor(float r, float g, float b, float a) { current->glClearColor(r, g, b, a); }
void glBlitFramebuffer(int x, int y, int w, int h, int u, int v, int dw, int dh, GLbitfield mask,
                       GLenum filter)
{
	current->glBlitFramebuffer(x, y, w, h, u, v, dw, dh, mask, filter);
}

void glGenBuffers(int n, GLuint *p)
{
	for (int i = 0; i < n; ++i)
	{
		p[i] = current->buffers.size();
		current->buffers.push_back(nil);
	}
}
void glDeleteBuffers(int n, const GLuint *p)
{
	for (int i = 0; i < n; ++i)
		current->buffers[p[i]] = nil;
}
static GLuint &bufferBinding(GLenum t)
{
	return t == GL_ARRAY_BUFFER ? current->array : current->meshes[current->mesh].indices;
}
void glBindBuffer(GLenum t, GLuint id) { bufferBinding(t) = id; }
void glBufferData(GLenum t, GLsizeiptr size, const void *p, GLenum)
{
	// Already encoded draws retain their old storage until the GPU finishes.
	auto &buffer = current->buffers[bufferBinding(t)];
	buffer = size ? [current->device newBufferWithLength:size options:MTLResourceStorageModeShared]
	              : nil;
	if (size && !buffer)
		return current->fail("Buffer allocation failed");
	if (size && p)
		std::memcpy(buffer.contents, p, size);
}
void glGenVertexArrays(int n, GLuint *p)
{
	for (int i = 0; i < n; ++i)
	{
		p[i] = current->meshes.size();
		current->meshes.emplace_back();
	}
}
void glDeleteVertexArrays(int n, const GLuint *p)
{
	for (int i = 0; i < n; ++i)
		current->meshes[p[i]] = {};
}
void glBindVertexArray(GLuint id) { current->mesh = id; }
static Attribute &attribute(GLuint slot) { return current->meshes[current->mesh].inputs.at(slot); }
void glEnableVertexAttribArray(GLuint i) { attribute(i).enabled = true; }
void glDisableVertexAttribArray(GLuint i) { attribute(i).enabled = false; }
void glVertexAttribPointer(GLuint i, int n, GLenum type, bool normalized, int stride,
                           const void *offset)
{
	static constexpr MTLVertexFormat formats[][4] = {
	    {MTLVertexFormatFloat, MTLVertexFormatFloat2, MTLVertexFormatFloat3, MTLVertexFormatFloat4},
	    {MTLVertexFormatShort, MTLVertexFormatShort2, MTLVertexFormatShort3, MTLVertexFormatShort4},
	    {MTLVertexFormatUShort, MTLVertexFormatUShort2, MTLVertexFormatUShort3,
	     MTLVertexFormatUShort4}};
	if (normalized || n < 1 || n > 4 ||
	    (type != GL_FLOAT && type != GL_SHORT && type != GL_UNSIGNED_SHORT))
		return current->fail("Unsupported vertex format");
	auto &input = attribute(i);
	input.buffer = current->array;
	input.offset = reinterpret_cast<size_t>(offset);
	input.stride = stride ? stride : n * (type == GL_FLOAT ? 4 : 2);
	input.format = formats[type == GL_FLOAT ? 0 : type == GL_SHORT ? 1 : 2][n - 1];
}
void glVertexAttribIPointer(GLuint i, int n, GLenum t, int stride, const void *p)
{
	glVertexAttribPointer(i, n, t, false, stride, p);
}
void glVertexAttribDivisor(GLuint i, GLuint divisor) { attribute(i).divisor = divisor; }
void glVertexAttrib1f(GLuint i, float x) { current->constantInputs[i] = {x, 0, 0, 1}; }
void glVertexAttrib3f(GLuint i, float x, float y, float z)
{
	current->constantInputs[i] = {x, y, z, 1};
}
void glVertexAttrib3fv(GLuint i, const float *p) { glVertexAttrib3f(i, p[0], p[1], p[2]); }
void glVertexAttrib4f(GLuint i, float x, float y, float z, float w)
{
	current->constantInputs[i] = {x, y, z, w};
}
void glVertexAttrib4fv(GLuint i, const float *p) { glVertexAttrib4f(i, p[0], p[1], p[2], p[3]); }
void glVertexAttribI4ui(GLuint i, GLuint x, GLuint y, GLuint z, GLuint w)
{
	const GLuint values[] = {x, y, z, w};
	std::memcpy(current->constantInputs[i].data(), values, sizeof(values));
}
void glUseProgram(GLuint id) { current->program = id; }
int glGetUniformLocation(GLuint id, const char *name)
{
	if (!id)
		return -1;
	const auto &locations = current->programs.at(id - 1).locations;
	auto it = locations.find(name);
	return it == locations.end() ? -1 : it->second;
}
void glUniform1i(int i, int x) { current->write(i, &x, 4); }
void glUniform1ui(int i, unsigned x) { current->write(i, &x, 4); }
void glUniform1f(int i, float x) { current->write(i, &x, 4); }
void glUniform2f(int i, float x, float y)
{
	float v[]{x, y};
	current->write(i, v, 8);
}
void glUniform3f(int i, float x, float y, float z)
{
	float v[]{x, y, z};
	current->write(i, v, 12);
}
void glUniform4f(int i, float x, float y, float z, float w)
{
	float v[]{x, y, z, w};
	current->write(i, v, 16);
}
void glUniform2fv(int i, int n, const float *v) { current->write(i, v, 8, n); }
void glUniform3fv(int i, int n, const float *v) { current->write(i, v, 12, n); }
void glUniform4fv(int i, int n, const float *v) { current->write(i, v, 16, n); }
void glUniform4iv(int i, int n, const int *v) { current->write(i, v, 16, n); }
void glUniform4uiv(int i, int n, const unsigned *v) { current->write(i, v, 16, n); }
void glUniformMatrix3fv(int i, int n, bool, const float *v) { current->write(i, v, 12, 3 * n, 16); }
void glUniformMatrix4fv(int i, int n, bool, const float *v) { current->write(i, v, 64, n); }

static void toggle(GLenum mode, bool on)
{
	switch (mode)
	{
		case GL_DEPTH_TEST:
			current->depthTest = on;
			break;
		case GL_STENCIL_TEST:
			current->stencil = on;
			break;
		case GL_BLEND:
			current->blend = on;
			break;
		case GL_CULL_FACE:
			current->cull = on;
			break;
		case GL_POLYGON_OFFSET_FILL:
			current->offset = on;
			break;
		case GL_SCISSOR_TEST:
			current->scissoring = on;
			break;
		default:
			current->fail("Unknown render state");
	}
}
void glEnable(GLenum mode) { toggle(mode, true); }
void glDisable(GLenum mode) { toggle(mode, false); }
void glDepthFunc(GLenum func) { current->depthFunc = func; }
void glDepthMask(bool enabled) { current->depthWrite = enabled; }
void glStencilFunc(GLenum func, int ref, unsigned mask)
{
	current->stencilFunc = func;
	current->reference = ref;
	current->mask = mask;
}
void glStencilOp(GLenum, GLenum, GLenum pass) { current->stencilPass = pass; }
void glBlendFunc(GLenum s, GLenum d) { glBlendFuncSeparate(s, d, s, d); }
void glBlendFuncSeparate(GLenum s, GLenum d, GLenum sa, GLenum da)
{
	current->factors = {s, d, sa, da};
}
void glBlendColor(float, float, float, float a) { current->opacity = a; }
void glColorMask(bool enabled, bool, bool, bool) { current->colorWrite = enabled; }
void glFrontFace(GLenum winding) { current->clockwise = winding == GL_CW; }
void glPolygonOffset(float slope, float bias)
{
	current->slope = slope;
	current->bias = bias;
}
void glViewport(int x, int y, int w, int h)
{
	current->view = {double(x), double(y), double(w), double(h), 0, 1};
}
void glScissor(int x, int y, int w, int h)
{
	current->scissor = {NSUInteger(std::max(0, x)), NSUInteger(std::max(0, y)),
	                    NSUInteger(std::max(0, w + std::min(0, x))),
	                    NSUInteger(std::max(0, h + std::min(0, y)))};
}
void glGetIntegerv(GLenum key, int *out)
{
	switch (key)
	{
		case GL_FRAMEBUFFER_BINDING:
			*out = current->drawFrame;
			break;
		case GL_CURRENT_PROGRAM:
			*out = current->program;
			break;
		case GL_DRAW_BUFFER1:
			*out = current->draws[1];
			break;
		case GL_MAX_SAMPLES:
			*out = [current->device supportsTextureSampleCount:4] ? 4 : 1;
			break;
		case GL_BLEND_SRC_RGB:
		case GL_BLEND_DST_RGB:
		case GL_BLEND_SRC_ALPHA:
		case GL_BLEND_DST_ALPHA:
			*out = current->factors[key - GL_BLEND_SRC_RGB];
			break;
		default:
			current->fail("Unknown render query");
			*out = 0;
	}
}
GLenum glGetError() { return current->error ? 1 : GL_NO_ERROR; }
void glFlush() { current->submit(); }
void glDrawArrays(GLenum mode, int first, int n) { current->draw(mode, first, n, 1, false, 0); }
void glDrawArraysInstanced(GLenum mode, int first, int n, int instances)
{
	current->draw(mode, first, n, instances, false, 0);
}
void glDrawElements(GLenum mode, int n, GLenum type, const void *offset)
{
	glDrawElementsInstanced(mode, n, type, offset, 1);
}
void glDrawElementsInstanced(GLenum mode, int n, GLenum type, const void *offset, int instances)
{
	if (type != GL_UNSIGNED_INT)
		return current->fail("Unsupported index type");
	current->draw(mode, 0, n, instances, true, reinterpret_cast<size_t>(offset));
}
