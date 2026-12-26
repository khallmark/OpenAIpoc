#pragma once
// Film copy only: a perspective camera, through the viewer's flight branch of the shaders. The
// camera's center is then the eye and its scale the focal length in pixels.
#include <cstdlib>
namespace OpenApoc
{
inline bool flying()
{
	const char *on = std::getenv("OA_FLY");
	return on && *on == '1';
}
} // namespace OpenApoc
