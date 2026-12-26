#pragma once

#include <string>

namespace OpenApoc
{
// The library's battle shaders know only a parallel view, and its city shaders are baked for
// one. Give both a perspective when they are compiled, so that the library stays as it is.
// Without a distance to the eye the picture is the parallel one.
//
// Throws when a shader no longer reads as this expects.
std::string withLens(std::string shader);
} // namespace OpenApoc
