// Included in MetalScene after metaltextures.inc. Ground attaches names before allocating
// storage, and resizes it in place, so look up the Metal images when opening a pass.
struct Passes : Textures
{
	struct Attachment
	{
		GLuint name = 0;
		bool buffer = false;
	};
	struct Frame
	{
		Attachment colors[3], depth;
		GLuint resolve = 0;
		GLenum read = GL_COLOR_ATTACHMENT0;
		std::array<GLenum, 3> outputs{GL_COLOR_ATTACHMENT0, GL_NONE, GL_NONE};
	};
	std::vector<Frame> frames{Frame{}};
	GLuint drawFrame = 0, readFrame = 0;
	std::array<GLenum, 3> draws = frames[0].outputs;
	bool scissoring = false;
	MTLScissorRect scissor{};
	MTLClearColor clearColor{};
	id<MTLRenderCommandEncoder> activePass = nil;

	id<MTLTexture> image(Attachment a)
	{
		if (!a.name)
			return nil;
		return a.buffer ? renderbuffer(a.name) : texture(a.name);
	}
	id<MTLTexture> colorTarget(GLuint framebuffer, int index)
	{
		return image(frames[framebuffer].colors[index]);
	}
	id<MTLTexture> depthTarget(GLuint framebuffer) { return image(frames[framebuffer].depth); }

	void endPass() override { finish(false); }
	void finish(bool final)
	{
		if (!activePass)
			return;
		// A shadow update can interrupt the scene. Preserve samples until the final draw,
		// then resolve directly from tile memory without writing the multisample planes.
		if (const auto resolved = frames[drawFrame].resolve)
		{
			const auto action = final ? MTLStoreActionMultisampleResolve : MTLStoreActionStoreAndMultisampleResolve;
			for (int i = 0; i < 3; ++i)
				if (colorTarget(drawFrame, i))
					[activePass setColorStoreAction:action atIndex:i];
			const auto store = final ? MTLStoreActionDontCare : MTLStoreActionStore;
			[activePass setDepthStoreAction:depthTarget(resolved) ? action : store];
			if (depthTarget(drawFrame).pixelFormat == MTLPixelFormatDepth32Float_Stencil8)
				[activePass setStencilStoreAction:store];
		}
		[activePass endEncoding];
		activePass = nil;
	}

	void glGenFramebuffers(GLsizei n, GLuint *names)
	{
		for (int i = 0; i < n; ++i)
		{
			names[i] = GLuint(frames.size());
			frames.emplace_back();
		}
	}
	void glBindFramebuffer(GLenum target, GLuint name)
	{
		if (name >= frames.size())
			return fail("Unknown framebuffer");
		if (target != GL_DRAW_FRAMEBUFFER)
			readFrame = name;
		if (target != GL_READ_FRAMEBUFFER && drawFrame != name)
		{
			endPass();
			drawFrame = name;
			draws = frames[name].outputs;
		}
	}
	void attach(GLenum target, GLenum place, Attachment a)
	{
		endPass();
		auto &frame = frames[target == GL_READ_FRAMEBUFFER ? readFrame : drawFrame];
		if (place == GL_DEPTH_ATTACHMENT || place == GL_DEPTH_STENCIL_ATTACHMENT)
			frame.depth = a;
		else if (place >= GL_COLOR_ATTACHMENT0 && place <= GL_COLOR_ATTACHMENT2)
			frame.colors[place - GL_COLOR_ATTACHMENT0] = a;
		else
			fail("Unsupported framebuffer attachment");
	}
	void glFramebufferTexture2D(GLenum target, GLenum place, GLenum type, GLuint name, GLint level)
	{
		if (type != GL_TEXTURE_2D || level != 0)
			return fail("Expected a level-zero 2D render target");
		attach(target, place, {name, false});
	}
	void glFramebufferRenderbuffer(GLenum target, GLenum place, GLenum type, GLuint name)
	{
		if (type != GL_RENDERBUFFER)
			return fail("Expected a renderbuffer");
		attach(target, place, {name, true});
	}
	GLenum glCheckFramebufferStatus(GLenum target)
	{
		const auto &frame = frames[target == GL_READ_FRAMEBUFFER ? readFrame : drawFrame];
		id<MTLTexture> first = nil;
		for (auto a : {frame.colors[0], frame.colors[1], frame.colors[2], frame.depth})
		{
			if (!a.name)
				continue;
			auto t = image(a);
			if (!t || !(t.usage & MTLTextureUsageRenderTarget) ||
			    (first && (t.width != first.width || t.height != first.height ||
			               t.sampleCount != first.sampleCount)))
				return GL_NONE;
			first = t;
		}
		return first ? GL_FRAMEBUFFER_COMPLETE : GL_NONE;
	}
	void glDrawBuffers(GLsizei n, const GLenum *buffers)
	{
		if (n < 0 || n > 3)
			return fail("Unsupported draw buffer count");
		for (int i = 0; i < n; ++i)
			if (buffers[i] != GL_NONE && buffers[i] != GL_COLOR_ATTACHMENT0 + GLenum(i))
				return fail("Unsupported draw buffer routing");
		draws.fill(GL_NONE);
		std::copy_n(buffers, n, draws.begin());
		frames[drawFrame].outputs = draws;
	}
	void glReadBuffer(GLenum buffer) { frames[readFrame].read = buffer; }
	void glInvalidateFramebuffer(GLenum, GLsizei, const GLenum *) {} // Optional discard hint.

	static void bindTarget(MTLRenderPassAttachmentDescriptor *slot, id<MTLTexture> t, bool clear)
	{
		slot.texture = t;
		slot.loadAction = clear ? MTLLoadActionClear : MTLLoadActionLoad;
		slot.storeAction = MTLStoreActionStore;
	}

	void beginPass(GLbitfield clear)
	{
		if (glCheckFramebufferStatus(GL_DRAW_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE)
			return fail("Incomplete scene framebuffer");
		auto pass = [MTLRenderPassDescriptor renderPassDescriptor];
		const GLuint resolved = frames[drawFrame].resolve;
		// Keep inactive MRTs attached: the draw pipeline controls their write masks.
		for (int i = 0; i < 3; ++i)
		{
			if (auto t = colorTarget(drawFrame, i))
			{
				auto slot = pass.colorAttachments[i];
				bindTarget(slot, t, draws[i] != GL_NONE && (clear & GL_COLOR_BUFFER_BIT));
				slot.clearColor = clearColor;
				if (resolved)
				{
					slot.resolveTexture = colorTarget(resolved, i);
					slot.storeAction = MTLStoreActionUnknown;
				}
			}
		}
		if (auto t = depthTarget(drawFrame))
		{
			bindTarget(pass.depthAttachment, t, clear & GL_DEPTH_BUFFER_BIT);
			pass.depthAttachment.clearDepth = 1;
			if (resolved)
			{
				pass.depthAttachment.resolveTexture = depthTarget(resolved);
				pass.depthAttachment.storeAction = MTLStoreActionUnknown;
			}
			if (t.pixelFormat == MTLPixelFormatDepth32Float_Stencil8)
			{
				bindTarget(pass.stencilAttachment, t, clear & GL_STENCIL_BUFFER_BIT);
				pass.stencilAttachment.clearStencil = 0;
				if (resolved)
					pass.stencilAttachment.storeAction = MTLStoreActionUnknown;
			}
		}
		activePass = [commands() renderCommandEncoderWithDescriptor:pass];
		if (!activePass)
			fail("Could not open scene render pass");
	}
	id<MTLRenderCommandEncoder> encoder()
	{
		if (!activePass)
			beginPass(0);
		return activePass;
	}

	MTLScissorRect region(NSUInteger w, NSUInteger h) const
	{
		if (!scissoring)
			return {0, 0, w, h};
		if (scissor.x >= w || scissor.y >= h)
			return {};
		return {scissor.x, scissor.y, std::min(w - scissor.x, scissor.width),
		        std::min(h - scissor.y, scissor.height)};
	}

	// Metal load actions clear whole images. For a partial relight draw a clipped triangle
	// instead. The same triangle can downsample bloom and copy just the depth plane of a
	// combined depth/stencil texture, leaving the destination's stencil marks intact.
	id<MTLLibrary> rectLibrary = nil;
	struct RectPipeline
	{
		id<MTLRenderPipelineState> pipeline = nil;
		id<MTLDepthStencilState> tests = nil;
	};
	std::map<std::array<NSUInteger, 7>, RectPipeline> rectPipelines;

	void drawRect(MTLScissorRect rect, GLbitfield mask, id<MTLTexture> source = nil,
	              int destination = 0)
	{
		auto pass = [MTLRenderPassDescriptor renderPassDescriptor];
		int count = 0;
		id<MTLTexture> target = nil;
		if (mask & GL_COLOR_BUFFER_BIT)
		{
			for (int i = 0; i < 3; ++i)
			{
				if (draws[i] == GL_NONE || (source && i != destination))
					continue;
				if (auto t = colorTarget(drawFrame, i))
				{
					target = t;
					bindTarget(pass.colorAttachments[count++], t, false);
				}
			}
		}
		if (mask & (GL_DEPTH_BUFFER_BIT | GL_STENCIL_BUFFER_BIT))
		{
			if (auto t = depthTarget(drawFrame))
			{
				target = t;
				bindTarget(pass.depthAttachment, t, false);
				if (t.pixelFormat == MTLPixelFormatDepth32Float_Stencil8)
					bindTarget(pass.stencilAttachment, t, false);
			}
		}
		if (!target)
			return;
		auto &state = rectPipelines[{mask, source != nil, target.sampleCount,
		                             pass.depthAttachment.texture.pixelFormat,
		                             pass.colorAttachments[0].texture.pixelFormat,
		                             pass.colorAttachments[1].texture.pixelFormat,
		                             pass.colorAttachments[2].texture.pixelFormat}];
		if (!state.pipeline)
		{
			NSError *error = nil;
			if (!rectLibrary)
			{
				NSString *code = @R"msl(
#include <metal_stdlib>
using namespace metal;
vertex float4 triangle(uint i [[vertex_id]]) {
    return float4(i == 1 ? 3.0 : -1.0, i == 2 ? 3.0 : -1.0, 1, 1);
}
struct Pair { float4 a [[color(0)]]; float4 b [[color(1)]]; };
struct Triple { float4 a [[color(0)]]; float4 b [[color(1)]]; float4 c [[color(2)]]; };
fragment float4 fill1(constant float4 &c [[buffer(0)]]) { return c; }
fragment Pair fill2(constant float4 &c [[buffer(0)]]) { return {c, c}; }
fragment Triple fill3(constant float4 &c [[buffer(0)]]) { return {c, c, c}; }
fragment float4 bloom(float4 p [[position]], texture2d<float> t [[texture(0)]],
                      constant float2 &size [[buffer(0)]]) {
    constexpr sampler linearSampler(filter::linear, address::clamp_to_edge);
    return t.sample(linearSampler, p.xy / size, level(0));
}
struct Depth { float value [[depth(any)]]; };
fragment Depth copyDepth(float4 p [[position]], depth2d<float, access::read> t [[texture(0)]]) {
    return {t.read(uint2(p.xy))};
}
)msl";
				rectLibrary = [device newLibraryWithSource:code options:nil error:&error];
				if (!rectLibrary)
					return fail(error.localizedDescription.UTF8String);
			}
			auto pipeline = [MTLRenderPipelineDescriptor new];
			pipeline.vertexFunction = [rectLibrary newFunctionWithName:@"triangle"];
			if (source)
				pipeline.fragmentFunction =
				    [rectLibrary newFunctionWithName:count ? @"bloom" : @"copyDepth"];
			else if (count)
				pipeline.fragmentFunction =
				    [rectLibrary newFunctionWithName:[NSString stringWithFormat:@"fill%d", count]];
			pipeline.rasterSampleCount = target.sampleCount;
			for (int i = 0; i < count; ++i)
				pipeline.colorAttachments[i].pixelFormat =
				    pass.colorAttachments[i].texture.pixelFormat;
			pipeline.depthAttachmentPixelFormat = pass.depthAttachment.texture.pixelFormat;
			pipeline.stencilAttachmentPixelFormat = pass.stencilAttachment.texture.pixelFormat;
			state.pipeline = [device newRenderPipelineStateWithDescriptor:pipeline error:&error];
			if (!state.pipeline)
				return fail(error.localizedDescription.UTF8String);
			auto tests = [MTLDepthStencilDescriptor new];
			tests.depthWriteEnabled = pass.depthAttachment.texture && (mask & GL_DEPTH_BUFFER_BIT);
			if (pass.stencilAttachment.texture && (mask & GL_STENCIL_BUFFER_BIT))
			{
				auto stencil = [MTLStencilDescriptor new];
				stencil.depthStencilPassOperation = MTLStencilOperationZero;
				tests.frontFaceStencil = tests.backFaceStencil = stencil;
			}
			state.tests = [device newDepthStencilStateWithDescriptor:tests];
		}
		if (!state.tests)
			return fail("Could not create Metal rectangle depth/stencil state");
		auto enc = [commands() renderCommandEncoderWithDescriptor:pass];
		if (!enc)
			return fail("Could not open Metal rectangle pass");
		[enc setRenderPipelineState:state.pipeline];
		[enc setDepthStencilState:state.tests];
		[enc setScissorRect:rect];
		if (source)
			[enc setFragmentTexture:source atIndex:0];
		if (count)
		{
			const float size[] = {float(target.width), float(target.height)};
			const float color[] = {float(clearColor.red), float(clearColor.green),
			                       float(clearColor.blue), float(clearColor.alpha)};
			[enc setFragmentBytes:source ? size : color
			               length:source ? sizeof(size) : sizeof(color)
			              atIndex:0];
		}
		[enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
		[enc endEncoding];
	}

	void glClearColor(GLfloat r, GLfloat g, GLfloat b, GLfloat a)
	{
		clearColor = MTLClearColorMake(r, g, b, a);
	}
	void glClear(GLbitfield mask)
	{
		endPass();
		if (scissoring)
		{
			auto t = depthTarget(drawFrame);
			for (int i = 0; !t && i < 3; ++i)
				t = colorTarget(drawFrame, i);
			auto rect = region(t.width, t.height);
			if (!rect.width || !rect.height)
				return;
			if (rect.width != t.width || rect.height != t.height)
				return drawRect(rect, mask);
		}
		beginPass(mask);
	}

	void blit(id<MTLTexture> src, id<MTLTexture> dst, GLbitfield plane, int index, MTLSize from,
	          MTLSize to, GLenum filter)
	{
		if (!src || !dst || dst.sampleCount != 1 || src.pixelFormat != dst.pixelFormat ||
		    src.width != from.width || src.height != from.height || dst.width != to.width ||
		    dst.height != to.height)
			return fail("Incompatible framebuffer blit targets");
		auto rect = region(to.width, to.height);
		if (!rect.width || !rect.height)
			return;
		if (filter == GL_LINEAR && plane == GL_COLOR_BUFFER_BIT && src.sampleCount == 1)
			return drawRect(rect, plane, src, index);
		if (filter != GL_NEAREST || src.width != dst.width || src.height != dst.height)
			return fail("Unsupported framebuffer scale or filter");
		if (src.sampleCount > 1)
		{
			// Resolves operate on a whole attachment. For split-screen cache updates resolve
			// into a temporary texture, then copy only the visible rectangle.
			id<MTLTexture> resolved = dst;
			if (rect.width != dst.width || rect.height != dst.height)
			{
				auto desc = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:dst.pixelFormat
				                                                               width:dst.width
				                                                              height:dst.height
				                                                           mipmapped:NO];
				desc.storageMode = MTLStorageModePrivate;
				desc.usage = MTLTextureUsageRenderTarget | MTLTextureUsageShaderRead;
				resolved = [device newTextureWithDescriptor:desc];
				if (!resolved)
					return fail("Could not allocate intermediate resolve texture");
			}
			auto pass = [MTLRenderPassDescriptor renderPassDescriptor];
			MTLRenderPassAttachmentDescriptor *slot = pass.colorAttachments[0];
			if (plane == GL_DEPTH_BUFFER_BIT)
				slot = pass.depthAttachment;
			slot.texture = src;
			slot.loadAction = MTLLoadActionLoad;
			slot.resolveTexture = resolved;
			slot.storeAction = MTLStoreActionStoreAndMultisampleResolve;
			auto enc = [commands() renderCommandEncoderWithDescriptor:pass];
			if (!enc)
				return fail("Could not open Metal resolve pass");
			[enc endEncoding];
			if (resolved == dst)
				return;
			src = resolved;
		}
		if (plane == GL_DEPTH_BUFFER_BIT && src.pixelFormat == MTLPixelFormatDepth32Float_Stencil8)
			return drawRect(rect, plane, src);
		auto enc = [commands() blitCommandEncoder];
		if (!enc)
			return fail("Could not open Metal blit pass");
		auto origin = MTLOriginMake(rect.x, rect.y, 0);
		[enc copyFromTexture:src
		          sourceSlice:0
		          sourceLevel:0
		         sourceOrigin:origin
		           sourceSize:MTLSizeMake(rect.width, rect.height, 1)
		            toTexture:dst
		     destinationSlice:0
		     destinationLevel:0
		    destinationOrigin:origin];
		[enc endEncoding];
	}

	void glBlitFramebuffer(GLint sx, GLint sy, GLint sw, GLint sh, GLint dx, GLint dy, GLint dw,
	                       GLint dh, GLbitfield mask, GLenum filter)
	{
		// All scene transfers are origin-aligned and row-preserving, including Air's bloom.
		if (sx || sy || dx || dy || sw <= 0 || sh <= 0 || dw <= 0 || dh <= 0 ||
		    (mask & ~(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)))
			return fail("Unsupported framebuffer blit rectangle or mask");
		endPass();
		auto from = MTLSizeMake(sw, sh, 1), to = MTLSizeMake(dw, dh, 1);
		if (mask & GL_COLOR_BUFFER_BIT)
		{
			auto read = frames[readFrame].read;
			if (read < GL_COLOR_ATTACHMENT0 || read > GL_COLOR_ATTACHMENT2)
				return fail("Missing framebuffer read buffer");
			auto src = colorTarget(readFrame, read - GL_COLOR_ATTACHMENT0);
			for (int i = 0; i < 3; ++i)
				if (draws[i] != GL_NONE)
					blit(src, colorTarget(drawFrame, i), GL_COLOR_BUFFER_BIT, i, from, to, filter);
		}
		if (mask & GL_DEPTH_BUFFER_BIT)
			blit(depthTarget(readFrame), depthTarget(drawFrame), GL_DEPTH_BUFFER_BIT, 0, from, to,
			     filter);
	}
};
