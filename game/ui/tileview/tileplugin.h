#pragma once

#include "game/ui/tileview/cityinput.h"
#include "library/sp.h"
#include "library/strings.h"
#include "library/vec.h"
#include <array>
#include <map>
#include <string>
#include <tuple>

namespace OpenApoc
{
class CityCamera;
class Image;
class Renderer;
class RGBImage;
class TileObject;
class Palette;

class TilePlugin
{
	void *library = nullptr, *instance = nullptr;
	const OATileRendererV1 *api = nullptr;
	const OATileRendererV2 *api2 = nullptr;
	CityInput input;
	uint64_t revision = 0;
	Vec2<int> position{};
	struct Sprite
	{
		sp<RGBImage> image;
		Vec2<int> offset{};
	};
	std::array<Sprite, 11> layers;
	std::map<std::tuple<int, std::string, int, std::string>, Sprite> sprites;
	bool bakeLayers(const OATileImage &frame);
	// Classic pictures converted for a scene, valid for one state of the palette.
	std::map<sp<Image>, std::pair<uint64_t, sp<RGBImage>>> pictures;
	std::vector<uint8_t> picturePalette;
	uint64_t lastPicture = 0;
	OASprite picture(const sp<Image> &image, Vec2<float> offset, const Palette &palette);
	// Ground vehicles turn on the spot between two updates. Ease only what is shown.
	struct Heading
	{
		float shown;
		uint64_t ticks;
	};
	std::map<UString, Heading> headings;

  public:
	struct SceneCount
	{
		int vehicles = 0, models = 0, sprites = 0;
	};
	static up<TilePlugin> load();
	~TilePlugin();
	bool city(const GameState &state, Vec2<int> size, Vec2<int> origin, const Palette &palette);
	void drawLayer(Renderer &r, int z) const;
	bool drawObject(Renderer &r, const TileObject &object, Vec2<float> pos);
	bool hasScene() const { return api2 != nullptr; }
	// Draw the live city through this camera, or return false and draw nothing.
	bool scene(Renderer &r, const GameState &state, Vec2<int> size, const CityCamera &camera,
	           const Palette &palette, SceneCount &count);
};
} // namespace OpenApoc
