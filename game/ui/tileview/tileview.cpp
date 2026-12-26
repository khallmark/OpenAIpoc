#include "game/ui/tileview/tileview.h"
#include "framework/configfile.h"
#include "framework/event.h"
#include "framework/framefilter.h"
#include "framework/framework.h"
#include "framework/keycodes.h"
#include "framework/options.h"
#include "framework/renderer.h"
#include "framework/sound.h"
#include "game/state/battle/battle.h"
#include "game/state/gametime.h"
#include "game/ui/tileview/maprenderer.h"
#include <algorithm>
#include <cmath>
#include <glm/glm.hpp>

namespace OpenApoc
{
namespace
{
ConfigOptionString mapRendererPath("Game", "MapRenderer",
                                   "Absolute path of a trusted native map renderer");
}

TileView::TileView(TileMap &map, Vec3<int> isoTileSize, Vec2<int> stratTileSize,
                   TileViewMode initialMode)
    : Stage(), map(map), isoTileSize(isoTileSize), stratTileSize(stratTileSize),
      viewMode(initialMode), dpySize(fw().displayGetWidth(), fw().displayGetHeight()),
      strategyViewBoxColour(212, 176, 172, 255), strategyViewBoxThickness(2.0f),
      selectedTilePosition(0, 0, 0), maxZDraw(map.size.z), centerPos(0, 0, 0)
{
	LogInfo("dpySize: {0}", dpySize);
	mapRenderer = MapRenderer::load(mapRendererPath.get());
}

TileView::~TileView() = default;

void TileView::begin() { autoScroll = config().getBool("Options.Misc.AutoScroll"); }

void TileView::pause()
{
	previousCenters.clear();
	resetScrolling();
}

void TileView::resetScrolling()
{
	lastScrollTime = {};
	scrollVelocity = {0, 0};
	scrollUpM = scrollDownM = scrollLeftM = scrollRightM = false;
	scrollUpKB = scrollDownKB = scrollLeftKB = scrollRightKB = false;
	if (mapRenderer)
		mapRenderer->releaseKeys();
}

bool TileView::mapShown() const { return mapRenderer && mapRenderer->shown(); }

bool TileView::mapWanted() const
{
	return mapRenderer && mapRenderer->problem().empty() && viewMode == TileViewMode::Isometric;
}

void TileView::hideMap()
{
	if (mapRenderer)
		mapRenderer->hide();
}

bool TileView::drawMap(Renderer &r, uint64_t ticks, int floorFrom, int floorTo,
                       const std::function<void(OAMapFrame &)> &fill)
{
	if (!mapRenderer)
		return false;
	const bool before = mapShown();
	const uint8_t *image = nullptr;
	hideMap();
	if (mapWanted() && !debugHotkeyMode)
	{
		using namespace std::chrono;
		OAMapFrame frame{};
		frame.view = frameView();
		frame.shot = mapShot ? &*mapShot : nullptr;
		frame.width = dpySize.x;
		frame.height = dpySize.y;
		for (int i = 0; i < 3; i++)
		{
			frame.mapSize[i] = map.size[i];
			frame.tileUnits[i] = static_cast<int>(map.velocityScale[i]);
		}
		frame.floorFrom = floorFrom;
		frame.floorTo = floorTo;
		frame.ticks = ticks;
		frame.ticksPerSecond = TICKS_PER_SECOND;
		frame.stepFraction = fw().getStepFraction();
		frame.timeMs = duration_cast<milliseconds>(steady_clock::now().time_since_epoch()).count();
		fill(frame);
		image = mapRenderer->render(frame);
	}
	if (image)
	{
		r.flush();
		r.drawFrame(image);
	}
	if (pointer && (before || image))
		updateHover();
	return image;
}

bool TileView::offerInput(const Event &e)
{
	if (!mapWanted() || debugHotkeyMode)
		return false;
	const auto input = nativeInput(e);
	if (!input || input->kind == OA_MOUSE_DOWN || input->kind == OA_MOUSE_UP)
		return false;
	return mapRenderer->input(*input) && input->kind != OA_MOUSE_MOVE;
}

std::optional<Vec2<float>> TileView::projectMap(Vec3<float> c) const
{
	if (!mapShown())
		return {};
	// What lies behind the camera belongs off the screen, not at its Classic position.
	return mapRenderer->project(c).value_or(Vec2<float>{-100000, -100000});
}

std::optional<Vec3<float>> TileView::pointerTile(Vec2<float> screen, float z) const
{
	if (!mapShown())
		return screenToTileCoords(screen - Vec2<float>{getScreenOffset()}, z);
	const auto ray = mapRenderer->ray(screen);
	if (!ray)
		return {};
	const auto along = ray->second - ray->first;
	const float t = (z - ray->first.z) / along.z;
	// Rounding may end the ray just above the floor that it is meant to reach.
	if (!(t >= 0 && t <= 1.001f))
		return {};
	auto at = ray->first + along * t;
	at.z = z;
	return at;
}

std::optional<std::pair<Vec3<float>, Vec3<float>>> TileView::pointerRay(Vec2<float> screen,
                                                                        float top) const
{
	if (!mapShown())
	{
		const auto at = screen - Vec2<float>{getScreenOffset()};
		return std::pair{screenToTileCoords(at, top), screenToTileCoords(at, 0.0f)};
	}
	const auto ray = mapRenderer->ray(screen);
	if (!ray)
		return {};
	// Keep the stretch inside the map.
	const auto along = ray->second - ray->first;
	const Vec3<float> limit{map.size.x, map.size.y, top};
	float enter = 0, leave = 1;
	for (int i = 0; i < 3; i++)
	{
		if (along[i] == 0)
		{
			if (ray->first[i] < 0 || ray->first[i] > limit[i])
				return {};
			continue;
		}
		const float a = -ray->first[i] / along[i], b = (limit[i] - ray->first[i]) / along[i];
		enter = std::max(enter, std::min(a, b));
		leave = std::min(leave, std::max(a, b));
	}
	if (enter >= leave)
		return {};
	return std::pair{ray->first + along * enter, ray->first + along * leave};
}

void TileView::drawTileBox(Renderer &r, Vec3<int> tile, Colour colour) const
{
	const auto corner = [&](int i)
	{ return tileToOffsetScreenCoords(Vec3<float>{tile + Vec3<int>{i & 1, i >> 1 & 1, i >> 2}}); };
	for (int i = 0; i < 8; i++)
		for (int axis : {1, 2, 4})
			if (!(i & axis))
				r.drawLine(corner(i), corner(i | axis), colour);
}

void TileView::resume() { autoScroll = config().getBool("Options.Misc.AutoScroll"); }

void TileView::finish() {}

void TileView::eventOccurred(Event *e)
{
	// A press and release can both arrive between draws. Account for the old direction first.
	if (e->type() == EVENT_KEY_DOWN || e->type() == EVENT_KEY_UP ||
	    (autoScroll && e->type() == EVENT_MOUSE_MOVE))
		applyScrolling();

	if (e->type() == EVENT_KEY_DOWN)
	{
		switch (e->keyboard().KeyCode)
		{
			case SDLK_F1:
				debugHotkeyMode = !debugHotkeyMode;
				LogWarning("DEBUG MODE {0}", debugHotkeyMode);
				break;
			case SDLK_UP:
				scrollUpKB = true;
				break;
			case SDLK_DOWN:
				scrollDownKB = true;
				break;
			case SDLK_LEFT:
				scrollLeftKB = true;
				break;
			case SDLK_RIGHT:
				scrollRightKB = true;
				break;
			case SDLK_s:
				if (debugHotkeyMode)
				{
					if (selectedTilePosition.y < (map.size.y - 1))
						this->setSelectedTilePosition({selectedTilePosition.x,
						                               selectedTilePosition.y + 1,
						                               selectedTilePosition.z});
				}
				else
				{
					scrollDownKB = true;
				}
				break;
			case SDLK_w:
				if (debugHotkeyMode)
				{
					if (selectedTilePosition.y > 0)
						this->setSelectedTilePosition({selectedTilePosition.x,
						                               selectedTilePosition.y - 1,
						                               selectedTilePosition.z});
				}
				else
				{
					scrollUpKB = true;
				}
				break;
			case SDLK_a:
				if (debugHotkeyMode)
				{
					if (selectedTilePosition.x > 0)
						this->setSelectedTilePosition({selectedTilePosition.x - 1,
						                               selectedTilePosition.y,
						                               selectedTilePosition.z});
				}
				else
				{
					scrollLeftKB = true;
				}
				break;
			case SDLK_d:
				if (debugHotkeyMode)
				{
					if (selectedTilePosition.x < (map.size.x - 1))
						this->setSelectedTilePosition({selectedTilePosition.x + 1,
						                               selectedTilePosition.y,
						                               selectedTilePosition.z});
				}
				else
				{
					scrollRightKB = true;
				}
				break;
			case SDLK_r:
				if (debugHotkeyMode)
				{
					if (selectedTilePosition.z < (map.size.z - 1))
						this->setSelectedTilePosition({selectedTilePosition.x,
						                               selectedTilePosition.y,
						                               selectedTilePosition.z + 1});
				}
				break;
			case SDLK_f:
				if (debugHotkeyMode)
				{
					if (selectedTilePosition.z > 0)
						this->setSelectedTilePosition({selectedTilePosition.x,
						                               selectedTilePosition.y,
						                               selectedTilePosition.z - 1});
				}
				break;
		}
	}
	else if (e->type() == EVENT_KEY_UP)
	{
		switch (e->keyboard().KeyCode)
		{
			case SDLK_UP:
				scrollUpKB = false;
				break;
			case SDLK_DOWN:
				scrollDownKB = false;
				break;
			case SDLK_LEFT:
				scrollLeftKB = false;
				break;
			case SDLK_RIGHT:
				scrollRightKB = false;
				break;
			case SDLK_w:
				scrollUpKB = false;
				break;
			case SDLK_s:
				scrollDownKB = false;
				break;
			case SDLK_a:
				scrollLeftKB = false;
				break;
			case SDLK_d:
				scrollRightKB = false;
				break;
		}
	}
	else if (e->type() == EVENT_WINDOW_DEACTIVATE)
	{
		resetScrolling();
	}
	else if (e->type() == EVENT_FINGER_MOVE)
	{
		// FIXME: Review this code for sanity
		if (e->finger().IsPrimary)
		{
			Vec3<float> deltaPos(e->finger().DeltaX, e->finger().DeltaY, 0);
			if (this->viewMode == TileViewMode::Isometric)
			{
				deltaPos.x /= isoTileSize.x;
				deltaPos.y /= isoTileSize.y;
				Vec3<float> isoDelta(deltaPos.x + deltaPos.y, deltaPos.y - deltaPos.x, 0);
				deltaPos = isoDelta;
			}
			else
			{
				deltaPos.x /= stratTileSize.x;
				deltaPos.y /= stratTileSize.y;
			}
			if (mapShown())
			{
				const auto moved = mapRenderer->scroll({e->finger().DeltaX, e->finger().DeltaY});
				deltaPos = moved ? Vec3<float>{*moved, 0} : Vec3<float>{0, 0, 0};
			}
			Vec3<float> newPos = this->centerPos - deltaPos;
			this->setScreenCenterTile(newPos);
		}
	}
	else if (e->type() == EVENT_MOUSE_MOVE)
	{
		scrollLeftM = autoScroll && e->mouse().X < MOUSE_SCROLL_MARGIN;
		scrollRightM = autoScroll && e->mouse().X >= dpySize.x - MOUSE_SCROLL_MARGIN;
		scrollUpM = autoScroll && e->mouse().Y < MOUSE_SCROLL_MARGIN;
		scrollDownM = autoScroll && e->mouse().Y >= dpySize.y - MOUSE_SCROLL_MARGIN;
	}
}

bool TileView::isTransition() { return false; }

void TileView::setViewMode(TileViewMode newMode) { this->viewMode = newMode; }

TileViewMode TileView::getViewMode() const { return this->viewMode; }

Vec2<int> TileView::getScreenOffset() const
{
	Vec2<float> screenOffset = this->tileToScreenCoords(this->centerPos);

	return Vec2<int>{dpySize.x / 2 - screenOffset.x, dpySize.y / 2 - screenOffset.y};
}

void TileView::setScreenCenterTile(Vec3<float> center)
{
	fw().soundBackend->setListenerPosition({center.x, center.y, map.size.z / 2});
	Vec3<float> clampedCenter;
	if (center.x < 0.0f)
		clampedCenter.x = 0.0f;
	else if (center.x > map.size.x)
		clampedCenter.x = map.size.x;
	else
		clampedCenter.x = center.x;
	if (center.y < 0.0f)
		clampedCenter.y = 0.0f;
	else if (center.y > map.size.y)
		clampedCenter.y = map.size.y;
	else
		clampedCenter.y = center.y;
	if (center.z < 0.0f)
		clampedCenter.z = 0.0f;
	else if (center.z > map.size.z)
		clampedCenter.z = map.size.z;
	else
		clampedCenter.z = center.z;

	this->centerPos = clampedCenter;
}

void TileView::setScreenCenterTile(Vec2<float> center)
{
	this->setScreenCenterTile(Vec3<float>{center.x, center.y, 1});
}

Vec3<int> TileView::getSelectedTilePosition() { return selectedTilePosition; }

void TileView::setSelectedTilePosition(Vec3<int> newPosition)
{
	selectedTilePosition = newPosition;
	if (selectedTilePosition.x < 0)
		selectedTilePosition.x = 0;
	if (selectedTilePosition.y < 0)
		selectedTilePosition.y = 0;
	if (selectedTilePosition.z < 0)
		selectedTilePosition.z = 0;
	if (selectedTilePosition.x >= map.size.x)
		selectedTilePosition.x = map.size.x - 1;
	if (selectedTilePosition.y >= map.size.y)
		selectedTilePosition.y = map.size.y - 1;
	if (selectedTilePosition.z >= map.size.z)
		selectedTilePosition.z = map.size.z - 1;
}

void TileView::rememberCenter(const sp<TileObject> &object)
{
	if (object)
		previousCenters.emplace(object, object->getCenter());
}

Vec3<float> TileView::drawCenter(const sp<TileObject> &object) const
{
	const auto center = object->getCenter();
	const auto type = object->getType();
	if (type != TileObject::Type::Vehicle && type != TileObject::Type::Unit &&
	    type != TileObject::Type::Shadow && type != TileObject::Type::Projectile)
		return center;
	const auto sample = previousCenters.find(object);
	if (sample == previousCenters.end())
		return center;
	auto offset = sample->second - center;
	// Shadows stay on the ground. Don't slide across the map on a teleport or launch.
	if (type == TileObject::Type::Shadow)
		offset.z = 0;
	if (glm::dot(offset, offset) > 4.0f)
		return center;
	return center + offset * (1.0f - fw().getStepFraction());
}

void TileView::applyScrolling()
{
	if (fw().stageGetCurrent().get() != this)
		return;
	using Clock = std::chrono::steady_clock;
	const auto now = Clock::now();
	const auto previous = lastScrollTime;
	lastScrollTime = now;
	if (previous == Clock::time_point{})
		return;
	const float dt = std::min(0.1f, std::chrono::duration<float>(now - previous).count());
	Vec2<float> wanted{(scrollRightKB || scrollRightM) - (scrollLeftKB || scrollLeftM),
	                   (scrollDownKB || scrollDownM) - (scrollUpKB || scrollUpM)};
	if (wanted != Vec2<float>{0, 0})
		wanted =
		    glm::normalize(wanted) * static_cast<float>(std::max(1, Options::scrollSpeed.get()));
	else if (glm::length(scrollVelocity) < 1.0f)
	{
		scrollVelocity = {0, 0};
		return;
	}

	// Integrate the easing curve over the whole draw interval. Sampling its endpoint
	// instead makes a low frame rate move the camera farther during acceleration.
	constexpr float ease = 0.06f;
	const auto change = (wanted - scrollVelocity) * (1.0f - std::exp(-dt / ease));
	scrollVelocity += change;
	const auto pixels = wanted * dt - change * ease;
	if (!mapShown())
		setScreenCenterTile(centerPos + screenToTileCoords(pixels, 0.0f));
	else if (const auto moved = mapRenderer->scroll(pixels))
		setScreenCenterTile(centerPos + Vec3<float>{*moved, 0});
}

void TileView::renderStrategyOverlay(Renderer &r)
{
	if (this->viewMode == TileViewMode::Strategy)
	{
		Vec2<float> centerIsoScreenPos = this->tileToScreenCoords(
		    Vec3<float>{this->centerPos.x, this->centerPos.y, 0}, TileViewMode::Isometric);

		/* Draw the rectangle of where the isometric view would be */
		Vec2<float> topLeftIsoScreenPos = centerIsoScreenPos;
		topLeftIsoScreenPos.x -= dpySize.x / 2;
		topLeftIsoScreenPos.y -= dpySize.y / 2;

		Vec2<float> topRightIsoScreenPos = centerIsoScreenPos;
		topRightIsoScreenPos.x += dpySize.x / 2;
		topRightIsoScreenPos.y -= dpySize.y / 2;

		Vec2<float> bottomLeftIsoScreenPos = centerIsoScreenPos;
		bottomLeftIsoScreenPos.x -= dpySize.x / 2;
		bottomLeftIsoScreenPos.y += dpySize.y / 2;

		Vec2<float> bottomRightIsoScreenPos = centerIsoScreenPos;
		bottomRightIsoScreenPos.x += dpySize.x / 2;
		bottomRightIsoScreenPos.y += dpySize.y / 2;

		Vec3<float> topLeftIsoTilePos =
		    this->screenToTileCoords(topLeftIsoScreenPos, 0.0f, TileViewMode::Isometric);
		Vec3<float> topRightIsoTilePos =
		    this->screenToTileCoords(topRightIsoScreenPos, 0.0f, TileViewMode::Isometric);
		Vec3<float> bottomLeftIsoTilePos =
		    this->screenToTileCoords(bottomLeftIsoScreenPos, 0.0f, TileViewMode::Isometric);
		Vec3<float> bottomRightIsoTilePos =
		    this->screenToTileCoords(bottomRightIsoScreenPos, 0.0f, TileViewMode::Isometric);

		Vec2<float> topLeftRectPos = this->tileToOffsetScreenCoords(topLeftIsoTilePos);
		Vec2<float> topRightRectPos = this->tileToOffsetScreenCoords(topRightIsoTilePos);
		Vec2<float> bottomLeftRectPos = this->tileToOffsetScreenCoords(bottomLeftIsoTilePos);
		Vec2<float> bottomRightRectPos = this->tileToOffsetScreenCoords(bottomRightIsoTilePos);

		r.drawLine(topLeftRectPos, topRightRectPos, this->strategyViewBoxColour,
		           this->strategyViewBoxThickness);
		r.drawLine(topRightRectPos, bottomRightRectPos, this->strategyViewBoxColour,
		           this->strategyViewBoxThickness);

		r.drawLine(bottomRightRectPos, bottomLeftRectPos, this->strategyViewBoxColour,
		           this->strategyViewBoxThickness);
		r.drawLine(bottomLeftRectPos, topLeftRectPos, this->strategyViewBoxColour,
		           this->strategyViewBoxThickness);
	}
}

}; // namespace OpenApoc
