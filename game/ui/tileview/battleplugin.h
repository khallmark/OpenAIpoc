#pragma once

#include "game/state/rules/battle/battlemapparttype.h"
#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/live3d/retry.h"
#include "game/ui/tileview/metalframe.h"
#include "library/sp.h"
#include "library/strings.h"
#include "library/vec.h"
#include <map>
#include <memory>
#include <unordered_map>
#include <vector>

namespace OpenApoc
{
class Battle;
class BattleUnit;
class CityCamera;
class GameState;
class Doodad;
class Image;
class Palette;
class Renderer;

// The live 3D battle of the trusted module the player chose, see battlerenderer.h. Collects what
// the current player may see and nothing else. Reads the game and never changes it.
class BattlePlugin
{
  public:
	struct Look
	{
		int bottom, top; // the floors shown, from bottom up to but not including top
		bool walls;
		bool reveal; // the cheat that shows the whole map
	};
	struct Count
	{
		// `shots` counts projectiles, however many stretches of colour each one came as.
		int parts = 0, moving = 0, units = 0, items = 0, models = 0, clouds = 0, shots = 0,
		    lights = 0;
		bool outdated = false; // the packs were baked from other models than the module's
	};

	// Null when there is no such module.
	static up<BattlePlugin> load();
	// The same for a renderer that is already in memory, such as a test's. Null when it does
	// not fit this version of battlerenderer.h.
	static up<BattlePlugin> with(const OABattleRendererV4 *api, const UString &directory);
	~BattlePlugin();
	// Draw the battle through this camera, or return false and draw nothing.
	bool scene(Renderer &r, GameState &state, Vec2<int> size, const CityCamera &camera,
	           const Look &look, const Palette &palette, Count &count);
	Vec3<float> unitCenter(const BattleUnit &unit, Vec3<float> fallback) const
	{
		const auto found = centers.find(&unit);
		return found == centers.end() ? fallback : found->second;
	}
	// The classic view's rule for units, shared by the picture, the overlays and the mouse.
	static bool shows(const Battle &battle, const BattleUnit &unit, bool reveal);

  private:
	void *library = nullptr, *instance = nullptr;
	const OABattleRendererV4 *api = nullptr;
	decltype(&openapoc_metal_frame_v1) setMetalFrame = nullptr;

	struct Part
	{
		int set, kind, number;
	};
	std::unordered_map<const BattleMapPartType *, Part> types;
	std::vector<UString> tilesets;
	const Part &identify(const BattleMapPartType &type, const UString &id);

	std::unordered_map<const BattleUnit *, Vec3<float>> centers;
	std::vector<OABattlePart> parts;
	uint64_t partsRevision = 0;
	bool failed = false;
	SceneRetry retry;
	struct Burst
	{
		wp<Doodad> centre;
		OABlast blast;
		double start;
	};
	std::vector<Burst> bursts;
	uint64_t nextBlast = 1;
	double lastFrame = -1;
	UString viewer;
	bool revealed = false;
	struct Scorch
	{
		Vec3<int> tile;
		float radius;
		bool centre;
	};
	std::vector<Scorch> scorches;

	// What a picture's opaque pixels look like together.
	struct Hue
	{
		Vec3<float> color{1, 1, 1}; // the strongest of the three is 1
		float light = 1;            // how bright they are, 0 to 1
		float radius = 0;           // of a disc with as many pixels
	};
	std::map<sp<Image>, Hue> hues;
	Hue hue(const sp<Image> &image, const Palette &palette);
};
} // namespace OpenApoc
