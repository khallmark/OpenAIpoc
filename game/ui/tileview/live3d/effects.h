#pragma once

#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/groundfx.h"
#include <array>
#include <functional>
#include <glm/vec3.hpp>
#include <vector>

namespace OpenApoc
{
struct GroundCamera;

// Unconfined sprites, such as contact shadows.
void addSprite(std::vector<float> &to, const GroundCamera &camera,
               const std::array<float, 11> &sprite);

glm::vec3 releasedPosition(const OABattleFrame &frame, const OARelease &release, glm::vec3 point,
                           float distance);

// The named mesh of a hit, drawn alongside the actors.
const char *impactShape(int kind);

// Clouds and lights precede the actors. Shots use their posed muzzles.
// Return how far along the first stretch the exhaust lies, as a fraction.
using DrawMissile = std::function<float(const char *, glm::vec3, glm::vec3)>;
void battleShots(const OABattleFrame &frame, const GroundCamera &camera, GroundFx &fx,
                 const DrawMissile &draw = {});
enum class EffectCost
{
	Full,
	LessSmoke,
	Low
};
GroundFx battleEffects(const OABattleFrame &frame, const GroundCamera &camera,
                       EffectCost cost = EffectCost::Full);
} // namespace OpenApoc
