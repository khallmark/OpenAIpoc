#pragma once

#include "game/ui/tileview/tileplugin.h"
#include "game/ui/tileview/tileview.h"
#include "library/sp.h"
#include "library/vec.h"
#include <optional>

namespace OpenApoc
{

class Image;
class GameState;
class Vehicle;

class CityTileView : public TileView
{
  private:
	std::vector<std::vector<sp<Image>>> selectionBrackets;
	sp<Image> alertImage;
	sp<Image> cargoImage;
	sp<Image> targetTacticalThisLevel;
	sp<Image> selectionImageFriendlySmall;
	sp<Image> selectionImageFriendlyLarge;
	sp<Image> selectionImageHostileSmall;
	sp<Image> selectionImageHostileLarge;

	int selectionFrameTicksAccumulated = 0;
	int portalImageTicksAccumulated = 0;

  public:
	// Vehicles drawn in the last frame, for the harness's "drawn" query.
	int vehiclesDrawnLastFrame = 0;
	TilePlugin::SceneCount sceneCount;

  protected:
	sp<Palette> day_palette;
	sp<Palette> twilight_palette;
	sp<Palette> night_palette;

	int colorForward = 1;
	int colorCurrent = 0;

	std::vector<sp<Palette>> mod_day_palette;
	std::vector<sp<Palette>> mod_twilight_palette;
	std::vector<sp<Palette>> mod_night_palette;
	std::vector<sp<Palette>> mod_interpolated_palette;
	// Ingame minute when interpolated palette was calculated
	std::vector<int> interpolated_palette_minute;

  protected:
	static const int COUNTER_MAX = 50;
	int counter = 0;

  public:
	CityTileView(TileMap &map, Vec3<int> isoTileSize, Vec2<int> stratTileSize,
	             TileViewMode initialMode, Vec3<float> screenCenterTile, GameState &gameState);
	~CityTileView() override;

	bool film();
	void eventOccurred(Event *e) override;
	void render() override;
	void update() override;

	bool DEBUG_SHOW_VEHICLE_PATH = false;
	bool DEBUG_SHOW_ROAD_PATHFINDING = false;
	bool DEBUG_SHOW_ALIEN_CREW = false;
	bool DEBUG_SHOW_ROADS = false;
	bool DEBUG_SHOW_TUBES = false;
	int DEBUG_WALK_MODE_DISPLAY = 0;
	bool DEBUG_SHOW_HILLS = false;
	bool DEBUG_STRICT_TILE_FILTER = false;
	int DEBUG_CONNECTION_FILTER = -1;
	int DEBUG_ISOLATED_LAYER = -1;
	bool DEBUG_FORCE_ALIEN_DIMENSION = false;
	bool DEBUG_SHOW_VEHICLE_TARGETS = false;

  protected:
	// What Follow Vehicle keeps in the middle, or nothing.
	sp<Vehicle> followed;
	// The same also on pause or when it waits, and the view may move away. Nothing may hide it in
	// the 3D view.
	sp<Vehicle> subject;
	// The place that this point of the screen shows outside the city or on a ruin, if nothing of
	// the city that `seen` found there is in front or shows through.
	std::optional<Vec3<float>> landAt(Vec2<float> screen, const Collision &seen) const;

  private:
	// Input for the 3D view, applied when the next frame is drawn.
	bool want3d = true;
	bool dynamicLight = true;
	int weather = OA_CLEAR;
	Vec2<int> orbitKeys{};
	bool resetOrbit = false;
	double zoomBy = 1;
	Vec2<int> zoomAt{};
	std::chrono::steady_clock::time_point lastOrbit{};
	bool sceneKey(int key, bool down);
	void applyOrbit();
	GameState &state;
	sp<Image> selectedTileImageBack;
	sp<Image> selectedTileImageFront;
	Vec2<int> selectedTileImageOffset;
	Colour alienDetectionColour;
};
} // namespace OpenApoc
