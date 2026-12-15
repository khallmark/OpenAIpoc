#pragma once

#include "framework/stage.h"
#include "game/ui/tileview/citymesh.h"
#include <chrono>

namespace OpenApoc
{
class City;
class Palette;
class RGBImage;

class CityExplorer : public Stage
{
	CityMesh mesh;
	CityCamera camera;
	sp<Palette> day, twilight;
	sp<RGBImage> frame, hint;
	Vec2<int> dragStart{};
	std::chrono::steady_clock::time_point settle;
	bool original = false, dusk = false;
	void zoom(double factor, Vec2<double> cursor);

  public:
	CityExplorer(const City &city, sp<Palette> day, sp<Palette> twilight);
	void begin() override;
	void pause() override {}
	void resume() override {}
	void finish() override {}
	void eventOccurred(Event *event) override;
	void update() override {}
	void render() override;
	bool isTransition() override { return false; }
};
} // namespace OpenApoc
