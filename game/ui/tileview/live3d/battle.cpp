#include "game/ui/tileview/live3d/battle.h"
#include "game/ui/tileview/explorergl.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <iostream>

namespace OpenApoc
{
namespace
{
constexpr double SQRT2 = 1.4142135623730951;

// Shapes of the ground viewer's sprites, see ground/effects.js.
enum Shape
{
	Glow,
	Fire,
	Smoke,
	Flame = 13
};

void append(std::vector<float> &to, const float *from, int count)
{
	to.insert(to.end(), from, from + count);
}

GroundFx effects(const OABattleFrame &frame, const GroundCamera &camera)
{
	GroundFx fx;
	std::vector<float> added;
	auto shown = [&](float z)
	{ return z < camera.level * 20 && (!camera.solo || z >= (camera.level - 1) * 20); };
	auto sprite = [&](const float *at, float up, float size, const float *color, float alpha,
	                  Shape shape, float seed)
	{
		const bool add = shape != Smoke;
		auto &to = add ? added : fx.sprites;
		addSprite(to, camera,
		          {at[0], at[1], at[2] + up, size, color[0], color[1], color[2], alpha,
		           float(shape), std::fmod(seed, 97.f), float(add)});
	};
	for (int i = 0; i < frame.cloudCount; i++)
	{
		const auto &c = frame.clouds[i];
		if (!shown(c.position[2]))
			continue;
		// A cloud fills its tile, so spread a few puffs that drift with the game's clock.
		const float t = float(std::fmod(frame.seconds, 600.));
		if (c.kind == OA_BLAST)
		{
			// The burst of burst() in ground/battle.js, placed by the age the game gives it.
			auto part = [&](int n, int salt)
			{
				const float v =
				    std::sin(n * 12.9898f + salt * 78.233f + c.seed * 37.7f) * 43758.547f;
				return v - std::floor(v);
			};
			const float k = c.age, r = c.radius; // the size is that of the classic frame
			for (int n = 0; n < 9; n++)
			{
				const bool soot = n < 3;
				const float turn = part(n, 1) * 6.2832f, out = r * (soot ? .3f : .6f) * part(n, 2);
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
				const float hot[3]{1, .95f, .7f}, cooled = std::min(1.f, k * 8);
				float color[3];
				for (int i = 0; i < 3; i++)
					color[i] = (hot[i] + (c.color[i] - hot[i]) * cooled) * (1 - k * .6f);
				sprite(at, up, r * .7f, color, .8f * c.alpha * (1 - k), Fire, c.seed * 90 + n);
			}
			continue;
		}
		const int puffs = 3;
		for (int n = 0; n < puffs; n++)
		{
			const float turn = c.seed * 6.28f + n * 2.1f + (c.kind == OA_SMOKE ? t * .15f : 0),
			            out = c.radius * .35f;
			const float at[3]{c.position[0] + std::cos(turn) * out,
			                  c.position[1] + std::sin(turn) * out, c.position[2]};
			if (c.kind == OA_SMOKE)
				// As thin as the classic view's dots: whoever stands in it must stay in sight.
				sprite(at, 6 + n * 3.f, c.radius, c.color, c.alpha * .3f, Smoke, c.seed * 90 + n);
			else
				// The part of the seed after the point is the flame's own clock.
				sprite(at, 0, c.radius * (n ? .7f : 1), c.color, .95f * c.alpha, Flame,
				       std::floor(c.seed * 90) + n + std::fmod(t * (.8f + n * .15f) * .055f, 1.f));
		}
	}
	for (int i = 0; i < frame.shotCount; i++)
	{
		const auto &s = frame.shots[i];
		if (!shown(s.to[2]))
			continue;
		append(fx.beams, s.from, 3);
		fx.beams.push_back(s.width);
		append(fx.beams, s.to, 3);
		fx.beams.push_back(0);
		append(fx.beams, s.color, 3);
		fx.beams.push_back(1);
		sprite(s.to, 0, s.width * 3, s.color, .8f, Glow, float(i));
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
} // namespace

BattleScene::BattleScene(const std::string &directory) : directory(directory) {}

bool BattleScene::draw(OABattleFrame &frame, OATileImage &image)
{
	const Vec2<int> size{frame.width, frame.height};
	if (failed || size.x <= 0 || size.y <= 0 || frame.partCount <= 0)
		return false;
	if (!tiles)
	{
		tiles = mkup<BattleTiles>(directory + "/battle/" + frame.tileset + ".bin",
		                          directory + "/battle/props.dat");
		people = mkup<People>(directory + "/battle/models.dat");
		// Without models the classic view shows more than an empty map would.
		if (people->empty())
			throw std::runtime_error("no battle models");
		gpu = mkup<GroundGL>();
	}
	static const bool timed = std::getenv("LIVE3D_TIMES");
	using Clock = std::chrono::steady_clock;
	const auto start = Clock::now();
	const bool changed = tiles->map.revision != frame.revision;
	if (changed)
		tiles->place(frame);
	const auto placed = Clock::now();
	tiles->move(frame);

	GroundCamera camera{};
	camera.yaw = frame.yaw * M_PI / 180;
	camera.pitch = frame.pitch * M_PI / 180;
	camera.zoom = frame.scale / SQRT2;
	camera.level = std::clamp(frame.level, 1, frame.size[2]);
	camera.solo = frame.solo;
	camera.walls = frame.walls;
	camera.lit = true;
	camera.milliseconds = frame.seconds * 1000;
	// The ground scene turns about the middle of the map.
	const double a = std::cos(camera.yaw), b = std::sin(camera.yaw);
	const double u = (frame.center[0] - frame.size[0] * 12) * SQRT2,
	             v = (frame.center[1] - frame.size[1] * 12) * SQRT2,
	             h = (frame.center[2] - frame.size[2] * 10) * 2.30940108;
	camera.pan = Vec2<double>{
	    -camera.zoom * (u * b - v * a),
	    -camera.zoom * ((u * a + v * b) * std::sin(camera.pitch) - h * std::cos(camera.pitch))};
	auto fx = effects(frame, camera);
	camera.effects = &fx;
	bool drawn = false;
	const std::function<void(const GroundStage &)> actors = [&](const GroundStage &stage)
	{
		if (std::getenv("OA_STAGE"))
		{
			glClearColor(0, 0, 0, 0);
			glClear(GL_COLOR_BUFFER_BIT);
		}
		drawn = people->draw(frame, camera, size, stage, fx);
	};
	camera.actors = &actors;
	const std::function<void(const GroundStage &)> riders = [&](const GroundStage &stage)
	{ drawn = people->draw(frame, camera, size, stage, fx, true) && drawn; };
	if (std::any_of(frame.units, frame.units + frame.unitCount,
	                [](const OABattleUnit &u) { return u.lift; }))
		camera.riders = &riders;
	pixels.resize(size_t(size.x) * size.y);
	if (!gpu->render(tiles->map, camera, size, pixels.data()) || !drawn)
		throw std::runtime_error("GLES3 pass unavailable");
	if (timed && changed)
	{
		using Milliseconds = std::chrono::duration<double, std::milli>;
		std::cerr << "Live 3D battle: revision " << frame.revision << ", "
		          << tiles->map.instances.size() << " parts placed in "
		          << Milliseconds(placed - start).count() << " ms, frame "
		          << Milliseconds(Clock::now() - start).count() << " ms\n";
	}
	if (std::getenv("OA_STAGE"))
	{
		// Film copy: a turntable stands before a soft backdrop, lit from behind the figure.
		static std::vector<float> back;
		static Vec2<int> made{0, 0};
		const float *tint = nullptr;
		static const float tints[4][3]{{.32f, .5f, .75f}, {.75f, .3f, .22f}, {.35f, .7f, .42f}, {.6f, .38f, .78f}};
		tint = tints[std::atoi(std::getenv("OA_STAGE")) & 3];
		if (made != size)
		{
			made = size;
			back.resize(size_t(size.x) * size.y);
			for (int y = 0; y < size.y; y++)
				for (int x = 0; x < size.x; x++)
				{
					const float u = (x - size.x * .5f) / size.y, v = (y - size.y * .46f) / size.y;
					const float glow = std::exp(-(u * u * 1.6f + v * v * 3.2f) * 3.5f);
					// A line of light on the floor, fading towards the viewer.
					const float w = (y - size.y * .86f) / size.y;
					const float floor = std::exp(-(u * u * 2 + w * w * 220)) * .35f;
					// Noise finer than a step of the screen hides the bands.
					const float grain = std::fmod(std::sin(x * 12.9898f + y * 78.233f) * 43758.5453f, 1.f);
					back[size_t(y) * size.x + x] = 9 + 105 * glow + 120 * floor + grain * 1.6f;
				}
		}
		if (std::getenv("OA_DEBUG"))
			std::cerr << "stage alpha " << int(pixels[0].a) << ' ' << back[size.x * (size.y / 2) + size.x / 2] << std::endl;
		for (size_t i = 0; i < pixels.size(); i++)
		{
			auto &p = pixels[i];
			const float rest = 1 - p.a / 255.f;
			if (rest > 0)
			{
				p.r = uint8_t(std::min(255.f, p.r + back[i] * tint[0] * rest));
				p.g = uint8_t(std::min(255.f, p.g + back[i] * tint[1] * rest));
				p.b = uint8_t(std::min(255.f, p.b + back[i] * tint[2] * rest));
			}
			p.a = 255;
		}
	}
	else
	for (auto &pixel : pixels)
		pixel.a = 255;
	image = {reinterpret_cast<const uint8_t *>(pixels.data()), size.x, size.y, 0, 0, 0};
	return true;
}
} // namespace OpenApoc

namespace
{
using OpenApoc::BattleScene;

void *create(const char *directory)
{
	try
	{
		return new BattleScene(directory);
	}
	catch (...)
	{
		return nullptr;
	}
}
void destroy(void *instance) { delete static_cast<BattleScene *>(instance); }
int scene(void *instance, OABattleFrame *frame, OATileImage *image)
{
	auto &battle = *static_cast<BattleScene *>(instance);
	try
	{
		return battle.draw(*frame, *image);
	}
	catch (const std::exception &e)
	{
		std::cerr << "Live 3D battle: " << e.what() << ", using the classic view\n";
		battle.failed = true;
		return 0;
	}
}
} // namespace

#ifdef _WIN32
#define OA_EXPORT __declspec(dllexport)
#else
#define OA_EXPORT __attribute__((visibility("default")))
#endif
extern "C" OA_EXPORT const OABattleRendererV1 *openapoc_battle_renderer_v1()
{
	static const OABattleRendererV1 api{sizeof(OABattleFrame), sizeof(OABattleUnit), create,
	                                    destroy, scene};
	return &api;
}
