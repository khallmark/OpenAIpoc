#include "game/ui/tileview/live3d/effects.h"
#include "game/ui/tileview/burning.h"
#include "game/ui/tileview/groundgl.h"
#include "game/ui/tileview/shotvisibility.h"
#include <algorithm>
#include <cmath>
#include <glm/gtc/type_ptr.hpp>

namespace OpenApoc
{
namespace
{
// Shapes of the ground viewer's sprites, see ground/effects.js.
enum Shape
{
	Glow,
	Fire,
	Smoke,
	Star,
	Orb,
	Spot = 6,
	Ball = 9,
	Flame = 13
};

// The styles of its beams: one that runs from a round head to a point, and an even line.
constexpr float POINTED = 0, EVEN = 1;

// How wide the flames of a fireball's tile are for its size, how much each tile that burns
// over another dims it, and how much of a cloud of smoke or gas shows.
constexpr float FIREBALL_REACH = 1.15f, FIREBALL_DIM = .5f, SMOKE = .34f;

void append(std::vector<float> &to, const float *from, int count)
{
	to.insert(to.end(), from, from + count);
}

} // namespace

void addSprite(std::vector<float> &to, const GroundCamera &camera,
               const std::array<float, 11> &sprite)
{
	// How far the walls that face the camera are, then how far they and the ceiling run.
	constexpr float FAR = 1e6f;
	to.insert(to.end(), sprite.begin(), sprite.end());
	to.insert(to.end(),
	          {std::cos(camera.yaw) > 0 ? FAR : -FAR, std::sin(camera.yaw) > 0 ? FAR : -FAR, FAR,
	           -FAR, FAR, -FAR, FAR, -FAR, FAR, -FAR, FAR});
}

GroundFx battleEffects(const OABattleFrame &frame, const GroundCamera &camera)
{
	GroundFx fx;
	std::vector<float> added;
	auto shown = [&](float z)
	{ return z < camera.level * 20 && (!camera.solo || z >= (camera.level - 1) * 20); };
	auto sprite = [&](const float *at, float up, float size, const float *color, float alpha,
	                  Shape shape, float seed)
	{
		if (alpha <= 0)
			return;
		const bool add = shape != Smoke;
		auto &to = add ? added : fx.sprites;
		addSprite(to, camera,
		          {at[0], at[1], at[2] + up, size, color[0], color[1], color[2], alpha,
		           float(shape), std::fmod(seed, 97.f), float(add)});
	};
	// How many other tiles of a fireball burn over each one, each counted by how far it reaches
	// in. Only tiles near each other along x are compared, so a great blast stays cheap, and
	// smoke and fire cost nothing here.
	std::vector<float> crowd(frame.cloudCount, 0);
	std::vector<int> fiery;
	float widest = 0;
	for (int i = 0; i < frame.cloudCount; i++)
	{
		const auto &c = frame.clouds[i];
		if (c.kind != OA_FIREBALL || !(c.radius > 0) || !shown(c.position[2]))
			continue;
		fiery.push_back(i);
		widest = std::max(widest, c.radius);
	}
	std::sort(fiery.begin(), fiery.end(), [&](int a, int b)
	          { return frame.clouds[a].position[0] < frame.clouds[b].position[0]; });
	for (size_t m = 0; m < fiery.size(); m++)
		for (size_t n = m + 1; n < fiery.size(); n++)
		{
			const int i = fiery[m], j = fiery[n];
			const auto &a = frame.clouds[i], &b = frame.clouds[j];
			if (b.position[0] - a.position[0] >= FIREBALL_REACH * 2 * widest)
				break;
			const float reach = FIREBALL_REACH * (a.radius + b.radius),
			            near = 1 - std::hypot(a.position[0] - b.position[0],
			                                  a.position[1] - b.position[1],
			                                  a.position[2] - b.position[2]) /
			                           reach;
			if (!(near > 0))
				continue;
			crowd[i] += near * (1 - b.age);
			crowd[j] += near * (1 - a.age);
		}
	for (int i = 0; i < frame.cloudCount; i++)
	{
		const auto &c = frame.clouds[i];
		if (!shown(c.position[2]))
			continue;
		// A cloud fills its tile, so spread a few puffs that drift with the game's clock.
		const float t = float(std::fmod(frame.seconds, 600.));
		if (c.kind == OA_IMPACT)
		{
			// Like a blast, the picture itself supplies the brightness until the last instant.
			if (c.radius > 0)
				sprite(c.position, 0, c.radius, c.color, c.alpha * std::min(1.f, (1 - c.age) * 8),
				       Star, c.seed);
			continue;
		}
		if (c.kind == OA_BLAST || c.kind == OA_FIREBALL)
		{
			if (!(c.radius > 0))
				continue;
			// The burst of burst() in ground/battle.js, placed by the age the game gives it.
			auto part = [&](int n, int salt)
			{
				const float v =
				    std::sin(n * 12.9898f + salt * 78.233f + c.seed * 37.7f) * 43758.547f;
				return v - std::floor(v);
			};
			const float k = c.age, r = c.radius; // the size is that of the classic frame
			// The tiles of a fireball are drawn as one fire: flames wide enough to meet those
			// of the next tile, and dimmer the more of them lie over each other, or the middle
			// adds up to plain white. A hit that stands alone keeps its own colour.
			//
			// The classic frames carry their own fading: an impact stays bright and wide for
			// most of its life, then darkens and shrinks. The game sends the colour, the
			// brightness and the size of the frame of the moment, so nothing is taken off here
			// but a moment at the end, or the last flame would pop. The shader fades a flame
			// out over the outer third of its square, hence a square as wide as the picture.
			const bool fireball = c.kind == OA_FIREBALL;
			const float dim = 1 / (1 + FIREBALL_DIM * crowd[i]),
			            reach = fireball ? FIREBALL_REACH : 1, spread = fireball ? .75f : .6f,
			            left = std::min(1.f, (1 - k) * 8);
			for (int n = 0; n < 9; n++)
			{
				const bool soot = n < 3;
				const float turn = part(n, 1) * 6.2832f,
				            out = r * (soot ? .3f : spread) * part(n, 2);
				const float at[3]{c.position[0] + std::cos(turn) * out,
				                  c.position[1] + std::sin(turn) * out, c.position[2]};
				const float up = r * .35f * part(n, 3) + (soot ? r * k * .4f : 0);
				if (soot)
				{
					const float dark[3]{.24f, .22f, .21f};
					sprite(at, up, r * (.5f + .5f * k), dark, .75f * std::min(1.f, k * 4) * (1 - k),
					       Smoke, c.seed * 90 + n);
					continue;
				}
				// Blue goes first and red last, which leaves a crowded flame yellow, not grey.
				const float fade[3]{.35f, 1, 2};
				float color[3];
				for (int i = 0; i < 3; i++)
					color[i] = c.color[i] * std::pow(dim, fade[i]);
				sprite(at, up, r * reach, color, .8f * c.alpha * left, Fire, c.seed * 90 + n);
			}
			continue;
		}
		if (c.kind == OA_SHIELD)
		{
			if (!(c.radius > 0))
				continue;
			// Arcs around the unit: the ball of ground/effects.js, bright at its rim.
			const float left = std::min(1.f, (1 - c.age) * 8);
			sprite(c.position, 0, c.radius * 1.3f, c.color, c.alpha * left, Ball, c.seed * 90);
			sprite(c.position, 0, c.radius, c.color, .3f * c.alpha * left, Glow, c.seed * 90);
			continue;
		}
		if (c.kind == OA_FIRE)
		{
			const float surge = Burning::draft(frame.seconds, c.seed), heat = 1 - c.age;
			const float coal[]{1, .28f, .035f}, ember[]{1, .3f, .06f};
			for (int n = 0; n < 5; n++)
			{
				const auto f = Burning::tongue(frame.seconds, c.seed, n, c.radius, surge);
				float at[]{c.position[0] + f.x, c.position[1] + f.y, c.position[2]};
				const float k = f.spark, u = f.smoke, spin = f.gas + k * 8;
				sprite(at, 0, f.size * 1.12f * (.25f + .75f * heat), c.color, c.alpha, Flame,
				       f.gas);
				sprite(at, 1, c.radius * .38f, coal, (.3f + .1f * c.age) * surge, Glow, 0);
				// Cracked coals show through as the flames sink.
				sprite(at, .5f, c.radius * .5f, ember,
				       c.age * (.95f + .25f * float(std::sin(frame.seconds * 3 + n * 5))), Spot,
				       1 + n + c.seed * 90);
				const float swirl[]{at[0] + 6 * k * std::cos(spin), at[1] + 6 * k * std::sin(spin),
				                    at[2]};
				const float spark[]{1, .95f - .84f * k, .4f * (1 - k)};
				sprite(swirl, c.radius * .4f + 22 * k, 1.65f - 1.2f * k, spark,
				       4 * k * (1 - k) * heat, Orb, 0);
				if (n < 3)
				{
					// Flames light the young smoke from below.
					const float lit = surge * heat * std::max(0.f, 1 - u * 2.5f);
					const float soot[]{.2f + .91f * lit, .19f + .24f * lit, .21f};
					at[0] += u * 5;
					sprite(at, c.radius * (.45f + u), c.radius * (.45f + .65f * u), soot,
					       (1.4f + c.age) * u * (1 - u), Smoke, std::floor(f.gas));
				}
			}
			continue;
		}
		const int puffs = 3;
		for (int n = 0; n < puffs; n++)
		{
			const float turn = c.seed * 6.28f + n * 2.1f + t * .15f, out = c.radius * .35f;
			const float at[3]{c.position[0] + std::cos(turn) * out,
			                  c.position[1] + std::sin(turn) * out, c.position[2]};
			// About as thick as the classic view's dots, and no thicker: whoever stands in it
			// must stay in sight.
			sprite(at, 6 + n * 3.f, c.radius * 1.2f, c.color, c.alpha * SMOKE, Smoke,
			       c.seed * 90 + n);
		}
	}
	for (int i = 0; i < std::min(8, frame.lightCount); i++)
	{
		const auto &light = frame.lights[i];
		append(fx.lights, light.position, 3);
		fx.lights.push_back(light.radius);
		append(fx.tints, light.color, 3);
		fx.tints.push_back(1);
		append(fx.tails, light.tail, 3);
	}
	fx.sprites.insert(fx.sprites.end(), added.begin(), added.end());
	return fx;
}

glm::vec3 releasedPosition(const OABattleFrame &frame, const OARelease &release, glm::vec3 point,
                           float distance)
{
	const float *tip = release.tipKnown ? release.tip : nullptr;
	if (!tip && release.firer > 0 && release.firer <= frame.unitCount)
	{
		const auto &unit = frame.units[release.firer - 1];
		if (unit.hasMuzzle)
			tip = unit.muzzle;
	}
	if (!tip)
		return point;
	const auto origin = glm::make_vec3(release.launch);
	return point + (glm::make_vec3(tip) - origin) *
	                   std::max(0.f, 1 - glm::distance(point, origin) / distance);
}

// Run once after actors, before the ground renderer consumes the overlay. Each muzzle is
// now in the exact pose used for this frame, including the support hand and uneven footing.
void battleShots(const OABattleFrame &frame, const GroundCamera &camera, GroundFx &fx)
{
	// One storey above the view too, see battleplugin.cpp.
	auto shown = [&](float z)
	{ return z < (camera.level + 1) * 20 && (!camera.solo || z >= (camera.level - 1) * 20); };
	const glm::vec3 tile{24, 24, 20};
	auto seen = [&](glm::vec3 p)
	{
		if (!shown(p.z * tile.z))
			return false;
		if (!frame.discovered)
			return true;
		const glm::ivec3 cell(glm::floor(p));
		const auto size = frame.size;
		return cell.x >= 0 && cell.y >= 0 && cell.z >= 0 && cell.x < size[0] && cell.y < size[1] &&
		       cell.z < size[2] &&
		       frame.discovered[(size_t(cell.z) * size[1] + cell.y) * size[0] + cell.x];
	};
	bool clipped = false;
	for (int i = 0; i < frame.shotCount; i++)
	{
		const auto &s = frame.shots[i];
		if (s.width > 0)
			clipped = false;
		if (clipped || !shown(s.to[2]))
			continue;
		auto sprite = [&](glm::vec3 p, float size, float alpha, Shape shape)
		{
			addSprite(fx.sprites, camera,
			          {p.x, p.y, p.z, size, s.color[0], s.color[1], s.color[2], alpha, float(shape),
			           float(i), 1});
		};
		// The round leaves once. Only its flash should follow the recoiling gun.
		const auto head = releasedPosition(frame, s.release, glm::make_vec3(s.to), 48);
		auto tail = releasedPosition(frame, s.release, glm::make_vec3(s.from), 48);
		if (s.width > 0 && s.seconds < .07f && s.release.firer > 0 &&
		    s.release.firer <= frame.unitCount)
		{
			const auto &unit = frame.units[s.release.firer - 1];
			if (unit.hasMuzzle && seen(glm::make_vec3(unit.muzzle) / tile))
				sprite(glm::make_vec3(unit.muzzle), s.tracer ? 10 : 16, 1 - s.seconds / .07f, Star);
		}
		if (!seen(head / tile))
		{
			clipped = true;
			continue;
		}
		if (s.tracer > 0)
		{
			const float length = glm::distance(head, tail);
			if (length > s.tracer)
				tail = head + (tail - head) * (s.tracer / length);
			sprite(head, s.width * 1.5f, 1, Orb);
		}
		else if (s.width > 0)
			sprite(head, s.width * 3, .8f, Glow);
		if (head == tail)
			continue;
		if ((s.release.firer || s.release.tipKnown) && !clearShot(head / tile, tail / tile, seen))
		{
			clipped = true;
			continue;
		}
		const bool leads = i + 1 < frame.shotCount && frame.shots[i + 1].width < 0;
		// The tracer shader tapers away from its first endpoint.
		append(fx.beams, glm::value_ptr(head), 3);
		fx.beams.push_back(std::abs(s.width));
		append(fx.beams, glm::value_ptr(tail), 3);
		fx.beams.push_back(leads ? EVEN : POINTED);
		append(fx.beams, s.color, 3);
		fx.beams.push_back(1);
	}
}
} // namespace OpenApoc
