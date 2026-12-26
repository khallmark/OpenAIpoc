#pragma once

#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/groundfx.h"
#include <array>
#include <glm/vec3.hpp>
#include <vector>

namespace OpenApoc
{
struct GroundCamera;

// Add a sprite of ground/effects.js: its place, tint and kind. The ground viewer also cuts its
// blasts at the walls of their room. The game has already decided where these go, so the room
// is open on every side.
void addSprite(std::vector<float> &to, const GroundCamera &camera,
               const std::array<float, 11> &sprite);

glm::vec3 releasedPosition(const OABattleFrame &frame, const OARelease &release, glm::vec3 point,
                           float distance);

// Clouds and lights precede the actors. Shots use their posed muzzles.
void battleShots(const OABattleFrame &frame, const GroundCamera &camera, GroundFx &fx);
GroundFx battleEffects(const OABattleFrame &frame, const GroundCamera &camera);
} // namespace OpenApoc
