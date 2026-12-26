#include "framework/framefilter_api.h"
#include <stdlib.h>

struct CRT
{
	uint8_t *pixels;
	size_t capacity;
	int bypass;
};

static void render(void *instance, const OAFrame *frame, OAPixels *output)
{
	struct CRT *crt = instance;
	for (uint32_t i = 0; i < frame->eventCount; i++)
		if (frame->events[i].kind == OA_KEY_UP && frame->events[i].code == '`')
			crt->bypass = !crt->bypass;
	if (crt->bypass)
		return;

	const size_t width = frame->pixels.width, height = frame->pixels.height;
	const size_t bytes = width * height * 4;
	if (bytes > crt->capacity)
	{
		uint8_t *pixels = realloc(crt->pixels, bytes);
		if (!pixels)
			return;
		crt->pixels = pixels;
		crt->capacity = bytes;
	}

	for (size_t y = 0; y < height; y++)
	{
		const float v = (2.0f * y + 1) / height - 1;
		const float scanline = y % 2 ? 0.75f : 1.24f;
		for (size_t x = 0; x < width; x++)
		{
			const float u = (2.0f * x + 1) / width - 1;
			const float gain = scanline * (1.0f - 0.16f * (u * u + v * v));
			const size_t i = (y * width + x) * 4;
			const uint8_t *src = frame->pixels.rgba + i;
			// Spread the beam horizontally, clamping at the edges of each scanline.
			const uint8_t *left = x ? src - 4 : src;
			const uint8_t *right = x + 1 < width ? src + 4 : src;
			for (size_t c = 0; c < 3; c++)
			{
				const float beam = 0.8f * src[c] + 0.1f * (left[c] + right[c]);
				const float phosphor = x % 3 == c ? 1.16f : 0.96f;
				const float value = beam * phosphor * gain;
				crt->pixels[i + c] = value >= 255 ? 255 : (uint8_t)(value + 0.5f);
			}
			crt->pixels[i + 3] = 255;
		}
	}
	output->rgba = crt->pixels;
	output->width = frame->pixels.width;
	output->height = frame->pixels.height;
}

static void destroy(void *instance)
{
	struct CRT *crt = instance;
	free(crt->pixels);
	free(crt);
}

int openapoc_frame_filter_v1(OAFrameFilter *filter)
{
	filter->instance = calloc(1, sizeof(struct CRT));
	if (!filter->instance)
		return 0;
	filter->render = render;
	filter->destroy = destroy;
	return 1;
}
