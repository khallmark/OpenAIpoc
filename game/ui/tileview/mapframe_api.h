#pragma once

// Native boundary for a mod that draws the City or Battle map instead of the Classic tiles.
// The game keeps the simulation, visibility rules, orders and everything drawn over the map.
// The mod owns its camera. All world positions are absolute tile coordinates, z up.
#include "framework/framefilter_api.h"

#ifdef __cplusplus
extern "C"
{
#endif
	typedef struct OAMapFrame
	{
		uint64_t id;                // never zero, new for every render call of a view
		OAView view;                // OA_CITY or OA_BATTLE, and where the game's map is centered
		uint32_t width, height;     // logical size of the map surface
		int32_t mapSize[3];         // in tiles
		int32_t tileUnits[3];       // voxels in one tile
		int32_t floorFrom, floorTo; // floors to show, floorTo excluded
		uint64_t ticks;             // of the simulation, which stands still on pause
		uint32_t ticksPerSecond;
		float stepFraction; // how far this draw is between two simulation steps, 0 to 1
		uint64_t timeMs;    // monotonic, unspecified origin
	} OAMapFrame;

	typedef struct OAMapImage
	{
		uint64_t frameId; // must repeat OAMapFrame::id
		OAPixels pixels;  // opaque, and exactly the size of the frame
		uint64_t byteCount;
	} OAMapImage;

	enum OAMapStatus
	{
		OA_MAP_PREPARING,   // draw Classic for now and ask again
		OA_MAP_DRAWN,       // the image is valid until the next render or destroy
		OA_MAP_UNSUPPORTED, // this frame needs Classic, a later one may not
		OA_MAP_FAILED       // stop asking for the life of this view
	};

	typedef struct OAMapRendererV1
	{
		uint32_t size, frameSize; // sizeof(OAMapRendererV1), sizeof(OAMapFrame)

		// One instance for each live view. `directory` is the folder of the module. On failure
		// return null and write a reason for the player into `error`, UTF-8 with a final zero.
		// Never throw across this boundary.
		void *(*create)(const char *directory, char *error, uint32_t errorSize);
		void (*destroy)(void *instance);
		// Returns an OAMapStatus. The frame is borrowed for this call only. OA_MAP_FAILED also
		// takes a reason in `error`.
		int (*render)(void *instance, const OAMapFrame *frame, OAMapImage *image, char *error,
		              uint32_t errorSize);

		// The camera of an image that the game shows. `frameId` names that image: camera input
		// received since then must not change these answers. Return zero for no answer.
		int (*project)(void *instance, uint64_t frameId, const float world[3], float screen[2]);
		// The segment under a logical pixel, from the viewer into the map.
		int (*ray)(void *instance, uint64_t frameId, const float screen[2], float nearest[3],
		           float farthest[3]);
		// How far the center moves on the map when the game scrolls by this many pixels.
		int (*scroll)(void *instance, uint64_t frameId, const float pixels[2], float tiles[2]);

		// Optional. Keys, wheel and pointer movement that no form took, also while Classic is
		// on screen. Return nonzero to keep a key or the wheel from the game. Clicks and
		// orders stay with the game.
		int (*input)(void *instance, const OAInput *input);
	} OAMapRendererV1;

	// Export this symbol. The table must outlive every instance.
	const OAMapRendererV1 *openapoc_map_renderer_v1(void);
#ifdef __cplusplus
}
#endif
