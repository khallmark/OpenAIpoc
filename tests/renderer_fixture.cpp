#include "game/ui/tileview/battlerenderer.h"

#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT __attribute__((visibility("default")))
#endif

static int instance;
static void *create(const char *) { return &instance; }
static void destroy(void *) {}

// Pinhole at (2, 1, 3) looking along +Y, focal length 100 pixels.
static int project(void *, const OAPoint3 *p, OAPoint2 *screen)
{
	if (p->y <= 1)
		return 0;
	*screen = {320 + 100 * (p->x - 2) / (p->y - 1), 240 - 100 * (p->z - 3) / (p->y - 1)};
	return 1;
}

static int unproject(void *, const OAPoint2 *p, OARay *ray)
{
	*ray = {{2, 1, 3}, {2 + p->x - 320, 101, 3 + 240 - p->y}};
	return p->x >= 0;
}

static const OAViewHooks view = {[](void *, const OAInputEvent *e) -> int
                                 { return e->kind == OA_KEY_DOWN && e->key == 'j'; }, project,
                                 unproject,
                                 [](void *, const OAPoint2 *p, OAPoint2 *tiles)
                                 {
	                                 *tiles = {p->x / 10, -p->y / 10};
	                                 return 1;
                                 }};

extern "C" EXPORT const OATileRendererV4 *openapoc_tile_renderer_v4()
{
	static const OATileRendererV4 api = {sizeof(OASceneFrame),
	                                     sizeof(OASceneObject),
	                                     create,
	                                     destroy,
	                                     [](void *, const OASceneFrame *, OATileImage *)
	                                     { return 0; },
	                                     view};
	return &api;
}

extern "C" EXPORT const OABattleRendererV3 *openapoc_battle_renderer_v3()
{
	// An incompatible battle entry must not prevent the city entry from working.
	static const OABattleRendererV3 api = {sizeof(OABattleFrame),
	                                       sizeof(OABattleUnit) + 1,
	                                       create,
	                                       destroy,
	                                       [](void *, const OABattleFrame *, OATileImage *)
	                                       { return 0; },
	                                       view};
	return &api;
}
