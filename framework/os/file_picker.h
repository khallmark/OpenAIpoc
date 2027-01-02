#pragma once

#include "library/strings.h"

#ifdef __APPLE__
#include <TargetConditionals.h>
#endif

namespace OpenApoc
{

// Blocking native picker for an ISO file or extracted CD directory.
// Returns empty string if the user cancels or the platform has no picker.
UString pickCdPath();

#if defined(__APPLE__) && TARGET_OS_IPHONE
// The app folder exposed in Files. Empty if the container is unavailable.
UString iosDocumentsPath();
#endif

} // namespace OpenApoc
