#include "game/ui/tileview/live3d/battle.h"
#include "battlestamps.h"
#include "game/ui/tileview/citylight.h"
#ifdef LIVE3D_METAL
#include "game/ui/tileview/explorergl.h"
#endif
#include "game/ui/tileview/live3d/effects.h"
#include <SDL_filesystem.h>
#include <SDL_stdinc.h>
#include <algorithm>
#include <cctype>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#ifdef __APPLE__
#include "framework/os/file_picker.h"
#endif

namespace OpenApoc
{
namespace
{
constexpr double SQRT2 = 1.4142135623730951;

int tilesetNumber(const std::string &packed, const std::string &requested)
{
	if (packed.size() < 2 || packed.find_first_not_of("0123456789") < 2 ||
	    !std::equal(packed.begin(), packed.end(), requested.begin(), requested.end(),
	                [](unsigned char a, unsigned char b)
	                { return std::toupper(a) == std::toupper(b); }))
		return -1;
	return (packed[0] - '0') * 10 + packed[1] - '0';
}

// The tilesets hold art from the CD, so a download comes without them. Its player prepares them
// with tools/downloads/prepare_battles.py, which can't write into every installed game.
std::string tilesetPacks(const std::string &beside, const std::string &tileset)
{
	if (std::ifstream(beside + tileset + ".bin"))
		return beside;
#if defined(__APPLE__) && TARGET_OS_IPHONE
	// TestFlight players can copy their own prepared tilesets through Files.
	const auto docs = iosDocumentsPath();
	if (!docs.empty())
	{
		const auto packs = docs + "/live3d-battle/";
		if (std::ifstream(packs + tileset + ".bin") && std::ifstream(packs + "props.dat"))
			return packs;
	}
#endif
	auto *folder = SDL_GetPrefPath("OpenApoc", "OpenApoc");
	const auto own = folder ? folder + std::string("live3d-battle/") : beside;
	SDL_free(folder);
#ifdef __APPLE__
	const auto generated = own + "generated/";
	if (std::ifstream(generated + tileset + ".bin") && std::ifstream(generated + "props.dat"))
		return generated;
#endif
	return own;
}
} // namespace

BattleScene::BattleScene(const std::string &directory) : directory(directory) {}

bool BattleScene::draw(OABattleFrame &frame, OATileImage &image)
{
	const Vec2<int> size{frame.width, frame.height};
	if (failed || !frame.tileset || size.x <= 0 || size.y <= 0 || frame.partCount <= 0)
		return false;
	if (!tiles)
	{
		const auto packs = tilesetPacks(directory + "/battle/", frame.tileset);
		tiles = mkup<BattleTiles>(packs + frame.tileset + ".bin", packs + "props.dat");
		const int set = tilesetNumber(tiles->map.tileset, frame.tileset);
		if (set < 0 || size_t(set) >= std::size(TILESET_STAMPS))
			throw std::runtime_error("Wrong battle tileset " + tiles->map.tileset);
		people = mkup<People>(directory + "/battle/models.dat");
		debris = mkup<Debris>(directory + "/battle/debris.dat");
		// Without models the classic view shows more than an empty map would.
		if (people->empty())
			throw std::runtime_error("no battle models");
		gpu = mkup<GroundGL>();
		// A tileset's name starts with its number.
		outdated = people->stamp != PEOPLE_STAMP || tiles->stamp != TILESET_STAMPS[set];
	}
	else if (tilesetNumber(tiles->map.tileset, frame.tileset) < 0)
		return false;
	frame.outdated = outdated;
	static const bool timed = std::getenv("LIVE3D_TIMES");
	using Clock = std::chrono::steady_clock;
	const auto start = Clock::now();
	const bool changed = tiles->map.revision != frame.revision;
	if (changed)
		tiles->place(frame);
	const auto placed = Clock::now();
	tiles->move(frame);
	debris->update(frame, *tiles);

	GroundCamera camera{};
	camera.yaw = frame.yaw * M_PI / 180;
	camera.pitch = frame.pitch * M_PI / 180;
	camera.zoom = frame.scale / SQRT2;
	camera.level = std::clamp(frame.level, 1, frame.size[2]);
	camera.solo = frame.solo;
	camera.walls = frame.walls;
	camera.lit = true;
	camera.milliseconds = frame.seconds * 1000;
	// Dawn and dusk come when they do in the City. In steps, since each one draws the still
	// scenery again.
	constexpr float steps = 64;
	camera.night =
	    std::round(CityLight::at(std::fmod(frame.seconds / 3600, 24), false).night * steps) / steps;
	// The ground scene turns about the middle of the map.
	const double a = std::cos(camera.yaw), b = std::sin(camera.yaw);
	const double u = (frame.center[0] - frame.size[0] * 12) * SQRT2,
	             v = (frame.center[1] - frame.size[1] * 12) * SQRT2,
	             h = (frame.center[2] - frame.size[2] * 10) * 2.30940108;
	camera.pan = Vec2<double>{
	    -camera.zoom * (u * b - v * a),
	    -camera.zoom * ((u * a + v * b) * std::sin(camera.pitch) - h * std::cos(camera.pitch))};
	const auto *low = std::getenv("LIVE3D_LOW_FX");
	const auto cost = low && *low == '2'   ? EffectCost::Low
	                  : low && *low == '1' ? EffectCost::LessSmoke
	                                       : EffectCost::Full;
	auto fx = battleEffects(frame, camera, cost,
	                        [&](const OACloud &hit) { return people->impact(hit, camera, false); });
	camera.effects = &fx;
	bool drawn = false;
	const std::function<void(const GroundStage &)> actors = [&](const GroundStage &stage)
	{
		drawn = people->draw(frame, camera, size, stage, fx);
		debris->draw(frame, camera, size, stage, fx);
	};
	camera.actors = &actors;
	const std::function<void(const GroundStage &)> riders = [&](const GroundStage &stage)
	{ drawn = people->draw(frame, camera, size, stage, fx, true) && drawn; };
	if (People::twice(frame))
		camera.riders = &riders;
	size_t count = size_t(size.x) * size.y;
#ifdef LIVE3D_METAL
	if (ExplorerGL::sharing())
		count = 0;
#endif
	pixels.resize(count);
	if (!gpu->render(tiles->map, camera, size, count ? pixels.data() : nullptr) || !drawn)
	{
		// Coats are released after upload. Reload them and every context-owned handle.
		people.reset();
		tiles.reset();
		gpu.reset();
		failed = !retry.again();
		return false;
	}
	retry.success();
	// The context and tiles belong to this scene. A new scene reads the pack again.
	if (!tiles->map.coat.empty())
		tiles->map.releaseCoats();
	if (timed && changed)
	{
		using Milliseconds = std::chrono::duration<double, std::milli>;
		std::cerr << "Live 3D battle: revision " << frame.revision << ", "
		          << tiles->map.instances.size() << " parts placed in "
		          << Milliseconds(placed - start).count() << " ms, frame "
		          << Milliseconds(Clock::now() - start).count() << " ms\n";
	}
	for (auto &pixel : pixels)
		pixel.a = 255;
	image = {count ? reinterpret_cast<const uint8_t *>(pixels.data()) : nullptr,
	         size.x,
	         size.y,
	         0,
	         0,
	         0};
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
extern "C" OA_EXPORT const OABattleRendererV4 *openapoc_battle_renderer_v4()
{
	static const OABattleRendererV4 api{
	    sizeof(OABattleFrame), sizeof(OABattleUnit), create,        destroy, scene,
	    sizeof(OABlast),       sizeof(OACloud),      sizeof(OAShot)};
	return &api;
}
