#pragma once
// Film copy only: told of every sound the game plays.
#include "framework/sound.h"
#include <functional>
namespace OpenApoc::Film
{
inline std::function<void(const sp<Sample> &, float)> heard;
}
