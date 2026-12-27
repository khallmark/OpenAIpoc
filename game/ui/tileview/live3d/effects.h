#pragma once

#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/groundfx.h"
#include <array>
#include <functional>
#include <glm/mat4x4.hpp>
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
float impactScale(const OACloud &hit);

// Clouds and lights precede the actors. Shots use their posed muzzles.
// Defer drawing until the entire posed model fits in discovered space.
struct Missile
{
	glm::mat4 place;
	std::array<glm::vec3, 2> bounds;
	std::function<void()> draw;
};
using PrepareMissile = std::function<Missile(const char *, glm::vec3, glm::vec3)>;
void battleShots(const OABattleFrame &frame, const GroundCamera &camera, GroundFx &fx,
                 const PrepareMissile &prepare = {});
enum class EffectCost
{
	Full,
	LessSmoke,
	Low
};
GroundFx battleEffects(const OABattleFrame &frame, const GroundCamera &camera,
                       EffectCost cost = EffectCost::Full,
                       const std::function<bool(const OACloud &)> &hasImpact = {});
} // namespace OpenApoc
