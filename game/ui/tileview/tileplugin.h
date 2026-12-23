#pragma once

#include "game/ui/tileview/cityinput.h"
#include "game/ui/tileview/sceneview.h"
#include "library/sp.h"
#include "library/strings.h"
#include "library/vec.h"
#include <map>

namespace OpenApoc
{
class Image;
class Renderer;
class RGBImage;
class Palette;

class ScenePictures
{
  public:
	// Classic pictures converted for a scene, valid for one state of the palette.
	std::map<sp<Image>, std::pair<uint64_t, sp<RGBImage>>> pictures;
	std::vector<uint8_t> picturePalette;
	uint64_t lastPicture = 0;
	OASprite picture(const sp<Image> &image, Vec2<float> offset, const Palette &palette);
};
class TilePlugin
{
	void *library = nullptr, *instance = nullptr;
	const OATileRendererV4 *api = nullptr;
	CityInput input;
	uint64_t revision = 0;
	sp<RGBImage> sceneImage;
	ScenePictures sprites;

  public:
	SceneView view() const { return {instance, api->view}; }
	struct SceneLook
	{
		const Palette &day, &dusk;
	};
	// Open the trusted module the player chose and set path to its mod folder, or return null.
	// The caller unloads it.
	static void *open(UString &path);
	static up<TilePlugin> load();
	~TilePlugin();
	// Draw the scene, or return false and draw nothing.
	bool scene(Renderer &r, const GameState &state, Vec2<int> size, Vec3<float> center,
	           const Palette &palette, const SceneLook &look);
};
} // namespace OpenApoc
