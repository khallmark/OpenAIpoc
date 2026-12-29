#pragma once

// Native mod boundary. Export openapoc_tile_renderer_v1 or _v5; a different ABI needs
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
		int32_t dusk;
		int32_t width, height, originX, originY; // projected map origin in display pixels
	} OACityFrame;

	typedef struct OATileImage
	{
		const uint8_t *rgba; // top down; valid until the next call on this instance
		int32_t width, height, x, y;
		uint64_t revision; // city image identity, independent of translation
	} OATileImage;

	enum OAObjectKind
	{
		OA_GROUND,
		OA_LEFT_WALL,
		OA_RIGHT_WALL,
		OA_FEATURE,
		OA_UNIT,
		OA_VEHICLE
	};

	typedef struct OATileObject
	{
		int32_t kind, facing; // clockwise from north in 45 degree steps
		const char *id, *pose;
	} OATileObject;

	typedef struct OATileRendererV1
	{
		// One instance per view. Inputs are borrowed only during the call. Never
		// throw across this boundary. Return zero for classic fallback.
		void *(*create)(const char *modDirectory);
		void (*destroy)(void *instance);
		// City pixels use A=0 for empty and 1..10 for the game draw layer.
		// x,y position the image's top left in screen coordinates.
		int (*city)(void *instance, const OACityFrame *frame, OATileImage *image);
		// Static RGBA replacement cached per object descriptor in painter order.
		// x,y are relative to the object's projected draw centre.
		int (*object)(void *instance, const OATileObject *object, OATileImage *image);
	} OATileRendererV1;

	const OATileRendererV1 *openapoc_tile_renderer_v1(void);

	// Version 5 draws the whole live city from any angle: scenery and moving objects
	// together, with one depth buffer. The game keeps the camera, input, visibility,
	// simulation and everything drawn over the city.
	//
	// Lengths are voxels of the original map, like OACityFrame: a tile is 32 x 32 x 16
	// and (0,0,0) is the corner of game tile (20,20,1).
	typedef struct OAMount
	{
		const char *type; // VEQUIPMENTTYPE_*
		int32_t slot;     // position in the vehicle type's equipment layout, -1 for inside
		float shot;       // seconds since this weapon fired; negative when long ago
	} OAMount;

	// Optional offscreen model view. Inputs live only for this call. On success the caller's
	// buffer holds width * height top-down premultiplied RGBA pixels. Zero keeps Classic art.
	typedef struct OAPreview
	{
		const char *type, *look;
		const OAMount *mounts;
		int32_t count, equipment;
		const char *armour[5]; // body, helmet, left arm, right arm, legs
		const char *hands[2];  // right, left
		int32_t piece[2];      // armour region (1..5), zero for whole items
		float yaw, pitch, zoom;
	} OAPreview;
	typedef struct OAModelPreviewV1
	{
		void *(*create)(const char *modDirectory);
		void (*destroy)(void *instance);
		int (*draw)(void *instance, const OAPreview *view, int32_t width, int32_t height,
		            uint8_t *pixels);
	} OAModelPreviewV1;
	const OAModelPreviewV1 *openapoc_model_preview_v1(void);

	typedef struct OASprite
	{
		const uint8_t *rgba; // straight alpha; null when there is no picture
		int32_t width, height;
		float x, y;   // top left from the projected position, in pixels at scale sqrt(2)
		uint64_t key; // equal keys have equal pixels for the life of the instance
	} OASprite;

	enum OADrawn
	{
		OA_NOT_DRAWN,
		OA_DRAWN_MODEL,
		OA_DRAWN_SPRITE
	};

	// Use the hull for its ground shadow while the craft itself uses the classic sprite.
	enum
	{
		OA_SHADOW_ONLY = -2
	};

	enum OAWalkerAction
	{
		OA_WALKER_IDLE,
		OA_WALKER_WALK,
		OA_WALKER_SLAM
	};

	typedef struct OAWalker
	{
		int32_t action;         // OAWalkerAction
		float phase;            // fraction of the current walk or attack cycle
		OASprite shadow, lower; // under the upper sprite, only for fallback
	} OAWalker;

	typedef struct OASceneObject
	{
		const char *id;   // the game's name for this vehicle; null for an effect
		const char *type; // VEHICLETYPE_*; null when only the sprite may be used
		const OAMount *mounts;
		int32_t mountCount; // -1 for hidden equipment, or OA_SHADOW_ONLY
		float position[3];
		int32_t road;      // drives on the city's surface, which the renderer may follow
		float facing;      // radians clockwise from north
		float bank, pitch; // radians; positive leans left and climbs
		float thrust;      // 0 to 1, for engines
		float burner;      // 0 to 1, how far the full flame of a fast craft has grown
		float health;      // 0 to 1; zero requests a wreck even when the craft has health left
		float shield, hit; // what is left of the shield and how recently it was struck,
		                   // 0 to 1; both zero when the player may not know of it
		int32_t aiming;    // has a target to attack; zero when the player may not know
		float shadow;      // height of the ground below, which carries the shadow and keeps
		                   // a model from sinking in; negative for none
		uint8_t tint[4];   // RGBA multiplier for both sprites and models
		OASprite sprite;   // the classic picture for this camera, for objects without a model
		int32_t drawn;     // written by the renderer: OADrawn
		int32_t cell;      // where a falling part of the city stood, one more than its index in
		                   // the layout; zero for everything else. A part that still stands but
		                   // is about to fall has no sprite.
		int32_t crossing;  // 1 out of a dimension gate, -1 into it, 0 for neither
		float crossed;     // gate: seconds since transit; craft: seconds since exit or until entry
		const OAWalker *walker; // null for ordinary craft
		float drawCenter[3];    // centre of the placed hull, in scene voxels, returned with drawn
	} OASceneObject;

	// A shot, a blast or the full flame of an engine. Its light falls on what is around it.
	typedef struct OALight
	{
		float position[3], tail[3]; // the tail runs from the position to the end of a beam
		float color[3], radius;
	} OALight;

	enum OAWeather
	{
		OA_CLEAR,
		OA_RAIN,
		OA_STORM
	};

	// A model of the city that is transparent, because it hides what the view follows.
	typedef struct OAFade
	{
		int32_t number; // where it stands, see OASceneFrame::faded
		float opacity;
	} OAFade;

	// A shot that broke some of the ruins around the human city.
	typedef struct OARuinHit
	{
		float position[3], power; // the damage of the shot
	} OARuinHit;

	enum OAStruck
	{
		OA_STRUCK_NOTHING,
		OA_STRUCK_GROUND,
		OA_STRUCK_RUIN,
		OA_STRUCK_COLLAPSE // and some of the ruin came down
	};

	typedef struct OASceneFrame
	{
		OACityFrame city; // originX and originY are unused
		// Orthographic. 45, 30 and sqrt(2) reproduce the classic projection. The city keeps
		// its full height from every angle, whatever it hides.
		double yaw, pitch, scale, center[3];
		// 100 x 100 x 10 like the layout: which of these models each part belongs to, or zero.
		// Null when there are none. The farthest from the viewer comes first. Only their outer
		// surface shows, never the inside.
		const uint8_t *faded;
		const OAFade *fades;
		int32_t fadeCount;
		OASceneObject *objects;
		int32_t objectCount;
		// Light the city by the game's clock instead of by its fading palette. The weather
		// is only a look: the game has none.
		int32_t dynamic, weather; // OAWeather
		double hour;
		const uint8_t *dayPalette, *duskPalette; // 256 RGBA entries each
		const OALight *lights;
		int32_t lightCount;
		double seconds; // of the game's clock, for what turns and flickers
		// The city as it was before any damage, like city.layout, and whether it is that of the
		// Alien Dimension.
		const int32_t *untouched;
		int32_t dimension;
		// All that the ruins have taken in this game, the oldest first. The game keeps them.
		const OARuinHit *ruinHits;
		int32_t ruinHitCount;
		// A part is falling or about to fall anywhere in the city, even outside the view.
		int32_t collapsing;
	} OASceneFrame;

	typedef struct OATileRendererV5
	{
		uint32_t frameSize, objectSize; // sizeof(OASceneFrame), sizeof(OASceneObject)
		// Same lifetime rules as version 1.
		void *(*create)(const char *modDirectory);
		void (*destroy)(void *instance);
		// Fill an opaque image of the frame's size. Return zero to have the game draw
		// this frame in the classic view, with classic picking.
		int (*scene)(void *instance, OASceneFrame *frame, OATileImage *image);
		// What a shot meets first on its way through the ruins that the last frame showed, see
		// OAStruck, and where. It breaks a ruin at once, and the game adds that to `ruinHits`.
		// Without power this only looks.
		int (*strike)(void *instance, const float from[3], const float to[3], float power,
		              float at[3]);
	} OATileRendererV5;

	const OATileRendererV5 *openapoc_tile_renderer_v5(void);

	// Optional v5 extension. Query a launch pose before clipping sprites and ranking lights.
	// For scene(), mount points into the corresponding object's mount list.
	typedef struct OAFire
	{
		const OAMount *mount;
		float target[3]; // city voxels
		uint32_t barrel, rounds;
	} OAFire;

	typedef struct OATileFireV1
	{
		int (*muzzle)(void *instance, int32_t alien, const OASceneObject *hull, const OAFire *fire,
		              float tip[3]); // zero when there is no visible muzzle
		int (*scene)(void *instance, OASceneFrame *frame, OATileImage *image, const OAFire *fire,
		             int32_t count);
	} OATileFireV1;
	const OATileFireV1 *openapoc_tile_fire_v1(void);

#ifdef __cplusplus
}
#endif
