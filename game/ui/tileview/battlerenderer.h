#pragma once

// Native mod boundary for the live 3D battle, beside the city's in tilerenderer.h and with the
// same lifetime rules. The game passes only what the current player may see: tiles that nobody
// discovered yet and units, shots or clouds out of sight are missing here. Do not guess at them.
//
// Lengths are texels of the tactical map: a tile is 24 x 24 x 20, z points up.
#include "game/ui/tileview/tilerenderer.h"

#ifdef __cplusplus
extern "C"
{
#endif

	// A map part at rest. `kind` is OA_GROUND to OA_FEATURE and `number` its place in that
	// table of the tileset.
	typedef struct OABattlePart
	{
		uint16_t x, y, z;
		uint8_t kind, number;
	} OABattlePart;

	// A map part that moves: a door between open and closed, or a part that falls.
	typedef struct OAMovingPart
	{
		float position[3];
		int32_t kind, number;
		float open; // 0 closed to 1 open; always 0 for what falls
	} OAMovingPart;

	enum OABody
	{
		OA_STANDING,
		OA_FLYING,
		OA_KNEELING,
		OA_PRONE,
		OA_JUMPING,
		OA_THROWING,
		OA_DOWNED,
		OA_DEAD
	};

	enum OAHand
	{
		OA_AT_EASE,
		OA_AIMING,
		OA_FIRING
	};

// How much higher than far a target one floor up and one tile away is drawn: a floor is 40
// pixels high and a tile 24 texels of 1.633 as wide.
#define OA_AIM_RISE 1.361f

	enum OAGait
	{
		OA_STILL,
		OA_WALK,
		OA_RUN,
		OA_STRAFE, // to its left
		OA_BACKWARD,
		OA_BRAINSUCK,
		OA_STRAFE_RIGHT
	};

	typedef struct OABattleUnit
	{
		const char *type;      // AGENTTYPE_*
		const char *look;      // the picture set of its body, which tells variants apart
		const char *armour[5]; // body, helmet, left arm, right arm, legs: AEQUIPMENTTYPE_* or null
		const char *item;      // in its hands: AEQUIPMENTTYPE_* or null. For a unit without an
		                       // inventory, the built-in weapon of its newest shot
		int32_t leftHand;      // that built-in weapon is the left one
		float position[3], facing;              // the feet; radians clockwise from north
		int32_t body, nextBody, hand, nextHand; // OABody, OAHand
		float bodyDone, handDone;               // how far the change is, 0 to 1
		int32_t gait;                           // OAGait
		float stride;                           // place in the walking cycle, 0 to 1
		float aim;                              // radians above level, as drawn: OA_AIM_RISE
		float phase;                            // keeps idle units out of step
		float ground;                           // height of its shadow; negative for none
		int32_t large, cloaked, lift;           // lift: on a lift, whose beam must not hide it
		int32_t drawn;                          // written by the renderer: OADrawn
		float muzzle[3];                        // written with the posed weapon, in map texels
		int32_t hasMuzzle;
		int32_t itemPiece;   // of `item`, as OABattleItem::piece
		float drawCenter[3]; // body centre in map texels, refined by the posed skeleton
	} OABattleUnit;

	// A visible shot keeps its original socket after the shooter moves or changes weapons.
	typedef struct OARelease
	{
		int32_t firer; // one-based index in units, zero if not visible or weapon changed
		float launch[3], tip[3];
		int32_t tipKnown;
	} OARelease;

	typedef struct OABattleItem
	{
		const char *type; // AEQUIPMENTTYPE_*
		float position[3], facing;
		int32_t drawn; // written by the renderer: OADrawn
		OARelease release;
		// Which piece of a suit of armour it is, counted from 1 in the order of
		// OABattleUnit::armour. 0 for anything else, which is its whole model.
		int32_t piece;
	} OABattleItem;

	enum OACloudKind
	{
		OA_FIRE,
		OA_SMOKE,
		OA_BLAST,
		OA_IMPACT,
		OA_FIREBALL, // one tile of a spreading explosion
		OA_SHIELD,
		OA_ENZYME,
		OA_STUN,
		OA_DEVASTATOR,
		OA_DUST
	};

	typedef struct OACloud
	{
		int32_t kind; // OACloudKind
		float position[3], radius, color[3], alpha;
		float age; // 0 to 1 of its life
		float seed;
	} OACloud;

	// A stretch of a projectile in one colour, `to` nearer its head. A projectile comes head
	// first, as one stretch for each colour along its tail. `width` is negative on a stretch
	// that continues the one before it. A stretch without length is a head alone.
	typedef struct OAShot
	{
		float from[3], to[3], color[3], width;
		OARelease release;
		float seconds;
		float tracer;        // maximum length of a solid round's tracer; zero for energy trails
		const char *missile; // payload model on the head only, or null
		float aimDistance;   // in map texels; zero when unknown
	} OAShot;

	// A map part that broke lately, for its pieces.
	typedef struct OABreak
	{
		uint32_t id; // counts up through the battle
		int32_t kind, number;
		float position[3], blast[3]; // its low corner, and the middle of the blast
		int32_t blasted;             // whether a blast broke it
	} OABreak;

	enum OABlastLook
	{
		OA_LAUNCHER,
		OA_VORTEX,
		OA_DIMENSION,
		OA_INCENDIARY,
		OA_GAS
	};

	// One visible centre. No trajectory or source unit crosses with it.
	typedef struct OABlast
	{
		uint64_t id;
		int32_t look;
		float position[3], radius, color[3], seconds;
	} OABlast;

	typedef struct OAScorch
	{
		float position[3], radius;
	} OAScorch;

	typedef struct OABattleFrame
	{
		const char *tileset; // such as 01senate
		int32_t size[3];     // of the map in tiles
		const OABattlePart *parts;
		int32_t partCount;
		uint64_t revision; // changes with the parts
		const OAMovingPart *moving;
		int32_t movingCount;
		OABattleUnit *units;
		int32_t unitCount;
		OABattleItem *items;
		int32_t itemCount;
		const OACloud *clouds;
		int32_t cloudCount;
		const OAShot *shots;
		int32_t shotCount;
		const OALight *lights;
		int32_t lightCount;
		// Orthographic, in degrees. 45, 30 and sqrt(2) reproduce the classic projection. The
		// center is the point in the middle of the screen.
		double yaw, pitch, scale, center[3];
		int32_t level;       // draw the floors below this one
		int32_t solo, walls; // only the top one of them; draw walls
		int32_t width, height;
		double seconds;        // of the game's clock
		int32_t outdated;      // written by the renderer: its packs were baked from other models
		const OABreak *breaks; // oldest first; the same one may come again
		int32_t breakCount;
		// Clip particles and recheck shots shifted by a posed muzzle. X fastest.
		// Null when no effect needs a discovery check.
		const uint8_t *discovered;
		const OABlast *blasts;
		int32_t blastCount;
		const OAScorch *scorches;
		int32_t scorchCount;
	} OABattleFrame;

	// The number in these two names goes up with every change to what the structures above
	// mean. The sizes alone do not tell: pieces of armour and the step to the right, which
	// made this the second version, went into bytes that were there before.
	typedef struct OABattleRendererV4
	{
		uint32_t frameSize, unitSize; // sizeof(OABattleFrame), sizeof(OABattleUnit)
		void *(*create)(const char *modDirectory);
		void (*destroy)(void *instance);
		// Fill an opaque image of the frame's size. Return zero to have the game draw this frame
		// in the classic view, with classic picking.
		int (*scene)(void *instance, OABattleFrame *frame, OATileImage *image);
		uint32_t blastSize, cloudSize, shotSize;
	} OABattleRendererV4;

	const OABattleRendererV4 *openapoc_battle_renderer_v4(void);

#ifdef __cplusplus
}
#endif
