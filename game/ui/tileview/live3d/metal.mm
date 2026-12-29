#include "game/ui/tileview/explorergl.h"
#include "game/ui/tileview/metalframe.h"
#include "metalshaders.h"
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <iostream>
#include <map>
#include <memory>
#include <string>
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <vector>

// The host submits (and drains) its frame before handing us the queue. Bound the
// lifetime of autoreleased pass descriptors even for standalone model previews.
extern "C" void *objc_autoreleasePoolPush(void);
extern "C" void objc_autoreleasePoolPop(void *);

namespace OpenApoc
{
namespace MetalScene
{
#include "metaltextures.inc"

#include "metalpasses.inc"

// Each pass has a separate constant layout in each stage. Keep a single location for a
// name even when both stages read it, and scatter updates using the shader bake's offsets.
struct Binding
{
	const Field *field[2]{};
	int unit = 0;
};

struct Program
{
	const Shader *stages[2];
	std::vector<uint8_t> constants[2];
	std::unordered_map<std::string_view, int> locations;
	std::vector<Binding> bindings;
	std::vector<int> units[2];
	int outsideLocation = -1, outside = 0;

	Program(const Shader *vertex, const Shader *fragment) : stages{vertex, fragment}
	{
		auto slot = [&](const char *name)
		{
			auto [it, fresh] = locations.emplace(name, int(bindings.size()));
			if (fresh)
				bindings.emplace_back();
			return it->second;
		};
		for (int i : {0, 1})
		{
			if (stages[i]->specializeOutside)
				outsideLocation = slot("outside");
			constants[i].resize((stages[i]->bytes + 15) & ~15);
			for (const auto &f : stages[i]->fields)
				bindings[slot(f.name)].field[i] = &f;
			for (const auto &s : stages[i]->samplers)
				units[i].push_back(slot(s.name));
		}
	}
};

struct Attribute
{
	GLuint buffer = 0, divisor = 0;
	size_t offset = 0;
	unsigned stride = 0;
	MTLVertexFormat format = MTLVertexFormatInvalid;
	bool enabled = false;
};
struct Mesh
{
	GLuint indices = 0;
	std::array<Attribute, 16> inputs{};
};

MTLCompareFunction compare(GLenum value)
{
	switch (value)
	{
		case GL_EQUAL:
			return MTLCompareFunctionEqual;
		case GL_LEQUAL:
			return MTLCompareFunctionLessEqual;
		case GL_LESS:
			return MTLCompareFunctionLess;
		default:
			return MTLCompareFunctionAlways;
	}
}

MTLStencilOperation operation(GLenum value)
{
	switch (value)
	{
		case GL_ZERO:
			return MTLStencilOperationZero;
		case GL_INCR:
			return MTLStencilOperationIncrementClamp;
		case GL_REPLACE:
			return MTLStencilOperationReplace;
		default:
			return MTLStencilOperationKeep;
	}
}

MTLBlendFactor factor(GLenum value)
{
	switch (value)
	{
		case GL_ONE:
			return MTLBlendFactorOne;
		case GL_SRC_ALPHA:
			return MTLBlendFactorSourceAlpha;
		case GL_ONE_MINUS_SRC_ALPHA:
			return MTLBlendFactorOneMinusSourceAlpha;
		case GL_DST_ALPHA:
			return MTLBlendFactorDestinationAlpha;
		case GL_ONE_MINUS_DST_ALPHA:
			return MTLBlendFactorOneMinusDestinationAlpha;
		case GL_ONE_MINUS_DST_COLOR:
			return MTLBlendFactorOneMinusDestinationColor;
		case GL_CONSTANT_ALPHA:
			return MTLBlendFactorBlendAlpha;
		case GL_ONE_MINUS_CONSTANT_ALPHA:
			return MTLBlendFactorOneMinusBlendAlpha;
		default:
			return MTLBlendFactorZero;
	}
}

struct Context : Passes
{
	id<MTLCommandQueue> queue;
	id<MTLCommandBuffer> pending;
	std::vector<Colour> picture;
	std::vector<Program> programs;
	std::map<std::pair<const Shader *, int>, id<MTLFunction>> functions;
	std::map<const Shader *, id<MTLLibrary>> libraries;
	std::vector<id<MTLBuffer>> buffers{nil};
	std::vector<Mesh> meshes{Mesh{}};
	GLuint mesh = 0, array = 0, program = 0;
	std::array<std::array<float, 4>, 16> constantInputs{};
	MTLViewport view{};
	bool depthTest = false, depthWrite = true, stencil = false, cull = false, clockwise = false;
	bool offset = false, blend = false, colorWrite = true, error = false;
	float slope = 0, bias = 0, opacity = 0;
	GLenum depthFunc = GL_LESS, stencilFunc = GL_ALWAYS, stencilPass = GL_KEEP;
	GLuint reference = 0, mask = 255;
	std::array<GLenum, 4> factors{GL_ONE, GL_ZERO, GL_ONE, GL_ZERO};
	using DepthKey = std::tuple<GLenum, bool, GLenum, GLuint, GLenum>;
	std::map<DepthKey, id<MTLDepthStencilState>> depths;
	using PipelineKey = std::array<unsigned, 12 + 16 * 4>;
	std::map<PipelineKey, id<MTLRenderPipelineState>> pipelines;

	Context(id<MTLCommandQueue> shared)
	{
		device = shared ? shared.device : MTLCreateSystemDefaultDevice();
		queue = shared ?: [device newCommandQueue];
		for (auto &a : constantInputs)
			a[3] = 1;
	}

	void fail(const char *reason) override
	{
		if (!error)
			std::cerr << "Live3D Metal: " << reason << '\n';
		error = true;
	}

	id<MTLCommandBuffer> commands() override
	{
		if (!pending)
		{
			pending = [queue commandBuffer];
			pending.label = @"Live3D scene";
		}
		return pending;
	}

	void submit()
	{
		endPass();
		[pending commit];
		pending = nil;
	}

	id<MTLFunction> function(const Shader *source, int outside)
	{
		const bool special = source->specializeOutside;
		auto &fn = functions[{source, special ? outside : 0}];
		if (!fn)
		{
			NSError *issue = nil;
			MTLCompileOptions *options = [MTLCompileOptions new];
			options.preserveInvariance = YES;
			auto &library = libraries[source];
			if (!library)
				library = [device newLibraryWithSource:@(source->msl) options:options error:&issue];
			if (special)
			{
				auto values = [MTLFunctionConstantValues new];
				[values setConstantValue:&outside type:MTLDataTypeInt atIndex:0];
				fn = [library newFunctionWithName:@(source->entry)
				                   constantValues:values
				                            error:&issue];
			}
			else
				fn = [library newFunctionWithName:@(source->entry)];
			if (!fn)
				fail(issue ? issue.localizedDescription.UTF8String : "Missing Metal function");
		}
		return fn;
	}

	void write(int index, const void *data, int width, int count = 1, int stride = 0)
	{
		if (index < 0 || count <= 0)
			return;
		auto &pass = programs[program - 1];
		if (index == pass.outsideLocation)
		{
			std::memcpy(&pass.outside, data, sizeof(int));
			return;
		}
		auto &binding = pass.bindings.at(index);
		if (!binding.field[0] && !binding.field[1])
		{
			std::memcpy(&binding.unit, data, sizeof(int));
			return;
		}
		for (int i : {0, 1})
		{
			const auto f = binding.field[i];
			if (!f)
				continue;
			const int step = stride ? stride : f->stride;
			auto &dst = pass.constants[i];
			if (f->offset + (count - 1) * step + width > int(dst.size()))
				return fail(f->name);
			for (int j = 0; j < count; ++j)
				std::memcpy(dst.data() + f->offset + j * step,
				            static_cast<const uint8_t *>(data) + j * width, width);
		}
	}

	id<MTLDepthStencilState> depthState(bool hasDepth, bool hasStencil)
	{
		const bool test = hasDepth && depthTest, mark = hasStencil && stencil;
		DepthKey key{test ? depthFunc : GL_ALWAYS, test && depthWrite, mark ? stencilFunc : GL_NONE,
		             mask, stencilPass};
		auto &result = depths[key];
		if (result)
			return result;
		auto desc = [MTLDepthStencilDescriptor new];
		desc.depthCompareFunction = compare(std::get<0>(key));
		desc.depthWriteEnabled = test && depthWrite;
		if (mark)
		{
			auto side = [MTLStencilDescriptor new];
			side.stencilCompareFunction = compare(stencilFunc);
			side.readMask = mask;
			side.depthStencilPassOperation = operation(stencilPass);
			desc.frontFaceStencil = desc.backFaceStencil = side;
		}
		return result = [device newDepthStencilStateWithDescriptor:desc];
	}

	id<MTLRenderPipelineState> pipeline(const Program &pass, const Mesh &layout, id<MTLTexture> z,
	                                    NSUInteger samples)
	{
		PipelineKey key{program, unsigned(z.pixelFormat), unsigned(samples)};
		key[11] = pass.outside;
		for (int i = 0; i < 3; ++i)
		{
			key[3 + i] = colorTarget(drawFrame, i).pixelFormat;
			if (draws[i] && colorWrite && (pass.stages[1]->outputs & (1 << i)))
				key[6] |= 1 << i;
		}
		if (blend)
			std::copy(factors.begin(), factors.end(), key.begin() + 7);
		unsigned inputs = pass.stages[0]->attributes;
		for (auto bits = inputs; bits; bits &= bits - 1)
		{
			const auto i = __builtin_ctz(bits);
			const auto &a = layout.inputs[i];
			if (a.enabled)
			{
				key[12 + 4 * i] = a.format;
				key[13 + 4 * i] = a.stride;
				key[14 + 4 * i] = a.divisor;
				key[15 + 4 * i] = a.offset % a.stride;
			}
		}
		auto &result = pipelines[key];
		if (result)
			return result;
		auto desc = [MTLRenderPipelineDescriptor new];
		desc.vertexFunction = function(pass.stages[0], key[11]);
		desc.fragmentFunction = function(pass.stages[1], key[11]);
		if (error)
			return nil;
		desc.rasterSampleCount = samples;
		desc.depthAttachmentPixelFormat = z.pixelFormat;
		if (z.pixelFormat == MTLPixelFormatDepth32Float_Stencil8)
			desc.stencilAttachmentPixelFormat = z.pixelFormat;
		for (int i = 0; i < 3; ++i)
		{
			auto out = desc.colorAttachments[i];
			out.pixelFormat = MTLPixelFormat(key[3 + i]);
			if (!(key[6] & (1 << i)))
				out.writeMask = MTLColorWriteMaskNone;
			else if (blend)
			{
				out.blendingEnabled = YES;
				out.sourceRGBBlendFactor = factor(factors[0]);
				out.destinationRGBBlendFactor = factor(factors[1]);
				out.sourceAlphaBlendFactor = factor(factors[2]);
				out.destinationAlphaBlendFactor = factor(factors[3]);
			}
		}
		auto vertices = [MTLVertexDescriptor vertexDescriptor];
		for (auto bits = inputs; bits; bits &= bits - 1)
		{
			int i = __builtin_ctz(bits);
			const auto &a = layout.inputs[i];
			const bool integer = pass.stages[0]->integerAttributes & (1 << i);
			vertices.attributes[i].format = a.enabled ? a.format
			                                : integer ? MTLVertexFormatUInt4
			                                          : MTLVertexFormatFloat4;
			vertices.attributes[i].bufferIndex = i + 1;
			// Metal validates whole records from the bound buffer offset. Keep the
			// field offset in the descriptor, including for one-instance draws.
			vertices.attributes[i].offset = key[15 + 4 * i];
			auto input = vertices.layouts[i + 1];
			input.stride = a.enabled ? a.stride : 16;
			input.stepFunction = !a.enabled  ? MTLVertexStepFunctionConstant
			                     : a.divisor ? MTLVertexStepFunctionPerInstance
			                                 : MTLVertexStepFunctionPerVertex;
			input.stepRate = a.enabled ? std::max(1u, a.divisor) : 0;
		}
		desc.vertexDescriptor = vertices;
		NSError *issue = nil;
		result = [device newRenderPipelineStateWithDescriptor:desc error:&issue];
		if (!result)
			fail(issue.localizedDescription.UTF8String);
		return result;
	}

	void bind(id<MTLRenderCommandEncoder> enc, const Program &pass, int stage)
	{
		const auto &bytes = pass.constants[stage];
		if (!bytes.empty())
		{
			if (bytes.size() > 4096)
			{
				auto buffer = [device newBufferWithBytes:bytes.data()
				                                  length:bytes.size()
				                                 options:MTLResourceStorageModeShared];
				if (!stage)
					[enc setVertexBuffer:buffer offset:0 atIndex:0];
				else
					[enc setFragmentBuffer:buffer offset:0 atIndex:0];
			}
			else if (!stage)
				[enc setVertexBytes:bytes.data() length:bytes.size() atIndex:0];
			else
				[enc setFragmentBytes:bytes.data() length:bytes.size() atIndex:0];
		}
		int k = 0;
		for (const auto &s : pass.stages[stage]->samplers)
		{
			int unit = pass.bindings[pass.units[stage][k++]].unit;
			auto tex = sample(unit, s.target, s.integer, s.depth);
			if (!stage)
				[enc setVertexTexture:tex atIndex:s.texture];
			else
				[enc setFragmentTexture:tex atIndex:s.texture];
			if (s.sampler < 0)
				continue;
			auto state = sampler(unit, s.target, s.depth);
			if (!stage)
				[enc setVertexSamplerState:state atIndex:s.sampler];
			else
				[enc setFragmentSamplerState:state atIndex:s.sampler];
		}
	}

	void draw(GLenum mode, int first, int count, int instances, bool indexed, size_t offsetBytes)
	{
		if (error || !count || !instances)
			return;
		if (!program)
			return fail("Missing shader");
		const auto &pass = programs[program - 1];
		const auto &layout = meshes[mesh];
		auto z = depthTarget(drawFrame);
		auto target = z ?: colorTarget(drawFrame, 0);
		if (!target)
			return fail("Missing render target");
		MTLScissorRect rect{0, 0, target.width, target.height};
		if (scissoring)
		{
			rect = scissor;
			if (!rect.width || !rect.height || rect.x >= target.width || rect.y >= target.height)
				return;
			rect.width = std::min(rect.width, target.width - rect.x);
			rect.height = std::min(rect.height, target.height - rect.y);
		}
		auto state = pipeline(pass, layout, z, target.sampleCount);
		if (!state)
			return;
		auto enc = encoder();
		[enc setRenderPipelineState:state];
		[enc setDepthStencilState:depthState(z != nil,
		                                     z.pixelFormat == MTLPixelFormatDepth32Float_Stencil8)];
		[enc setStencilReferenceValue:reference];
		[enc setViewport:view];
		[enc setScissorRect:rect];
		[enc setCullMode:cull ? MTLCullModeBack : MTLCullModeNone];
		[enc setFrontFacingWinding:clockwise ? MTLWindingCounterClockwise : MTLWindingClockwise];
		[enc setDepthBias:offset ? bias : 0 slopeScale:offset ? slope : 0 clamp:0];
		[enc setBlendColorRed:0 green:0 blue:0 alpha:opacity];
		for (auto bits = pass.stages[0]->attributes; bits; bits &= bits - 1)
		{
			int i = __builtin_ctz(bits);
			const auto &a = layout.inputs[i];
			if (a.enabled && buffers[a.buffer] && a.offset < buffers[a.buffer].length)
				[enc setVertexBuffer:buffers[a.buffer]
				              offset:a.offset - a.offset % a.stride
				             atIndex:i + 1];
			else if (a.enabled)
				return fail("Missing vertex stream");
			else
				[enc setVertexBytes:constantInputs[i].data() length:16 atIndex:i + 1];
		}
		bind(enc, pass, 0);
		bind(enc, pass, 1);
		auto primitive =
		    mode == GL_TRIANGLES ? MTLPrimitiveTypeTriangle : MTLPrimitiveTypeTriangleStrip;
		if (indexed)
		{
			auto indices = buffers[layout.indices];
			if (offsetBytes + count * sizeof(uint32_t) > indices.length)
				return fail("Invalid index range");
			[enc drawIndexedPrimitives:primitive
			                indexCount:count
			                 indexType:MTLIndexTypeUInt32
			               indexBuffer:indices
			         indexBufferOffset:offsetBytes
			             instanceCount:instances];
		}
		else
			[enc drawPrimitives:primitive
			        vertexStart:first
			        vertexCount:count
			      instanceCount:instances];
	}
};

thread_local Context *current = nullptr;
thread_local OAMetalFrame *output = nullptr;
} // namespace MetalScene
using namespace MetalScene;

RestoreContext::RestoreContext() : previous(current), pool(objc_autoreleasePoolPush()) {}
RestoreContext::~RestoreContext()
{
	if (current && current != previous)
		current->submit();
	current = static_cast<Context *>(previous);
	objc_autoreleasePoolPop(pool);
}
ExplorerGL::~ExplorerGL() { delete static_cast<Context *>(context); }
bool ExplorerGL::sharing() { return output && output->queue; }
bool ExplorerGL::open()
{
	auto shared = sharing() ? (__bridge id<MTLCommandQueue>)output->queue : nil;
	if (!context)
		context = new Context(shared);
	current = static_cast<Context *>(context);
	return current->queue && (!shared || current->queue == shared);
}

GLuint ExplorerGL::link(const char *vertex, const char *fragment)
{
	auto v = shader(vertex, true), f = shader(fragment, false);
	if (!v || !f || v->attributes > 65535)
	{
		std::cerr << "Live3D: Metal bake missing shader: "
		          << std::string_view(!v ? vertex : fragment).substr(0, 150) << '\n';
		return 0;
	}
	current->programs.emplace_back(v, f);
	return current->programs.size();
}

bool ExplorerGL::publish() const
{
	auto *ctx = static_cast<Context *>(context);
	if (!sharing() || !ctx || ctx->error || ctx->pending ||
	    output->queue != (__bridge void *)ctx->queue)
		return false;
	output->texture = (__bridge void *)ctx->colorTarget(resolve ? resolve : frame, 0);
	return output->texture != nullptr;
}

const Colour *ExplorerGL::presentMetal()
{
	if (sharing())
	{
		current->submit();
		return nullptr;
	}
	current->picture.resize(size_t(viewport.x) * viewport.y);
	return read(current->picture.data()) ? current->picture.data() : nullptr;
}

bool ExplorerGL::read(Colour *pixels)
{
	if (resolve)
		metalFinishResolve();
	current->endPass();
	if (current->error)
		return false;
	if (!pixels)
	{
		current->submit();
		return publish();
	}
	// Only model previews and hosts without the optional GPU handoff need CPU pixels.
	auto source = current->colorTarget(resolve ? resolve : frame, 0);
	NSUInteger pitch = (source.width * 4 + 255) & ~NSUInteger(255);
	auto dst = [current->device newBufferWithLength:pitch * source.height
	                                        options:MTLResourceStorageModeShared];
	if (!dst)
		return false;
	auto cmd = current->commands();
	auto blit = [cmd blitCommandEncoder];
	[blit copyFromTexture:source
	                 sourceSlice:0
	                 sourceLevel:0
	                sourceOrigin:MTLOriginMake(0, 0, 0)
	                  sourceSize:MTLSizeMake(source.width, source.height, 1)
	                    toBuffer:dst
	           destinationOffset:0
	      destinationBytesPerRow:pitch
	    destinationBytesPerImage:0];
	[blit endEncoding];
	current->submit();
	[cmd waitUntilCompleted];
	if (cmd.error)
		return false;
	for (int y = 0; y < viewport.y; ++y)
		std::memcpy(pixels + y * viewport.x,
		            static_cast<const uint8_t *>(dst.contents) + (viewport.y - 1 - y) * pitch,
		            viewport.x * 4);
	return true;
}

#include "metalbindings.inc"
} // namespace OpenApoc

extern "C" __attribute__((visibility("default"))) void openapoc_metal_frame_v1(OAMetalFrame *frame)
{
	OpenApoc::MetalScene::output = frame;
}
