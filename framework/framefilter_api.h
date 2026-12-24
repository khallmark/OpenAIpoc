#pragma once

#include <stdint.h>

#ifdef __cplusplus
extern "C"
{
#endif
	// Tightly packed RGBA8, top left first. Output must be opaque and the same size.
	typedef struct OAPixels
	{
		const uint8_t *rgba;
		uint32_t width, height;
	} OAPixels;

	enum OAInputKind
	{
		OA_KEY_DOWN,
		OA_KEY_UP,
		OA_MOUSE_MOVE,
		OA_MOUSE_DOWN,
		OA_MOUSE_UP,
		OA_WHEEL
	};
	typedef struct OAInput
	{
		uint32_t kind;
		int32_t code; // SDL2 keycode or mouse button mask
		int32_t x, y; // mouse position in logical display pixels
		int32_t wheelX, wheelY;
	} OAInput;

	enum OAViewKind
	{
		OA_OTHER,
		OA_CITY,
		OA_BATTLE
	};
	typedef struct OAView
	{
		uint32_t kind;
		float center[3]; // x, y, z in tiles, zero for OA_OTHER
	} OAView;

	typedef struct OAFrame
	{
		OAPixels pixels; // final window, after scaling, including UI and cursor
		uint32_t displayWidth, displayHeight; // logical size before scaling
		OAView view;
		const OAInput *events; // observations since last render, in game delivery order
		uint32_t eventCount;
		uint64_t timeMs; // monotonic, unspecified origin
	} OAFrame;

	typedef struct OAFrameFilter
	{
		void *instance;
		// Input is borrowed for this call. Leave output empty to keep Classic, or lend
		// the mod's pixels until the next render or destroy. Never throw across the ABI.
		void (*render)(void *instance, const OAFrame *frame, OAPixels *output);
		void (*destroy)(void *instance);
	} OAFrameFilter;

	// Export this symbol. Return nonzero with both callbacks set, or zero on failure.
	int openapoc_frame_filter_v1(OAFrameFilter *filter);
#ifdef __cplusplus
}
#endif
