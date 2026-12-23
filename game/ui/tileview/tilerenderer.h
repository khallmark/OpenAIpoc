#pragma once

// Native mod boundary. Export openapoc_tile_renderer_v4; a different ABI needs
// a different symbol. No C++ ownership, game pointers or graphics handles cross it.
#include <stdint.h>

#ifdef __cplusplus
extern "C"
{
#endif

	typedef struct OACityTile
	{
		uint8_t sprite[65 * 49], solid[32 * 32 * 16], general, building;
	} OACityTile;

	typedef struct OACityFrame
	{
		// Original map coordinates: (0,0,0) is game tile (20,20,1). x is fastest.
		const OACityTile *tiles; // 960 entries; zero is empty
		const int32_t *layout;   // 100 x 100 x 10
		const int32_t *lots;     // half-open x0,y0,x1,y1 rectangles
		int32_t lotCount;
		const uint8_t *palette; // 256 RGBA entries
		int32_t width, height;
	} OACityFrame;

	typedef struct OATileImage
	{
		const uint8_t *rgba; // top down; valid until the next call on this instance
		int32_t width, height;
		uint64_t revision; // city image identity, independent of translation
		int32_t hideWalls; // exclude hidden Battlescape walls from picking
	} OATileImage;

	typedef struct OAPoint2
	{
		float x, y;
	} OAPoint2;
	typedef struct OAPoint3
	{
		float x, y, z;
	} OAPoint3;
	typedef struct OARay
	{
		OAPoint3 start, end;
	} OARay;
	enum OAInputKind
	{
		OA_KEY_DOWN,
		OA_KEY_UP,
		OA_WHEEL,
		OA_CANCEL
	};
	typedef struct OAInputEvent
	{
		int32_t kind, key;   // OAInputKind, SDL keycode for key events
		int32_t x, y, wheel; // viewport pixels and vertical steps for OA_WHEEL
	} OAInputEvent;

	// Coordinates here and in frame.center are game tiles (including the City border)
	// and top-left viewport pixels. Use the last successful scene until the next draw.
	typedef struct OAViewHooks
	{
		// Optional. Queue changes for scene. Return nonzero to consume. OA_CANCEL releases
		// held inputs. Input continues while scene declines frames to allow switching back.
		int (*input)(void *instance, const OAInputEvent *event);
		// Return zero for points behind the camera or pixels with no picking ray.
		int (*project)(void *instance, const OAPoint3 *world, OAPoint2 *screen);
		// A finite segment, nearest first. It may start inside the map or run horizontally.
		int (*unproject)(void *instance, const OAPoint2 *screen, OARay *ray);
		// Convert a base-game scroll displacement in pixels to a displacement in tiles.
		int (*scroll)(void *instance, const OAPoint2 *pixels, OAPoint2 *tiles);
	} OAViewHooks;

	// Lengths are voxels of the original map, like OACityFrame: a tile is 32 x 32 x 16
	// and (0,0,0) is the corner of game tile (20,20,1).
	typedef struct OAMount
	{
		const char *type; // VEQUIPMENTTYPE_*
		int32_t slot;     // position in the vehicle type's equipment layout, -1 for inside
		float shot;       // seconds since this weapon fired; negative when long ago
	} OAMount;

	typedef struct OASprite
	{
		const uint8_t *rgba; // straight alpha; null when there is no picture
		int32_t width, height;
		float x, y;   // top left from the projected position, in pixels at scale sqrt(2)
		uint64_t key; // equal keys have equal pixels for the life of the instance
	} OASprite;

	enum OABanking
	{
		OA_FLAT,
		OA_LEFT,
		OA_RIGHT,
		OA_ASCENDING,
		OA_DESCENDING
	};
	enum OASceneKind
	{
		OA_EFFECT,
		OA_VEHICLE,
		OA_SCENERY,
		OA_PROJECTILE
	};
	typedef struct OASceneObject
	{
		const char *id;   // the game's name for this vehicle; null for an effect
		const char *type; // VEHICLETYPE_*; null for non-vehicles
		const OAMount *mounts;
		int32_t mountCount; // -1 when the player may not know the equipment
		float position[3];
		int32_t kind;              // OASceneKind
		float tail[3];             // displacement to end of projectile trail on its first sample
		OASprite sprite;           // Classic picture at this camera angle
		float facing, velocity[3]; // clockwise radians from north, game velocity
		int32_t banking, road, stunned, crashed, falling, cloaked; // OABanking and flags
		float health, ground; // health fraction, surface height or -1
		// Player vehicles only. Negative cloak time means no pending cloak.
		int32_t shield, maxShield, aiming, engine;
		float cloakSeconds;
		int32_t cell; // where a falling part of the city stood, one more than its index in
		              // the layout; zero for everything else. A part that still stands but
		              // is about to fall has no sprite.
	} OASceneObject;

	typedef struct OASceneFrame
	{
		OACityFrame city;
		OAPoint3 center;
		const OASceneObject *objects;
		int32_t objectCount;
		double hour;
		const uint8_t *dayPalette, *duskPalette; // 256 RGBA entries each
		double seconds;                          // of the game's clock, for what turns and flickers
	} OASceneFrame;

	typedef struct OATileRendererV4
	{
		uint32_t frameSize, objectSize; // sizeof(OASceneFrame), sizeof(OASceneObject)
		// One instance per view. Inputs are borrowed during the call. Never throw across it.
		void *(*create)(const char *modDirectory);
		void (*destroy)(void *instance);
		// Fill an opaque image of the frame's size. Return zero to have the game draw
		// this frame in the classic view, with classic picking.
		int (*scene)(void *instance, const OASceneFrame *frame, OATileImage *image);
		OAViewHooks view;
	} OATileRendererV4;

	const OATileRendererV4 *openapoc_tile_renderer_v4(void);

#ifdef __cplusplus
}
#endif
