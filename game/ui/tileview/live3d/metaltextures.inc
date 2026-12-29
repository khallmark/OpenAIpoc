// Included in OpenApoc::MetalScene. Names stay stable when a framebuffer attachment is resized.
struct Textures
{
	id<MTLDevice> device = nil;
	virtual id<MTLCommandBuffer> commands() = 0;
	virtual void endPass() = 0;
	virtual void fail(const char *) = 0;

  private:
	struct Image
	{
		id<MTLTexture> pixels = nil;
		id<MTLSamplerState> state = nil;
		int minFilter = GL_LINEAR_MIPMAP_LINEAR, magFilter = GL_LINEAR, maxLevel = 1000;
		bool clampS = false, clampT = false, clampR = false, compare = false;
		// Only a newly allocated shared texture that has never reached an encoder is CPU writable.
		bool initializing = false;
	};
	std::map<GLuint, Image> images;
	std::map<GLuint, id<MTLTexture>> renderTargets;
	GLuint nextImage = 1, boundRenderbuffer = 0;
	static constexpr int unitCount = 32;
	GLuint bindings[unitCount][3]{};
	int activeUnit = 0, unpackAlignment = 4;
	id<MTLTexture> dummy[3][3]{};
	Image fallback[2];

	static int slot(GLenum target)
	{
		return target == GL_TEXTURE_2D_ARRAY ? 2 : target == GL_TEXTURE_3D ? 1 : 0;
	}

	Image *bound(int unit, GLenum target)
	{
		if (unit < 0 || unit >= unitCount)
			return nullptr;
		auto it = images.find(bindings[unit][slot(target)]);
		return it == images.end() ? nullptr : &it->second;
	}

	static MTLPixelFormat pixelFormat(GLenum format)
	{
		switch (format)
		{
			case GL_R8:
				return MTLPixelFormatR8Unorm;
			case GL_R8UI:
				return MTLPixelFormatR8Uint;
			case GL_RG8:
				return MTLPixelFormatRG8Unorm;
			case GL_RGB8:
			case GL_RGBA8:
				return MTLPixelFormatRGBA8Unorm;
			case GL_SRGB8:
			case GL_SRGB8_ALPHA8:
				return MTLPixelFormatRGBA8Unorm_sRGB;
			case GL_RGBA32F:
				return MTLPixelFormatRGBA32Float;
			case GL_DEPTH_COMPONENT16:
				return MTLPixelFormatDepth16Unorm;
			case GL_DEPTH_COMPONENT24:
				return MTLPixelFormatDepth32Float;
			case GL_DEPTH24_STENCIL8:
				return MTLPixelFormatDepth32Float_Stencil8;
			default:
				return MTLPixelFormatInvalid;
		}
	}

	static bool isDepth(MTLPixelFormat format)
	{
		return format == MTLPixelFormatDepth16Unorm || format == MTLPixelFormatDepth32Float ||
		       format == MTLPixelFormatDepth32Float_Stencil8;
	}

	id<MTLTexture> allocate(GLenum target, MTLPixelFormat format, int w, int h, int d, int levels,
	                        int samples, bool cpu)
	{
		// Invalid descriptors abort under Metal validation. Reject an oversized view
		// before calling the driver so the next valid frame can recover.
		const int limit = target == GL_TEXTURE_3D ? 2048 : 16384;
		if (format == MTLPixelFormatInvalid || w <= 0 || h <= 0 || d <= 0 || levels <= 0 ||
		    w > limit || h > limit || d > 2048 ||
		    (samples > 1 && ![device supportsTextureSampleCount:samples]))
		{
			fail("Invalid Metal texture storage");
			return nil;
		}
		MTLTextureDescriptor *desc = [MTLTextureDescriptor new];
		desc.pixelFormat = format;
		desc.width = w;
		desc.height = h;
		desc.mipmapLevelCount = levels;
		if (samples > 1)
		{
			desc.textureType = MTLTextureType2DMultisample;
			desc.sampleCount = samples;
		}
		else if (target == GL_TEXTURE_3D)
		{
			desc.textureType = MTLTextureType3D;
			desc.depth = d;
		}
		else if (target == GL_TEXTURE_2D_ARRAY)
		{
			desc.textureType = MTLTextureType2DArray;
			desc.arrayLength = d;
		}
		desc.storageMode = cpu && [device supportsFamily:MTLGPUFamilyApple1]
		                       ? MTLStorageModeShared
		                       : MTLStorageModePrivate;
		desc.usage = MTLTextureUsageShaderRead;
		if (target == GL_TEXTURE_2D && (format == MTLPixelFormatRGBA8Unorm || isDepth(format)))
			desc.usage |= MTLTextureUsageRenderTarget;
		id<MTLTexture> result = [device newTextureWithDescriptor:desc];
		if (!result)
			fail("Metal texture allocation failed");
		return result;
	}

	// Inactive shader branches still need correctly typed bindings. Initialize them before a
	// draw opens a render encoder, including a far-plane depth for missing shadow maps.
	void prepareDummies()
	{
		if (dummy[0][0])
			return;
		endPass();
		id<MTLBuffer> data = [device newBufferWithLength:512 options:MTLResourceStorageModeShared];
		if (!data)
			return fail("Metal fallback buffer allocation failed");
		auto bytes = static_cast<uint8_t *>(data.contents);
		bytes[3] = 255;
		const float farPlane = 1;
		std::memcpy(bytes + 256, &farPlane, sizeof(farPlane));
		id<MTLBlitCommandEncoder> blit = [commands() blitCommandEncoder];
		for (auto target : {GL_TEXTURE_2D, GL_TEXTURE_3D, GL_TEXTURE_2D_ARRAY})
		{
			for (int kind = 0; kind < (target == GL_TEXTURE_2D ? 3 : 2); ++kind)
			{
				auto format = kind == 2   ? MTLPixelFormatDepth32Float
				              : kind == 1 ? MTLPixelFormatR8Uint
				                          : MTLPixelFormatRGBA8Unorm;
				auto &tex = dummy[slot(target)][kind];
				tex = allocate(target, format, 1, 1, 1, 1, 1, false);
				if (tex)
					[blit copyFromBuffer:data
					           sourceOffset:kind == 2 ? 256 : 0
					      sourceBytesPerRow:256
					    sourceBytesPerImage:target == GL_TEXTURE_3D ? 256 : 0
					             sourceSize:MTLSizeMake(1, 1, 1)
					              toTexture:tex
					       destinationSlice:0
					       destinationLevel:0
					      destinationOrigin:MTLOriginMake(0, 0, 0)];
			}
		}
		[blit endEncoding];
		for (auto &image : fallback)
			image.minFilter = image.magFilter = GL_NEAREST;
		fallback[1].compare = true;
	}

	void storage(GLenum target, int levels, GLenum internal, int w, int h, int d)
	{
		auto image = bound(activeUnit, target);
		if (!image)
			return fail("No bound Metal texture");
		auto format = pixelFormat(internal);
		if (!levels)
		{
			// Mutable images may supply each level themselves (Fleet), or generate them later.
			levels = 1;
			if (image->minFilter == GL_LINEAR_MIPMAP_LINEAR && !isDepth(format))
			{
				int side = std::max({w, h, target == GL_TEXTURE_3D ? d : 1});
				for (; side > 1 && levels <= image->maxLevel; side /= 2)
					++levels;
			}
		}
		auto tex = image->pixels;
		if (tex && tex.pixelFormat == format && int(tex.width) == w && int(tex.height) == h &&
		    int(tex.depth * tex.arrayLength) == d && int(tex.mipmapLevelCount) == levels)
			return;
		if (tex && (tex.usage & MTLTextureUsageRenderTarget))
			endPass();
		image->pixels = allocate(target, format, w, h, d, levels, 1, !isDepth(format));
		image->initializing = image->pixels && image->pixels.storageMode == MTLStorageModeShared;
	}

  public:
	id<MTLTexture> texture(GLuint name)
	{
		auto it = images.find(name);
		if (it == images.end())
			return nil;
		it->second.initializing = false;
		return it->second.pixels;
	}

	id<MTLTexture> renderbuffer(GLuint name)
	{
		auto it = renderTargets.find(name);
		return it == renderTargets.end() ? nil : it->second;
	}

	id<MTLTexture> sample(int unit, GLenum target, bool integer, bool depth)
	{
		auto image = bound(unit, target);
		if (image && image->pixels)
		{
			auto format = image->pixels.pixelFormat;
			// Ordinary (non-comparison) samplers also read scene depth.
			if ((format == MTLPixelFormatR8Uint) == integer && (!depth || isDepth(format)))
			{
				image->initializing = false;
				return image->pixels;
			}
		}
		prepareDummies();
		return dummy[slot(target)][depth ? 2 : integer ? 1 : 0];
	}

	id<MTLSamplerState> sampler(int unit, GLenum target, bool depth)
	{
		auto image = bound(unit, target);
		if (!image || !image->pixels || (depth && !isDepth(image->pixels.pixelFormat)))
			image = &fallback[depth];
		if (!image->state)
		{
			MTLSamplerDescriptor *desc = [MTLSamplerDescriptor new];
			desc.sAddressMode =
			    image->clampS ? MTLSamplerAddressModeClampToEdge : MTLSamplerAddressModeRepeat;
			desc.tAddressMode =
			    image->clampT ? MTLSamplerAddressModeClampToEdge : MTLSamplerAddressModeRepeat;
			desc.rAddressMode =
			    image->clampR ? MTLSamplerAddressModeClampToEdge : MTLSamplerAddressModeRepeat;
			desc.minFilter = image->minFilter == GL_NEAREST ? MTLSamplerMinMagFilterNearest
			                                                : MTLSamplerMinMagFilterLinear;
			desc.magFilter = image->magFilter == GL_NEAREST ? MTLSamplerMinMagFilterNearest
			                                                : MTLSamplerMinMagFilterLinear;
			if (image->minFilter == GL_LINEAR_MIPMAP_LINEAR)
				desc.mipFilter = MTLSamplerMipFilterLinear;
			desc.lodMaxClamp = image->maxLevel;
			if (image->compare)
				desc.compareFunction = MTLCompareFunctionLessEqual;
			image->state = [device newSamplerStateWithDescriptor:desc];
			if (!image->state)
				fail("Metal sampler allocation failed");
		}
		return image->state;
	}

	void glGenTextures(int n, GLuint *names)
	{
		prepareDummies();
		for (int i = 0; i < n; ++i)
		{
			names[i] = nextImage++;
			images.try_emplace(names[i]);
		}
	}

	void glDeleteTextures(int n, const GLuint *names)
	{
		for (int i = 0; i < n; ++i)
		{
			if (!images.erase(names[i]))
				continue;
			for (auto &unit : bindings)
				for (auto &name : unit)
					if (name == names[i])
						name = 0;
		}
	}

	void glActiveTexture(GLenum unit)
	{
		if (unit - GL_TEXTURE0 >= unitCount)
			return fail("Invalid Metal texture unit");
		activeUnit = unit - GL_TEXTURE0;
	}

	void glBindTexture(GLenum target, GLuint name) { bindings[activeUnit][slot(target)] = name; }

	void glTexParameteri(GLenum target, GLenum key, int value)
	{
		auto image = bound(activeUnit, target);
		if (!image)
			return;
		switch (key)
		{
			case GL_TEXTURE_MIN_FILTER:
				image->minFilter = value;
				break;
			case GL_TEXTURE_MAG_FILTER:
				if (image->magFilter == value)
					return;
				image->magFilter = value;
				break;
			case GL_TEXTURE_WRAP_S:
				image->clampS = value == GL_CLAMP_TO_EDGE;
				break;
			case GL_TEXTURE_WRAP_T:
				image->clampT = value == GL_CLAMP_TO_EDGE;
				break;
			case GL_TEXTURE_WRAP_R:
				image->clampR = value == GL_CLAMP_TO_EDGE;
				break;
			case GL_TEXTURE_COMPARE_MODE:
				image->compare = value == GL_COMPARE_REF_TO_TEXTURE;
				break;
			case GL_TEXTURE_MAX_LEVEL:
				image->maxLevel = value;
				break;
			default:
				return fail("Unknown Metal texture parameter");
		}
		image->state = nil;
	}

	void glPixelStorei(GLenum key, int value)
	{
		if (key != GL_UNPACK_ALIGNMENT || (value != 1 && value != 2 && value != 4 && value != 8))
			return fail("Invalid Metal unpack alignment");
		unpackAlignment = value;
	}

	void glTexStorage2D(GLenum target, int levels, GLenum format, int w, int h)
	{
		storage(target, levels, format, w, h, 1);
	}

	void glTexStorage3D(GLenum target, int levels, GLenum format, int w, int h, int d)
	{
		storage(target, levels, format, w, h, d);
	}

	void glTexImage2D(GLenum target, int level, int internal, int w, int h, int border,
	                  GLenum format, GLenum type, const void *data)
	{
		glTexImage3D(target, level, internal, w, h, 1, border, format, type, data);
	}

	void glTexImage3D(GLenum target, int level, int internal, int w, int h, int d, int,
	                  GLenum format, GLenum type, const void *data)
	{
		if (level == 0)
			storage(target, 0, internal, w, h, d);
		if (data)
			glTexSubImage3D(target, level, 0, 0, 0, w, h, d, format, type, data);
	}

	void glTexSubImage2D(GLenum target, int level, int x, int y, int w, int h, GLenum format,
	                     GLenum type, const void *data)
	{
		glTexSubImage3D(target, level, x, y, 0, w, h, 1, format, type, data);
	}

	void glTexSubImage3D(GLenum target, int level, int x, int y, int z, int w, int h, int d,
	                     GLenum format, GLenum type, const void *data)
	{
		if (!w || !h || !d)
			return;
		auto image = bound(activeUnit, target);
		auto tex = image ? image->pixels : nil;
		const bool array = target == GL_TEXTURE_2D_ARRAY;
		if (!tex || !data || level < 0 || level >= int(tex.mipmapLevelCount) || x < 0 || y < 0 ||
		    z < 0 || w < 0 || h < 0 || d < 0 || x > std::max(1, int(tex.width) >> level) - w ||
		    y > std::max(1, int(tex.height) >> level) - h ||
		    z > (array ? int(tex.arrayLength) : std::max(1, int(tex.depth) >> level)) - d)
			return fail("Invalid Metal texture upload region");
		const int channels = format == GL_RED || format == GL_RED_INTEGER ? 1
		                     : format == GL_RG                            ? 2
		                     : format == GL_RGB                           ? 3
		                     : format == GL_RGBA                          ? 4
		                                                                  : 0;
		if (!channels || (type != GL_UNSIGNED_BYTE && !(type == GL_FLOAT && format == GL_RGBA)))
			return fail("Unsupported Metal texture upload format");
		const size_t bytes = type == GL_FLOAT ? sizeof(float) : 1;
		const size_t sourceRow =
		    (w * channels * bytes + unpackAlignment - 1) & ~(size_t(unpackAlignment) - 1);
		const size_t row = w * (channels == 3 ? 4 : channels) * bytes;
		const auto src = static_cast<const uint8_t *>(data);
		const auto region = MTLRegionMake3D(x, y, array ? 0 : z, w, h, array ? 1 : d);
		const auto copyRow = [&](uint8_t *to, int i)
		{
			auto from = src + sourceRow * i;
			if (channels != 3)
			{
				std::memcpy(to, from, row);
				return;
			}
			for (int j = 0; j < w; ++j)
			{
				std::memcpy(to + j * 4, from + j * 3, 3);
				to[j * 4 + 3] = 255;
			}
		};
		// Populate new atlases directly on unified memory. After first use, stage only the
		// changed rectangle and order its blit after all earlier draws, even across frames.
		if (image->initializing && channels == 3 && target == GL_TEXTURE_2D)
		{
			// Metal has no RGB8. Expand in strips rather than duplicating Toronto's 8192² map.
			const int rows = std::min(h, 32);
			std::vector<uint8_t> strip(rows * row);
			for (int top = 0; top < h; top += rows)
			{
				const int count = std::min(rows, h - top);
				for (int i = 0; i < count; ++i)
					copyRow(strip.data() + i * row, top + i);
				[tex replaceRegion:MTLRegionMake2D(x, y + top, w, count)
				       mipmapLevel:level
				         withBytes:strip.data()
				       bytesPerRow:row];
			}
			return;
		}
		if (image->initializing && channels != 3)
		{
			for (int i = 0; i < (array ? d : 1); ++i)
				[tex replaceRegion:region
				       mipmapLevel:level
				             slice:array ? z + i : 0
				         withBytes:src + i * sourceRow * h
				       bytesPerRow:sourceRow
				     bytesPerImage:target == GL_TEXTURE_3D ? sourceRow * h : 0];
			return;
		}
		const size_t pitch = (row + 255) & ~size_t(255);
		const size_t plane = pitch * h;
		id<MTLBuffer> staging =
		    [device newBufferWithLength:plane * d options:MTLResourceStorageModeShared];
		if (!staging)
			return fail("Metal texture staging allocation failed");
		auto dest = static_cast<uint8_t *>(staging.contents);
		for (int i = 0; i < h * d; ++i)
			copyRow(dest + pitch * i, i);
		image->initializing = false;
		endPass();
		id<MTLBlitCommandEncoder> blit = [commands() blitCommandEncoder];
		for (int i = 0; i < (array ? d : 1); ++i)
			[blit copyFromBuffer:staging
			           sourceOffset:i * plane
			      sourceBytesPerRow:pitch
			    sourceBytesPerImage:target == GL_TEXTURE_3D ? plane : 0
			             sourceSize:region.size
			              toTexture:tex
			       destinationSlice:array ? z + i : 0
			       destinationLevel:level
			      destinationOrigin:region.origin];
		[blit endEncoding];
	}

	void glGenerateMipmap(GLenum target)
	{
		auto image = bound(activeUnit, target);
		if (!image || image->pixels.mipmapLevelCount <= 1)
			return;
		image->initializing = false;
		endPass();
		id<MTLBlitCommandEncoder> blit = [commands() blitCommandEncoder];
		[blit generateMipmapsForTexture:image->pixels];
		[blit endEncoding];
	}

	void glGenRenderbuffers(int n, GLuint *names)
	{
		prepareDummies();
		for (int i = 0; i < n; ++i)
			names[i] = nextImage++;
	}

	void glBindRenderbuffer(GLenum, GLuint name) { boundRenderbuffer = name; }

	void glRenderbufferStorage(GLenum target, GLenum format, int w, int h)
	{
		glRenderbufferStorageMultisample(target, 1, format, w, h);
	}

	void glRenderbufferStorageMultisample(GLenum, int samples, GLenum format, int w, int h)
	{
		if (!boundRenderbuffer)
			return fail("No bound Metal renderbuffer");
		endPass();
		renderTargets[boundRenderbuffer] =
		    allocate(GL_TEXTURE_2D, pixelFormat(format), w, h, 1, 1, samples, false);
	}
};
