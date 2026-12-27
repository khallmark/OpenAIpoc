#pragma once
#include "library/vec.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
#include <vector>

namespace OpenApoc::Blast
{
using V = Vec3<double>;
using V2 = Vec2<double>;
constexpr double pi = 3.141592653589793;
enum class Shape
{
	Glow,
	Fire,
	Smoke,
	Star,
	Orb,
	Ring,
	Spot,
	Flame = 13, // the shader's own numbers
	Spark
};
// Match the unsigned 32-bit operations of the viewer's Mulberry32 stream.
struct Random
{
	uint32_t seed;
	double operator()()
	{
		uint32_t t = seed += 0x6d2b79f5u;
		t = (t ^ (t >> 15)) * (t | 1u);
		t ^= t + (t ^ (t >> 7)) * (t | 61u);
		return (t ^ (t >> 14)) / 4294967296.;
	}
	V jitter(double width)
	{
		return {((*this)() - .5) * width, ((*this)() - .5) * width, ((*this)() - .5) * width};
	}
};
inline double hash(uint32_t a, uint32_t b) { return Random{a * 2654435761u ^ (b + 1) * 40503u}(); }
struct Particle
{
	double start, life;
	V at, velocity;
	double gravity, drag, size, endSize;
	V color;
	double alpha;
	Shape shape;
	int room = -1;
	double thin = 2; // how fast smoke clears
	V hot{-1};       // the fire inside new smoke
};
// The solid sides round a blast, infinite where open, and how far each one
// runs along the next two axes.
constexpr double unbounded = std::numeric_limits<double>::infinity();
struct Room
{
	using Runs = std::array<V2, 2>;
	V from;
	std::array<V, 2> stop{V{-unbounded}, V{unbounded}};
	std::array<std::array<Runs, 3>, 2> runs;
	Room()
	{
		for (auto &side : runs)
			side.fill({V2{-unbounded, unbounded}, V2{-unbounded, unbounded}});
	}
	void append(std::vector<float> &buffer, V at, double yaw) const
	{
		// The sides that face the camera. Open sides hide nothing.
		const bool facing[] = {cos(yaw) > 0, sin(yaw) > 0, true};
		auto limit = [&](double v, bool high)
		{
			buffer.push_back(std::isfinite(v) ? v : high ? 1e6 : -1e6);
		};
		for (int axis = 0; axis < 3; axis++)
		{
			// A wall that the effect has gone round hides nothing either.
			bool high = facing[axis];
			double stop = this->stop[high][axis];
			limit((at[axis] - stop) * (high ? 1 : -1) > 2 ? unbounded : stop, high);
		}
		// Walls run along one level axis, a ceiling along both.
		for (auto [axis, j] : {std::pair{0, 0}, {1, 1}, {2, 0}, {2, 1}})
		{
			V2 run = this->runs[facing[axis]][axis][j];
			limit(run.x, false);
			limit(run.y, true);
		}
	}
	// Where something that left the middle of the room for `to` comes to rest.
	V hold(V to) const
	{
		V at = to;
		for (int axis = 0; axis < 3; axis++)
		{
			bool high = to[axis] > from[axis];
			double limit = stop[high][axis];
			if (!((high ? to[axis] - limit : limit - to[axis]) > 0))
				continue;
			double k = (limit - from[axis]) / (to[axis] - from[axis]);
			bool met = true;
			for (int j = 0; j < 2; j++)
			{
				int next = (axis + 1 + j) % 3;
				double p = from[next] + (to[next] - from[next]) * k;
				met = met && p >= runs[high][axis][j].x && p <= runs[high][axis][j].y;
			}
			if (met)
				at[axis] = limit;
		}
		return at;
	}
};

// Only the preview shares this stream with scripted damage. Keep its draw order intact.
inline void emit(std::vector<Particle> &particles, Random &rng, V p, double t, double r, bool dim,
                 V c, V core, V burn, double brisk, double fume)
{
	bool big = r > 40;
	auto origin = [&](double scale)
	{
		V at = p + rng.jitter(r) * scale;
		at.z = std::max(at.z, floor(p.z / 20) * 20 + 2);
		return at;
	};
	particles.push_back({t, big ? .14 : .1, p, V{0}, 0, 0, r * .5, r, core, .7, Shape::Glow});
	particles.push_back({t,
	                     big ? .5 : .32,
	                     {p.x, p.y, floor(p.z / 20) * 20 + 3.2},
	                     V{0},
	                     0,
	                     0,
	                     r * .2,
	                     r * 2.1,
	                     c,
	                     .9,
	                     Shape::Ring});
	for (int i = 0; i < (big ? 26 : 12); i++)
		particles.push_back({t + rng() * .06,
		                     (.5 + rng() * .5) * brisk,
		                     origin(.35),
		                     {(rng() - .5) * r * 4, (rng() - .5) * r * 4, rng() * r * 2.2},
		                     -40,
		                     3.2,
		                     r * .25,
		                     r * .75,
		                     burn,
		                     .8,
		                     Shape::Fire});
	for (int i = 0, count = big ? 22 : 9; i < count; i++)
	{
		// Draw every puff from the numbers that decide damage, even if it is not kept.
		Particle puff{t + .12 + rng() * .25,
		              2.4 + rng() * 2.6,
		              origin(.5),
		              {(rng() - .5) * r * 1.2, (rng() - .5) * r * 1.2, 8 + rng() * r * .5},
		              -10,
		              1.4,
		              r * .25,
		              r * .9,
		              (dim ? V{.3, .2, .4} : V{.31, .29, .28}) * (.5 + hash(i, 7)),
		              .8,
		              Shape::Smoke,
		              -1,
		              1.6,
		              burn};
		if (i < count * fume)
			particles.push_back(puff);
	}
	for (int i = 0; i < (big ? 46 : 20); i++)
		particles.push_back({t,
		                     .5 + rng() * .8,
		                     p,
		                     {(rng() - .5) * 520, (rng() - .5) * 520, rng() * 360},
		                     420,
		                     0,
		                     2,
		                     .8,
		                     {1, .8, .45},
		                     1,
		                     Shape::Spark});
	if (dim)
		for (int i = 0; i < 30; i++)
		{
			double a = i / 30. * pi * 2, d = r * 1.4;
			particles.push_back({t - .5,
			                     .5,
			                     p + V{cos(a) * d, sin(a) * d, (rng() - .5) * 20},
			                     {-cos(a) * d * 2, -sin(a) * d * 2, 0},
			                     0,
			                     0,
			                     3,
			                     6,
			                     {.8, .5, 1},
			                     1,
			                     Shape::Glow});
		}
}

template <typename Visible, typename Sprite, typename Beam>
void sample(const Particle &p, double t, const Room *room, Visible visible, Sprite sprite,
            Beam beam)
{
	double age = t - p.start;
	if (age < 0 || age > p.life)
		return;
	double k = age / p.life, travel = p.drag ? (1 - exp(-p.drag * age)) / p.drag : age;
	V at = p.at + p.velocity * travel;
	at.z -= .5 * p.gravity * age * age;
	if (room)
		at = room->hold(at);
	// Smoke that began on a floor in view may rise above the cut.
	if (!visible(p.shape == Shape::Smoke ? p.at : at))
		return;
	double fade = p.shape == Shape::Smoke ? std::min(1., age * 4) * pow(1 - k, p.thin) : 1 - k;
	if (p.shape == Shape::Spark)
	{
		V velocity = p.velocity * exp(-p.drag * age);
		velocity.z -= p.gravity * age;
		beam(at, at - velocity * .02, p.size * (.55 - .35 * k), p.color, fade, 0);
	}
	else
	{
		V color = p.color;
		if (p.shape == Shape::Fire)
		{
			V hot{1, .95, .7};
			color = (hot + (color - hot) * std::min(1., k * 8)) * (1 - k * .6);
		}
		else if (p.hot.x >= 0)
			color = p.hot * .6 + (color - p.hot * .6) * std::min(1., age * 1.4);
		sprite(at, p.size + (p.endSize - p.size) * sqrt(k), color, p.alpha * fade, p.shape,
		       p.start * 13.7 + p.at.x, false, room);
	}
}
} // namespace OpenApoc::Blast
