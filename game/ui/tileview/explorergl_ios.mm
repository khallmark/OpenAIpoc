#include "game/ui/tileview/explorergl.h"
#import <OpenGLES/EAGL.h>

namespace OpenApoc
{
RestoreContext::RestoreContext() : previous((__bridge_retained void *)[EAGLContext currentContext])
{
}

RestoreContext::~RestoreContext()
{
	EAGLContext *saved = (__bridge_transfer EAGLContext *)previous;
	if ([EAGLContext currentContext] != saved)
	{
		glFlush();
		[EAGLContext setCurrentContext:saved];
	}
}

ExplorerGL::~ExplorerGL()
{
	EAGLContext *owned = (__bridge_transfer EAGLContext *)context;
	if (owned && [EAGLContext currentContext] == owned)
		[EAGLContext setCurrentContext:nil];
}

bool ExplorerGL::open()
{
	// All rendering and readback use our own FBOs; no UIKit drawable or SDL window is needed.
	if (!context)
		context =
		    (__bridge_retained void *)[[EAGLContext alloc] initWithAPI:kEAGLRenderingAPIOpenGLES3];
	if (!context)
		return false;
	if ([EAGLContext currentContext])
		glFlush();
	return [EAGLContext setCurrentContext:(__bridge EAGLContext *)context];
}
} // namespace OpenApoc
