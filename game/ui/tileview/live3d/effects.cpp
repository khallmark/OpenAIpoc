#include "game/ui/tileview/live3d/effects.h"
#include "game/ui/tileview/blastparticles.h"
#include "game/ui/tileview/burning.h"
#include "game/ui/tileview/groundgl.h"
#include "game/ui/tileview/shotvisibility.h"
#include <algorithm>
#include <cmath>
#include <glm/gtc/matrix_inverse.hpp>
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
	Ring,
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

// Each part closes the low side of its tile. Stop particle centres short of that
// plane, and give the same bounds to the sprite shader for the far edge of a puff.
struct Rooms
{
	const OABattleFrame &frame;
	glm::ivec3 size;
	std::vector<uint8_t> sides;
	// X, Y and Z meet the left wall, right wall and ground respectively.
	static int mask(int axis) { return 1 << ((axis + 1) % 3); }
	int index(glm::ivec3 p) const { return (p.z * size.y + p.y) * size.x + p.x; }
	bool inside(glm::ivec3 p) const
	{
		return p.x >= 0 && p.y >= 0 && p.z >= 0 && p.x < size.x && p.y < size.y && p.z < size.z;
	}
	explicit Rooms(const OABattleFrame &frame) : frame(frame), size(glm::make_vec3(frame.size))
	{
		if (!frame.cloudCount && !frame.blastCount)
			return;
		sides.resize(size_t(size.x) * size.y * size.z);
		for (int i = 0; i < frame.partCount; i++)
		{
			const auto &p = frame.parts[i];
			const glm::ivec3 cell{p.x, p.y, p.z};
			if (p.kind <= OA_RIGHT_WALL && inside(cell))
				sides[index(cell)] |= 1 << p.kind;
		}
	}
	// An offset wall or an unknown corner can cross a diagonal between the six
	// room planes. Walk that path just as for a displaced tracer.
	bool clear(Blast::V from, Blast::V to) const
	{
		const Blast::V tile{24, 24, 20};
		glm::ivec3 last(glm::floor(from / tile));
		if (!inside(last))
			return !frame.discovered;
		auto cross = [&](glm::ivec3 next)
		{
			if (!inside(next))
				return !frame.discovered;
			if (frame.discovered && !frame.discovered[index(next)])
				return false;
			for (int axis = 0; axis < 3; axis++)
			{
				const auto edge = next[axis] > last[axis] ? next : last;
				if (next[axis] != last[axis] && (sides[index(edge)] & mask(axis)))
					return false;
			}
			last = next;
			return true;
		};
		return clearShot(from / tile, to / tile, cross);
	}
	Blast::Room at(const float *origin) const
	{
		Blast::Room room;
		room.from = glm::make_vec3(origin);
		const Blast::V tile{24, 24, 20};
		const glm::ivec3 home(glm::floor(room.from / tile));
		if (!inside(home))
			return room;
		for (int axis = 0; axis < 3; axis++)
			for (int step : {-1, 1})
			{
				auto cell = home;
				while (true)
				{
					auto next = cell;
					next[axis] += step;
					auto edge = step > 0 ? next : cell;
					if ((inside(edge) && (sides[index(edge)] & mask(axis))) ||
					    (frame.discovered && (!inside(next) || !frame.discovered[index(next)])))
					{
						room.stop[step > 0][axis] = edge[axis] * tile[axis] - step * 2;
						break;
					}
					if (!inside(next))
						break;
					cell = next;
				}
			}
		return room;
	}
};
} // namespace

void addSprite(std::vector<float> &to, const GroundCamera &camera,
               const std::array<float, 11> &sprite)
{
	static const Blast::Room open;
	to.insert(to.end(), sprite.begin(), sprite.end());
	open.append(to, {sprite[0], sprite[1], sprite[2]}, camera.yaw);
}

const char *impactShape(int kind)
{
	switch (kind)
	{
		case OA_STUN:
			return "arc";
		case OA_ENZYME:
			return "drops";
		case OA_DEVASTATOR:
			return "shield";
		default:
			return nullptr;
	}
}

float impactScale(const OACloud &hit)
{
	// The equal-area radius still sizes the light. It collapses a sparse outline, so
	// fit these meshes to the peak painted bounds of TACDATA/PTANG at sqrt(2) px/unit.
	if (hit.kind == OA_STUN)
		return 10; // 170-180: 2.19 x 1.84 units -> 31 x 26 pixels
	if (hit.kind == OA_ENZYME)
		return 9;             // 186-191: 1.71 x 1.78 units -> 22 x 23 pixels
	return hit.radius * .55f; // Devastator core
}

GroundFx battleEffects(const OABattleFrame &frame, const GroundCamera &camera, EffectCost cost,
                       const std::function<bool(const OACloud &)> &hasImpact)
{
	GroundFx fx;
	std::vector<float> added;
	auto shown = [&](float z)
	{ return z < camera.level * 20 && (!camera.solo || z >= (camera.level - 1) * 20); };
	const Rooms rooms(frame);
	Blast::Room room;
	const bool sparse = cost != EffectCost::Full;
	bool rolling = false;
	int smoke = 0;
	auto sprite = [&](const float *at, float up, float size, const float *color, float alpha,
	                  Shape shape, float seed, bool behind = false)
	{
		if (alpha <= 0)
			return;
		const bool add = shape != Smoke;
		auto &to = behind ? fx.hitGlows : add ? added : fx.sprites;
		if (!add && sparse && !rolling && smoke++ % 3)
			return;
		const auto point = room.hold({at[0], at[1], at[2] + up});
		if (!rooms.clear(room.from, point))
			return;
		to.insert(to.end(),
		          {float(point.x), float(point.y), float(point.z), size, color[0], color[1],
		           color[2], alpha, float(shape), std::fmod(seed, 97.f), float(add)});
		room.append(to, point, camera.yaw);
	};
	using Blast::V;
	std::vector<Blast::Particle> particles;
	for (int i = 0; i < frame.blastCount; i++)
	{
		const auto &b = frame.blasts[i];
		if (!shown(b.position[2]) || b.look == OA_GAS || !(b.radius > 0))
			continue;
		room = rooms.at(b.position);
		rolling = true;
		const bool dim = b.look == OA_DIMENSION;
		Blast::Random rng{uint32_t(b.id)};
		particles.clear();
		Blast::emit(particles, rng, V(glm::make_vec3(b.position)), 0, b.radius, dim,
		            V(glm::make_vec3(b.color)), dim ? V{.85, .6, 1} : V{1, .95, .8},
		            dim ? V{.7, .3, 1} : V{1, .55, .18}, dim ? .8 : 1,
		            (dim ? .6 : 1) / (sparse ? 3 : 1));
		auto dot = [&](V at, double size, V color, double alpha, Blast::Shape shape, double seed,
		               bool, const Blast::Room *)
		{
			const glm::vec3 p(at), c(color);
			sprite(glm::value_ptr(p), 0, size, glm::value_ptr(c), alpha, Shape(shape), seed);
		};
		auto spark = [&](glm::vec3 a, glm::vec3 z, float width, glm::vec3 c, float alpha, int)
		{
			// A spark stops on contact. Its tail must not stick through either.
			if (room.hold(a) != V(a) || !rooms.clear(room.from, a))
				return;
			z = room.hold(z);
			if (!rooms.clear(a, z))
				return;
			fx.beams.insert(fx.beams.end(),
			                {a.x, a.y, a.z, width, z.x, z.y, z.z, POINTED, c.x, c.y, c.z, alpha});
		};
		for (const auto &p : particles)
			Blast::sample(p, b.seconds, nullptr, [&](V at) { return shown(at.z); }, dot, spark);
	}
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
		rolling = false;
		room = rooms.at(c.position);
		smoke = 0;
		// A cloud fills its tile, so spread a few puffs that drift with the game's clock.
		const float t = float(std::fmod(frame.seconds, 600.));
		const bool shaped = impactShape(c.kind);
		if (shaped && hasImpact && hasImpact(c))
		{
			// A widening shock front around the Devastator's dense core.
			if (c.kind == OA_DEVASTATOR && c.radius > 0)
				sprite(c.position, 0, c.radius * (1 + c.age), c.color, c.alpha * (1 - c.age), Ring,
				       c.seed);
			else if (c.kind == OA_STUN || c.kind == OA_ENZYME)
				sprite(c.position, 0, impactScale(c) * 1.35f, c.color,
				       .55f * c.alpha * std::min(1.f, (1 - c.age) * 8), Glow, c.seed, true);
			continue;
		}
		if (c.kind == OA_DUST)
		{
			const float dust[]{.55f, .49f, .42f};
			for (int n = 0; n < 3; n++)
				sprite(c.position, n * 3 + c.age * 5, c.radius * (.75f + c.age), dust,
				       .6f * (1 - c.age), Smoke, c.seed * 90 + n);
			continue;
		}
		if (c.kind == OA_IMPACT || shaped)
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
	// Ground's second burn value is heat. Leave only soot, with no added light.
	for (int i = 0; i < frame.scorchCount; i++)
	{
		const auto &mark = frame.scorches[i];
		if (!shown(mark.position[2]))
			continue;
		append(fx.scorch, mark.position, 3);
		fx.scorch.push_back(mark.radius);
		fx.burn.insert(fx.burn.end(), {.85f, 0.f});
	}
	for (int i = 0; i < std::min(cost == EffectCost::Low ? 4 : 8, frame.lightCount); i++)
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
void battleShots(const OABattleFrame &frame, const GroundCamera &camera, GroundFx &fx,
                 const PrepareMissile &prepare)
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
	// Enclose the rotated nose, exhaust and fins in map space, then check every tile they touch.
	auto fits = [&](const Missile &m)
	{
		glm::vec3 low(m.place[3]), high(low);
		for (int axis = 0; axis < 3; axis++)
		{
			const auto a = glm::vec3(m.place[axis]) * m.bounds[0][axis];
			const auto b = glm::vec3(m.place[axis]) * m.bounds[1][axis];
			low += glm::min(a, b);
			high += glm::max(a, b);
		}
		const glm::ivec3 first(glm::floor(low / tile)), last(glm::floor(high / tile));
		for (int z = first.z; z <= last.z; z++)
			for (int y = first.y; y <= last.y; y++)
				for (int x = first.x; x <= last.x; x++)
					if (!seen(glm::vec3(x, y, z)))
						return false;
		return true;
	};
	glm::mat4 local{};
	std::array<glm::vec3, 2> bounds{};
	bool inside = false;
	bool clipped = false;
	for (int i = 0; i < frame.shotCount; i++)
	{
		const auto &s = frame.shots[i];
		if (s.width > 0)
		{
			clipped = false;
			inside = false;
		}
		if (clipped || !shown(s.to[2]))
			continue;
		auto sprite = [&](glm::vec3 p, float size, float alpha, Shape shape)
		{
			addSprite(fx.sprites, camera,
			          {p.x, p.y, p.z, size, s.color[0], s.color[1], s.color[2], alpha, float(shape),
			           float(i), 1});
		};
		// The round leaves once. Only its flash should follow the recoiling gun.
		// At close range the muzzle correction must end at the aim point too.
		const float reach = s.aimDistance > 0 ? std::min(48.f, s.aimDistance) : 48.f;
		const auto head = releasedPosition(frame, s.release, glm::make_vec3(s.to), reach);
		auto tail = releasedPosition(frame, s.release, glm::make_vec3(s.from), reach);
		if (s.width > 0 && s.seconds < .07f && s.release.firer > 0 &&
		    s.release.firer <= frame.unitCount)
		{
			const auto &unit = frame.units[s.release.firer - 1];
			if (unit.hand == OA_FIRING && unit.hasMuzzle &&
			    seen(glm::make_vec3(unit.muzzle) / tile))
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
		else if (s.width > 0 && (!s.missile || head == tail))
			sprite(head, s.width * 3, .8f, Glow);
		if (head == tail)
			continue;
		if ((s.release.firer || s.release.tipKnown) && !clearShot(head / tile, tail / tile, seen))
		{
			clipped = true;
			continue;
		}
		// Aim along the visible, displaced stretch. A clipped trail never supplies a heading.
		auto start = head;
		if (s.missile && s.width > 0)
		{
			if (prepare)
			{
				const auto m = prepare(s.missile, head, head - tail);
				if (m.draw && fits(m))
				{
					m.draw();
					// The nose points along local Y. The rear can span several colours.
					local = glm::affineInverse(m.place);
					bounds = m.bounds;
					inside = true;
					start = head + glm::vec3(m.place[1]) * bounds[0].y;
				}
			}
			sprite(start, s.width * 3, .8f, Glow);
		}
		if (inside)
		{
			// Clip along this stretch. A turn can leave through a side before the exhaust.
			const glm::vec3 a(local * glm::vec4(head, 1)), b(local * glm::vec4(tail, 1));
			float exit = 1;
			for (int axis = 0; axis < 3; axis++)
			{
				if (a[axis] < bounds[0][axis] || a[axis] > bounds[1][axis])
				{
					exit = 0;
					break;
				}
				if (b[axis] < bounds[0][axis] || b[axis] > bounds[1][axis])
				{
					const float edge = bounds[b[axis] > a[axis]][axis];
					exit = std::min(exit, (edge - a[axis]) / (b[axis] - a[axis]));
				}
			}
			if (exit == 1)
				continue;
			start = head + (tail - head) * exit;
			inside = false;
		}
		const bool leads = i + 1 < frame.shotCount && frame.shots[i + 1].width < 0;
		// The tracer shader tapers away from its first endpoint.
		append(fx.beams, glm::value_ptr(start), 3);
		fx.beams.push_back(std::abs(s.width));
		append(fx.beams, glm::value_ptr(tail), 3);
		fx.beams.push_back(leads ? EVEN : POINTED);
		append(fx.beams, s.color, 3);
		fx.beams.push_back(1);
	}
}
} // namespace OpenApoc
