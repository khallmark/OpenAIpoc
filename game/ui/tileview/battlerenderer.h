#pragma once

// Native mod boundary for the battle, beside the city's in tilerenderer.h and with the
// same lifetime rules. The game passes only what the current player may see: tiles that nobody
// discovered yet and units, shots or clouds out of sight are missing here. Do not guess at them.
//
// Lengths are texels of the tactical map: a tile is 24 x 24 x 20, z points up.
#include "game/ui/tileview/tilerenderer.h"

#ifdef __cplusplus
extern "C"
{
#endif

	// Map part identifiers are game type IDs, e.g. BATTLEMAPPART_54ufo4_GD_12.
	typedef struct OABattlePart
	{
		uint16_t x, y, z; // tile indices, unlike moving part positions in texels
		const char *type;
	} OABattlePart;

	// A map part that moves: a door between open and closed, or a part that falls.
	typedef struct OAMovingPart
	{
		float position[3];
		const char *type;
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

	enum OAGait
	{
		OA_STILL,
		OA_WALK,
		OA_RUN,
		OA_STRAFE,
		OA_BACKWARD,
		OA_BRAINSUCK
	};

	typedef struct OABattleUnit
	{
		const char *type;      // AGENTTYPE_*
		const char *look;      // the picture set of its body, which tells variants apart
		const char *armour[5]; // body, helmet, left arm, right arm, legs: AEQUIPMENTTYPE_* or null
		const char *item;      // in its hands: AEQUIPMENTTYPE_* or null
		float position[3], facing;              // the feet; radians clockwise from north
		int32_t body, nextBody, hand, nextHand; // OABody, OAHand
		float bodyDone, handDone;               // how far the change is, 0 to 1
		int32_t gait;                           // OAGait
		float stride;                           // place in the walking cycle, 0 to 1
		float targetDelta[3];                   // tile displacement while aiming
		const char *id;
		float ground;                 // height of its shadow; negative for none
		int32_t large, cloaked, lift; // lift: on a lift, whose beam must not hide it
		int32_t burning;
	} OABattleUnit;

	typedef struct OABattleItem
	{
		const char *type; // AEQUIPMENTTYPE_*
		float position[3];
	} OABattleItem;

	enum OAEffectKind
	{
		OA_FIRE,
		OA_SMOKE,
		OA_DOODAD
	};
	typedef struct OABattleEffect
	{
		int32_t kind;
		float position[3];
		uint32_t age, lifetime;
		OASprite sprite;
	} OABattleEffect;

	typedef struct OAShot
	{
		float from[3], to[3];
		int32_t missile;
		OASprite sprite;
	} OAShot;

	typedef struct OABattleFrame
	{
		int32_t size[3]; // of the map in tiles
		const OABattlePart *parts;
		int32_t partCount;
		uint64_t revision; // changes with the parts
		const OAMovingPart *moving;
		int32_t movingCount;
		const OABattleUnit *units;
		int32_t unitCount;
		const OABattleItem *items;
		int32_t itemCount;
		const OABattleEffect *effects;
		int32_t effectCount;
		const OAShot *shots;
		int32_t shotCount;
		OAPoint3 center;
		int32_t level; // draw the floors below this one
		int32_t solo;  // only the top one of them
		int32_t width, height;
		double seconds; // of the game's clock
	} OABattleFrame;

	typedef struct OABattleRendererV3
	{
		uint32_t frameSize, unitSize; // sizeof(OABattleFrame), sizeof(OABattleUnit)
		void *(*create)(const char *modDirectory);
		void (*destroy)(void *instance);
		// Fill an opaque image of the frame's size. Return zero to have the game draw this frame
		// in the classic view, with classic picking.
		int (*scene)(void *instance, const OABattleFrame *frame, OATileImage *image);
		OAViewHooks view;
	} OABattleRendererV3;

	const OABattleRendererV3 *openapoc_battle_renderer_v3(void);

#ifdef __cplusplus
}
#endif
