#pragma once

#include "framework/logger.h"
#include "framework/stage.h"
#include "game/state/tilemap/tilemap.h"
#include "game/ui/tileview/mapscene.h"
#include "library/colour.h"
#include "library/sp.h"
#include "library/vec.h"
#include <chrono>
#include <functional>
#include <map>
#include <optional>
#include <utility>

#define STRAT_TILE_X 8
#define STRAT_TILE_Y 8

namespace OpenApoc
{

class TileMap;
class Image;
class Palette;
class MapRenderer;

class TileView : public Stage, public TileTransform
{
  protected:
	// The view owns the previous sample. Weak keys never keep removed units on the map.
	std::map<wp<TileObject>, Vec3<float>, std::owner_less<>> previousCenters;
	void rememberCenter(const sp<TileObject> &object);
	Vec3<float> drawCenter(const sp<TileObject> &object) const;

	// Interface ticks per animation frame at 60 UI updates/s.
	static const int SELECTION_FRAME_ANIMATION_DELAY = 60 / 5;
	static const int PORTAL_FRAME_ANIMATION_DELAY = 60 / 15;
	// How many pixels from edge trigger scroll
	static const int MOUSE_SCROLL_MARGIN = 1;

  protected:
	TileMap &map;
	Vec3<int> isoTileSize;
	Vec2<int> stratTileSize;
	TileViewMode viewMode;

	bool scrollUpKB = false;
	bool scrollDownKB = false;
	bool scrollLeftKB = false;
	bool scrollRightKB = false;

	bool scrollUpM = false;
	bool scrollDownM = false;
	bool scrollLeftM = false;
	bool scrollRightM = false;

	bool autoScroll = false;
	std::chrono::steady_clock::time_point lastScrollTime{};
	Vec2<float> scrollVelocity{0, 0};
	void resetScrolling();

	Vec2<int> dpySize;

	Colour strategyViewBoxColour;
	float strategyViewBoxThickness;

	Vec3<int> selectedTilePosition;

	bool debugHotkeyMode = false;

	// The player's own map module, or null. While its image is on screen its camera answers
	// for every position below. Otherwise the Classic transforms do.
	up<MapRenderer> mapRenderer;
	MapScene mapScene;
	std::optional<Vec2<float>> pointer;
	// Draws the map on the bound surface. False leaves it to the Classic loops.
	// `fill` adds the scene, and only runs when a module will see it.
	bool drawMap(Renderer &r, uint64_t ticks, int floorFrom, int floorTo,
	             const std::function<void(OAMapFrame &)> &fill);
	void hideMap();
	bool mapShown() const;
	// The module may still take over this view, so Classic must not rest on a cached picture.
	bool mapWanted() const;
	bool offerInput(const Event &e);
	// The picture moved under a pointer that stands still.
	virtual void updateHover() {}
	std::optional<Vec2<float>> projectMap(Vec3<float> c) const;
	// Where the pointer meets this height, and what it passes on the way down from `top`.
	std::optional<Vec3<float>> pointerTile(Vec2<float> screen, float z) const;
	std::optional<std::pair<Vec3<float>, Vec3<float>>> pointerRay(Vec2<float> screen,
	                                                              float top) const;
	void drawTileBox(Renderer &r, Vec3<int> tile, Colour colour) const;

  public:
	int maxZDraw;
	Vec3<float> centerPos;
	// The picture that a map module should show instead of the player's own.
	std::optional<OAShot> mapShot;

	sp<Palette> pal;
	bool debugVisible = false;

	TileView(TileMap &map, Vec3<int> isoTileSize, Vec2<int> stratTileSize,
	         TileViewMode initialMode);
	~TileView() override;

	Vec2<int> getScreenOffset() const;
	virtual void setScreenCenterTile(Vec2<float> center);
	virtual void setScreenCenterTile(Vec3<float> center);
	virtual void setScreenCenterTile(Vec2<int> center)
	{
		this->setScreenCenterTile(Vec2<float>{center.x, center.y});
	}
	virtual void setScreenCenterTile(Vec3<int> center)
	{

		this->setScreenCenterTile(Vec3<float>{center.x, center.y, center.z});
	}

	Vec3<int> getSelectedTilePosition();
	virtual void setSelectedTilePosition(Vec3<int> newPosition);

	template <typename T> Vec2<T> tileToScreenCoords(Vec3<T> c, TileViewMode v) const
	{
		switch (v)
		{
			case TileViewMode::Isometric:
			{
				T x = (c.x * isoTileSize.x / 2) - (c.y * isoTileSize.x / 2);
				T y = (c.x * isoTileSize.y / 2) + (c.y * isoTileSize.y / 2) - (c.z * isoTileSize.z);
				return Vec2<T>{x, y};
			}
			case TileViewMode::Strategy:
			{
				return Vec2<T>{c.x * stratTileSize.x, c.y * stratTileSize.y};
			}
		}
		LogError("Invalid view mode");
		return {0, 0};
	}
	template <typename T> Vec2<T> tileToScreenCoords(Vec3<T> c) const
	{
		return this->tileToScreenCoords(c, this->viewMode);
	}

	Vec2<float> tileToScreenCoords(Vec3<float> coords) const override
	{
		return this->tileToScreenCoords(coords, this->viewMode);
	}

	template <typename T> Vec2<T> tileToOffsetScreenCoords(Vec3<T> c, TileViewMode v) const
	{
		return this->tileToScreenCoords(c, v) + Vec2<T>{this->getScreenOffset()};
	}
	template <typename T> Vec2<T> tileToOffsetScreenCoords(Vec3<T> c) const
	{
		if (const auto shown = this->projectMap(Vec3<float>{c}))
			return Vec2<T>{*shown};
		return this->tileToScreenCoords(c, this->viewMode) + Vec2<T>{this->getScreenOffset()};
	}

	template <typename T> Vec3<T> screenToTileCoords(Vec2<T> screenPos, T z, TileViewMode v) const
	{
		switch (v)
		{
			case TileViewMode::Isometric:
			{
				screenPos.y += (z * isoTileSize.z);
				T y =
				    ((screenPos.y / (isoTileSize.y / 2)) - (screenPos.x / (isoTileSize.x / 2))) / 2;
				T x =
				    ((screenPos.y / (isoTileSize.y / 2)) + (screenPos.x / (isoTileSize.x / 2))) / 2;
				return Vec3<T>{x, y, z};
			}
			case TileViewMode::Strategy:
			{
				return Vec3<T>{screenPos.x / stratTileSize.x, screenPos.y / stratTileSize.y, z};
			}
		}
		LogError("Invalid view mode");
		return {0, 0, z};
	}
	template <typename T> Vec3<T> screenToTileCoords(Vec2<T> screenPos, T z) const
	{
		return this->screenToTileCoords(screenPos, z, this->viewMode);
	}

	Vec3<float> screenToTileCoords(Vec2<float> screenPos, float z) const override
	{
		return this->screenToTileCoords(screenPos, z, this->viewMode);
	}

	template <typename T>
	Vec3<T> offsetScreenToTileCoords(Vec2<T> screenPos, T z, TileViewMode v) const
	{
		return this->screenToTileCoords(screenPos - Vec2<T>{this->getScreenOffset()}, z, v);
	}
	template <typename T> Vec3<T> offsetScreenToTileCoords(Vec2<T> screenPos, T z) const
	{
		return this->screenToTileCoords(screenPos - Vec2<T>{this->getScreenOffset()}, z,
		                                this->viewMode);
	}

	// Stage control
	void begin() override;
	void pause() override;
	void resume() override;
	void finish() override;
	void eventOccurred(Event *e) override;
	bool isTransition() override;

	virtual void setViewMode(TileViewMode newMode);
	virtual TileViewMode getViewMode() const;

	void applyScrolling();
	void renderStrategyOverlay(Renderer &r);
};
}; // namespace OpenApoc
