#pragma once

#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/groundfx.h"
#include <array>
#include <vector>

namespace OpenApoc
{
struct GroundCamera;

// Add a sprite of ground/effects.js: its place, tint and kind. The ground viewer also cuts its
// blasts at the walls of their room. The game has already decided where these go, so the room
// is open on every side.
void addSprite(std::vector<float> &to, const GroundCamera &camera,
               const std::array<float, 11> &sprite);

// The sprites, beams and lights of a frame's clouds and shots, for the ground renderer.
GroundFx battleEffects(const OABattleFrame &frame, const GroundCamera &camera);
} // namespace OpenApoc
