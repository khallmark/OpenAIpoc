#pragma once

#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/tileplugin.h"
#include "library/sp.h"
#include "library/vec.h"
#include <set>
#include <vector>

namespace OpenApoc
{
class Battle;
class BattleUnit;
class GameState;
class Image;
class Palette;
class Renderer;
class RGBImage;

// The battle of the trusted module the player chose, see battlerenderer.h. Collects what
// the current player may see and nothing else. Reads the game and never changes it.
class BattlePlugin
{
  public:
	struct Look
	{
		int bottom, top; // the floors shown, from bottom up to but not including top
		bool reveal;
	};

	// Null when there is no such module.
	static up<BattlePlugin> load();
	~BattlePlugin();
	bool wallsShown = true;
	SceneView view() const { return {instance, api->view}; }
	// Draw the scene, or return false and draw nothing.
	bool scene(Renderer &r, GameState &state, Vec2<int> size, Vec3<float> center, const Look &look,
	           const Palette &palette);
	// The classic view's rule for units, shared by the picture, the overlays and the mouse.
	static bool shows(const Battle &battle, const BattleUnit &unit, bool reveal);

  private:
	void *library = nullptr, *instance = nullptr;
	const OABattleRendererV3 *api = nullptr;

	// Keep IDs stable across destruction and door type changes between frames.
	std::set<UString> partTypes;
	std::vector<OABattlePart> parts;
	uint64_t partsRevision = 0;
	sp<RGBImage> image;

	ScenePictures sprites;
};
} // namespace OpenApoc
