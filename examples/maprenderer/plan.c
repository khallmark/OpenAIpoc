// A minimal map renderer: a skewed floor plan. Every axis has its own scale, so a swapped or
// mirrored coordinate shows at once. Keypad plus and minus change the camera's
// zoom and keypad * switches to Classic and back.
#include "game/ui/tileview/mapframe_api.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

typedef struct Camera
{
	uint64_t id;
	float center[3], middle[2], zoom;
	int32_t height;
} Camera;

typedef struct Plan
{
	uint8_t *rgba;
	size_t capacity;
	float zoom; // wanted, and used from the next frame on
	int off;
	Camera shown;
} Plan;

// Pixels for one tile east, south and up at zoom 1.
static const float EAST[2] = {20, 6}, SOUTH[2] = {-8, 14}, UP[2] = {0, -10};

static void *create(const char *directory, char *error, uint32_t errorSize)
{
	Plan *plan = calloc(1, sizeof(Plan));
	(void)directory;
	if (plan)
		plan->zoom = 1;
	else if (errorSize)
		strncpy(error, "Out of memory", errorSize - 1);
	return plan;
}

static void destroy(void *instance)
{
	Plan *plan = instance;
	free(plan->rgba);
	free(plan);
}

// Map offset for a pixel offset on a level floor.
static void unproject(const Camera *c, float dx, float dy, float out[2])
{
	const float det = (EAST[0] * SOUTH[1] - SOUTH[0] * EAST[1]) * c->zoom;
	out[0] = (dx * SOUTH[1] - dy * SOUTH[0]) / det;
	out[1] = (dy * EAST[0] - dx * EAST[1]) / det;
}

static void at_height(const Camera *c, const float screen[2], float z, float out[3])
{
	const float up = (z - c->center[2]) * c->zoom;
	unproject(c, screen[0] - c->middle[0] - UP[0] * up, screen[1] - c->middle[1] - UP[1] * up, out);
	out[0] += c->center[0];
	out[1] += c->center[1];
	out[2] = z;
}

static int render(void *instance, const OAMapFrame *frame, OAMapImage *image, char *error,
                  uint32_t errorSize)
{
	Plan *plan = instance;
	if (plan->off)
		return OA_MAP_UNSUPPORTED;
	const size_t bytes = (size_t)frame->width * frame->height * 4;
	if (bytes > plan->capacity)
	{
		uint8_t *grown = realloc(plan->rgba, bytes);
		if (!grown)
		{
			if (errorSize)
				strncpy(error, "Out of memory", errorSize - 1);
			return OA_MAP_FAILED;
		}
		plan->rgba = grown;
		plan->capacity = bytes;
	}
	Camera *c = &plan->shown;
	c->id = frame->id;
	memcpy(c->center, frame->view.center, sizeof(c->center));
	c->middle[0] = frame->width * .5f;
	c->middle[1] = frame->height * .5f;
	c->zoom = plan->zoom;
	c->height = frame->mapSize[2];

	uint8_t *p = plan->rgba;
	for (uint32_t y = 0; y < frame->height; y++)
		for (uint32_t x = 0; x < frame->width; x++, p += 4)
		{
			const float screen[2] = {x + .5f, y + .5f};
			float world[3];
			at_height(c, screen, 0, world);
			const int tx = (int)floorf(world[0]), ty = (int)floorf(world[1]);
			p[0] = p[1] = p[2] = 12;
			p[3] = 255;
			if (tx < 0 || ty < 0 || tx >= frame->mapSize[0] || ty >= frame->mapSize[1])
				continue;
			// Red grows east and green grows south. Every tenth line is bright.
			const int line = world[0] - tx < .08f || world[1] - ty < .08f;
			const int tenth =
			    (world[0] - tx < .08f && tx % 10 == 0) || (world[1] - ty < .08f && ty % 10 == 0);
			p[0] = (uint8_t)(40 + 160 * tx / frame->mapSize[0]);
			p[1] = (uint8_t)(40 + 160 * ty / frame->mapSize[1]);
			p[2] = 90;
			if (line)
				memset(p, tenth ? 235 : 70, 3);
		}
	image->frameId = frame->id;
	image->pixels.rgba = plan->rgba;
	image->pixels.width = frame->width;
	image->pixels.height = frame->height;
	image->byteCount = bytes;
	return OA_MAP_DRAWN;
}

static int project(void *instance, uint64_t id, const float world[3], float screen[2])
{
	const Camera *c = &((Plan *)instance)->shown;
	if (id != c->id)
		return 0;
	const float x = world[0] - c->center[0], y = world[1] - c->center[1],
	            z = world[2] - c->center[2];
	for (int i = 0; i < 2; i++)
		screen[i] = c->middle[i] + (x * EAST[i] + y * SOUTH[i] + z * UP[i]) * c->zoom;
	return 1;
}

static int ray(void *instance, uint64_t id, const float screen[2], float nearest[3],
               float farthest[3])
{
	const Camera *c = &((Plan *)instance)->shown;
	if (id != c->id)
		return 0;
	at_height(c, screen, (float)c->height, nearest);
	at_height(c, screen, 0, farthest);
	return 1;
}

static int scroll(void *instance, uint64_t id, const float pixels[2], float tiles[2])
{
	const Camera *c = &((Plan *)instance)->shown;
	if (id != c->id)
		return 0;
	unproject(c, pixels[0], pixels[1], tiles);
	return 1;
}

static int input(void *instance, const OAInput *event)
{
	Plan *plan = instance;
	if (event->kind != OA_KEY_DOWN)
		return 0;
	switch (event->code) // SDL2 keycodes of the keypad
	{
		case 0x40000055:
			plan->off = !plan->off;
			return 1;
		case 0x40000056:
			plan->zoom = fmaxf(.25f, plan->zoom * .8f);
			return 1;
		case 0x40000057:
			plan->zoom = fminf(4, plan->zoom * 1.25f);
			return 1;
		default:
			return 0;
	}
}

const OAMapRendererV1 *openapoc_map_renderer_v1(void)
{
	static const OAMapRendererV1 api = {sizeof(OAMapRendererV1),
	                                    sizeof(OAMapFrame),
	                                    create,
	                                    destroy,
	                                    render,
	                                    project,
	                                    ray,
	                                    scroll,
	                                    input};
	return &api;
}
