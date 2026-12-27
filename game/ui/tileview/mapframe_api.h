#pragma once

// Native boundary for a mod that draws the City or Battle map instead of the Classic tiles.
// The game keeps the simulation, visibility rules, orders and everything drawn over the map.
// The mod owns its camera. All world positions are absolute tile coordinates, z up.
#include "framework/framefilter_api.h"

#ifdef __cplusplus
extern "C"
{
#endif
	// The scene. It holds what the current player may see and nothing else: do not guess at
	// what is missing. Everything is borrowed for one render call. Text is the game's own ID.

	typedef struct OAMapSprite
	{
		const uint8_t *pixels; // top left first, null when there is no picture
		int32_t width, height;
		int32_t bytes; // per pixel: 1 for an index into the palette, 0 being clear, or 4 for RGBA
		float x, y;    // of the top left corner, in Classic pixels from the projected position
		uint64_t key;  // equal keys have equal pixels for the life of the view
	} OAMapSprite;

	enum OAPartKind
	{
		OA_CITY_GENERAL,
		OA_CITY_ROAD,
		OA_CITY_TUBE_JUNCTION,
		OA_CITY_TUBE,
		OA_CITY_WALL,
		OA_BATTLE_GROUND,
		OA_BATTLE_LEFT_WALL,
		OA_BATTLE_RIGHT_WALL,
		OA_BATTLE_FEATURE
	};
	enum OAPartFlags
	{
		OA_PART_BUILDING = 1, // of a City building
		OA_PART_WALKABLE = 2, // in the City, on foot
		OA_PART_DOOR = 4,
		OA_PART_LIFT = 8
	};
	typedef struct OAPartType
	{
		const char *id;
		int32_t kind, flags;
		OAMapSprite sprite, overlay;
		// The solid shape as bits, x first, then y, then z, lowest bit first. May be null.
		const uint8_t *voxels;
		int32_t voxelSize[3];
	} OAPartType;

	enum OAPartState
	{
		OA_PART_RESTS,
		OA_PART_WILL_FALL,
		OA_PART_FALLS
	};
	typedef struct OAMapPart
	{
		uint32_t type; // place in OAMapFrame::partTypes
		int32_t state;
		int32_t cell[3];   // where it belongs
		float position[3]; // of its lowest corner
		float open;        // of a door, 0 to 1
	} OAMapPart;

	typedef struct OALot
	{
		const char *building, *function;
		int32_t bounds[4]; // x0, y0, x1, y1 in tiles, the end excluded
	} OALot;

	typedef struct OAMapMount
	{
		const char *type;
		int32_t slot;    // place in the vehicle type's equipment layout, -1 when unknown
		int32_t inside;  // not visible on the hull
		float sinceShot; // seconds, negative when it is ready to fire
	} OAMapMount;

	enum OAVehicleFlags
	{
		OA_VEHICLE_GROUND = 1,
		OA_VEHICLE_OWNED = 2, // by the player, who alone knows mounts, shield and aim
		OA_VEHICLE_CLOAKED = 4,
		OA_VEHICLE_STUNNED = 8,
		OA_VEHICLE_CRASHED = 16,
		OA_VEHICLE_FALLING = 32,
		OA_VEHICLE_AIMING = 64
	};
	enum OABanking
	{
		OA_BANK_FLAT,
		OA_BANK_LEFT,
		OA_BANK_RIGHT,
		OA_BANK_ASCENDING,
		OA_BANK_DESCENDING
	};
	typedef struct OAVehicle
	{
		const char *id, *type;
		int32_t flags, banking;
		float position[3], velocity[3];
		float facing; // radians clockwise from north
		float ground; // height of the surface below, negative for none
		float health; // 0 to 1
		float shield; // 0 to 1, negative when there is none or the player may not know
		const OAMapMount *mounts;
		int32_t mountCount; // -1 when the player may not know
		OAMapSprite sprite;
	} OAVehicle;

	enum OAMapBody
	{
		OA_BODY_STANDING,
		OA_BODY_FLYING,
		OA_BODY_KNEELING,
		OA_BODY_PRONE,
		OA_BODY_JUMPING,
		OA_BODY_THROWING,
		OA_BODY_DOWNED,
		OA_BODY_DEAD
	};
	enum OAMapHand
	{
		OA_HAND_AT_EASE,
		OA_HAND_AIMING,
		OA_HAND_FIRING
	};
	enum OAMapGait
	{
		OA_GAIT_STILL,
		OA_GAIT_WALK,
		OA_GAIT_RUN,
		OA_GAIT_STRAFE,
		OA_GAIT_BACKWARD,
		OA_GAIT_BRAINSUCK
	};
	enum OAUnitFlags
	{
		OA_UNIT_OWNED = 1,
		OA_UNIT_LARGE = 2,
		OA_UNIT_CLOAKED = 4,
		OA_UNIT_ON_LIFT = 8,
		OA_UNIT_BURNING = 16
	};
	typedef struct OAUnit
	{
		const char *id, *type;
		const char *look[5];   // its own body, helmet, left arm, right arm and legs, or null
		const char *armour[5]; // worn over them, or null
		const char *item;      // in its hands, or null
		int32_t flags;
		float position[3]; // of the feet
		float facing;      // radians clockwise from north
		float ground;      // height of the surface below, negative for none
		int32_t body, nextBody, hand, nextHand;
		float bodyDone, handDone; // how far the change is, 0 to 1
		int32_t gait;
		float stride;    // place in the walking cycle, 0 to 1
		float target[3]; // the tile that it aims at, when a hand is not at ease
	} OAUnit;

	typedef struct OAItem
	{
		const char *type;
		float position[3];
		int32_t falling;
	} OAItem;

	enum OAEffectKind
	{
		OA_EFFECT,       // a blast or another short animation
		OA_EFFECT_SMOKE, // of a damaged vehicle
		OA_EFFECT_GATE,  // of the dimension
		OA_EFFECT_BEAM,
		OA_EFFECT_MISSILE,
		OA_EFFECT_FIRE, // hazards from here on
		OA_EFFECT_GAS
	};
	typedef struct OAEffect
	{
		int32_t kind;
		const char *type; // null for a shot
		int32_t group;    // of a shot: a number of its own while it flies, on each of its pictures
		// A shot's vehicle or unit, or null when the player does not see it. A gate's place in
		// the City's list is in `group`.
		const char *firer;
		int32_t originKnown;
		float origin[3]; // where the shot was fired, when the player may know
		float position[3];
		float age; // 0 to 1 of its life. For hazards, 1 minus the current strength (fire or gas).
		OAMapSprite sprite;
	} OAEffect;

	// A picture that the game asks for, such as a stop on a tour. The camera that takes it is
	// yours. Keep the player's own camera for when the request ends.
	typedef struct OAMapShot
	{
		float target[3]; // the middle of the picture, in tiles
		float yaw;       // of the line of sight, radians clockwise from north
		float pitch;     // of the line of sight, radians down from the horizon
		float distance;  // from the eye to the target in tiles, 0 for a parallel view
		float size[2];   // tiles to fit across and up the picture at the target
	} OAMapShot;

	typedef struct OAMapFrame
	{
		uint64_t id;                // never zero, new for every render call of a view
		OAView view;                // OA_CITY or OA_BATTLE, and where the game's map is centered
		const OAMapShot *shot;      // null while the camera is the player's
		uint32_t width, height;     // logical size of the map surface
		int32_t mapSize[3];         // in tiles
		int32_t tileUnits[3];       // voxels in one tile
		int32_t floorFrom, floorTo; // floors to show, floorTo excluded
		uint64_t ticks;             // of the game's clock since a midnight, still on pause
		uint32_t ticksPerSecond;
		float stepFraction; // how far this draw is between two simulation steps, 0 to 1
		uint64_t timeMs;    // monotonic, unspecified origin

		const char *map;        // the City's ID, null in Battle
		const uint8_t *palette; // 256 RGBA entries, as Classic shows them now
		// The City's own palettes at noon, at dusk and at night. Null in Battle.
		const uint8_t *dayPalette, *duskPalette, *nightPalette;

		// Grows during a view. An entry keeps its place, so meshes can be stored by index.
		const OAPartType *partTypes;
		uint32_t partTypeCount;
		// Everything that stands still. The revision changes with it.
		const OAMapPart *parts;
		uint32_t partCount;
		uint64_t partsRevision;
		// The City before any damage. It never changes.
		const OAMapPart *originalParts;
		uint32_t originalPartCount;
		// What falls, and doors that are not shut.
		const OAMapPart *movingParts;
		uint32_t movingPartCount;
		const OALot *lots;
		uint32_t lotCount;
		const OAVehicle *vehicles;
		uint32_t vehicleCount;
		// Units, items and effects of all floors. Show those between floorFrom and floorTo.
		const OAUnit *units;
		uint32_t unitCount;
		const OAItem *items;
		uint32_t itemCount;
		const OAEffect *effects;
		uint32_t effectCount;
	} OAMapFrame;

// Changes with the layout of any record above.
#define OA_MAP_SCENE_SIZE                                                                          \
	(sizeof(OAMapFrame) + sizeof(OAMapSprite) * 3 + sizeof(OAPartType) * 5 +                       \
	 sizeof(OAMapPart) * 7 + sizeof(OALot) * 11 + sizeof(OAMapMount) * 13 +                        \
	 sizeof(OAVehicle) * 17 + sizeof(OAUnit) * 19 + sizeof(OAItem) * 23 + sizeof(OAEffect) * 29 +  \
	 sizeof(OAMapShot) * 31)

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
		uint32_t size, sceneSize; // sizeof(OAMapRendererV1), OA_MAP_SCENE_SIZE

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
