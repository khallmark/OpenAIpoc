#pragma once

#ifdef __cplusplus
extern "C"
{
#endif

	// Optional side channel for a single scene call. Both handles are borrowed.
	typedef struct OAMetalFrame
	{
		void *queue;   // Host id<MTLCommandQueue>; submit the scene here before returning.
		void *texture; // Module id<MTLTexture>, RGBA8Unorm, bottom row first, or null for CPU.
	} OAMetalFrame;

	// Set the calling thread's frame before scene(), then clear it with null immediately after.
	void openapoc_metal_frame_v1(OAMetalFrame *frame);

#ifdef __cplusplus
}
#endif
