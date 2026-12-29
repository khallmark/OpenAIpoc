#include "game/ui/tileview/tileview.h"
#include "forms/ui.h"
#include "framework/configfile.h"
#include "framework/event.h"
#include "framework/font.h"
#include "framework/framefilter.h"
#include "framework/framework.h"
#include "framework/image.h"
#include "framework/keycodes.h"
#include "framework/options.h"
#include "framework/renderer.h"
#include "framework/sound.h"
#include "game/state/battle/battle.h"
#include "game/state/city/vehicle.h"
#include "game/state/gametime.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/tilemap/collision.h"
#include "game/state/tilemap/tileobject_vehicle.h"
#include "game/ui/tileview/maprenderer.h"
#include "game/ui/tileview/tileplugin.h"
#include "game/ui/tileview/tour.h"
#include <algorithm>
#include <cmath>
#include <glm/glm.hpp>

namespace OpenApoc
{
namespace
{
ConfigOptionString mapRendererPath("Game", "MapRenderer",
                                   "Absolute path of a trusted native map renderer");
ConfigOptionBool showFPS("Game", "ShowFPS", "Show rendered frames per second in City and Battle",
                         false);
} // namespace

TileView::TileView(TileMap &map, Vec3<int> isoTileSize, Vec2<int> stratTileSize,
                   TileViewMode initialMode)
    : Stage(), map(map), isoTileSize(isoTileSize), stratTileSize(stratTileSize),
      viewMode(initialMode), dpySize(fw().displayGetWidth(), fw().displayGetHeight()),
      strategyViewBoxColour(212, 176, 172, 255), strategyViewBoxThickness(2.0f),
      selectedTilePosition(0, 0, 0), sceneTile(map.voxelMapSize), maxZDraw(map.size.z),
      centerPos(0, 0, 0)
{
	LogInfo("dpySize: {0}", dpySize);
	tilePlugin = TilePlugin::load();
	mapRenderer = MapRenderer::load(mapRendererPath.get());
}

TileView::~TileView() = default;

void TileView::drawFPS()
{
	if (!showFPS.get())
		return;
	const auto now = std::chrono::steady_clock::now();
	if (fpsStart == std::chrono::steady_clock::time_point{})
	{
		fpsStart = now;
		return;
	}
	// Count intervals between draws, including time waiting for the display and simulation.
	++fpsFrames;
	const double elapsed = std::chrono::duration<double>(now - fpsStart).count();
	if (elapsed >= .5)
	{
		auto font = ui().getFont("smallset");
		fpsLabel = font->getString(format("{0} FPS", std::lround(fpsFrames / elapsed)))
		               ->toRGBImage(font->getPalette());
		fpsStart = now;
		fpsFrames = 0;
	}
	if (!fpsLabel)
		return;
	const float scale = fw().uiGetScale();
	const auto size = Vec2<float>(fpsLabel->size) * scale;
	auto &r = *fw().renderer;
	r.drawFilledRect({6 * scale, 6 * scale}, size + Vec2<float>{8, 4} * scale, {0, 0, 0, 210});
	r.drawScaled(fpsLabel, {10 * scale, 8 * scale}, size, Renderer::Scaler::Nearest);
}

Vec3<float> TileView::vehicleAnchor(const Vehicle &vehicle) const
{
	if (viewMode == TileViewMode::Strategy || mapShown() || !vehicle.tileObject)
		return vehicle.getDrawPosition(map.stepFraction);
	const auto at = vehicle.tileObject->getDrawCenter();
	return scene3d ? tilePlugin->vehicleCenter(vehicle, at) : at;
}

Vec3<float> TileView::pathAnchor(Vec3<int> tile, bool large) const
{
	return map.getTile(tile)->getRestingPosition(large);
}

Vec2<float> TileView::pathIconPosition(Vec3<int> tile, bool large) const
{
	// The ring in the battle icon is at (24,48). Most of the canvas above it is transparent.
	return tileToOffsetScreenCoords(pathAnchor(tile, large)) - Vec2<float>{24, 48};
}

void TileView::drawLink(Renderer &r, Vec3<float> from, Vec3<float> to, Colour colour,
                        float thickness) const
{
	r.drawLine(tileToOffsetScreenCoords(from), tileToOffsetScreenCoords(to), colour, thickness);
}

void TileView::drawIsometric(Renderer &renderer, TileObject &object, Vec2<float> position,
                             bool visible, int level, bool friendly, bool hostile)
{
	if (tilePlugin && visible && tilePlugin->drawObject(renderer, object, position))
		return;
	object.draw(renderer, *this, position, TileViewMode::Isometric, visible, level, friendly,
	            hostile);
}

void TileView::begin() { autoScroll = config().getBool("Options.Misc.AutoScroll"); }

void TileView::pause()
{
	scrollUpKB = false;
	scrollDownKB = false;
	scrollLeftKB = false;
	scrollRightKB = false;
	// The stage on top gets the rest of the gesture, so these would never lift here.
	fingers.clear();
	if (mapRenderer)
		mapRenderer->releaseKeys();
}

bool TileView::mapShown() const { return mapRenderer && mapRenderer->shown(); }

bool TileView::mapWanted() const
{
	return mapRenderer && mapRenderer->problem().empty() && viewMode == TileViewMode::Isometric &&
	       !Tour::running();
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
		frame.stepFraction = map.stepFraction;
		frame.timeMs = duration_cast<milliseconds>(steady_clock::now().time_since_epoch()).count();
		fill(frame);
		image = mapRenderer->render(frame);
	}
	if (image)
	{
		shownMapCenter = centerPos;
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

std::optional<std::pair<Vec3<float>, Vec3<float>>>
TileView::pointerRay(Vec2<float> screen, Vec3<float> cameraShift) const
{
	if (!mapShown())
		return clickRay(screen);
	auto ray = mapRenderer->ray(screen);
	if (!ray)
		return {};
	ray->first += cameraShift;
	ray->second += cameraShift;
	// Keep the stretch inside the map.
	const auto along = ray->second - ray->first;
	const Vec3<float> limit{map.size.x, map.size.y, 12.99f};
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

Vec3<float> TileView::scrolled(Vec2<float> pixels) const
{
	if (!mapShown())
		return screenToTileCoords(pixels, 0.0f);
	return Vec3<float>{mapRenderer->scroll(pixels).value_or(Vec2<float>{0, 0}), 0};
}

void TileView::resume() { autoScroll = config().getBool("Options.Misc.AutoScroll"); }

void TileView::finish() {}

void TileView::eventOccurred(Event *e)
{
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
		scrollUpKB = false;
		scrollDownKB = false;
		scrollLeftKB = false;
		scrollRightKB = false;
		fingers.clear();
		if (mapRenderer)
			mapRenderer->releaseKeys();
	}
	else if (e->type() == EVENT_FINGER_DOWN || e->type() == EVENT_FINGER_MOVE ||
	         e->type() == EVENT_FINGER_UP)
	{
		handleFinger(e);
	}
	else if (e->type() == EVENT_WINDOW_RESIZE)
	{
		refreshDisplaySize();
	}
	else if (e->type() == EVENT_MOUSE_MOVE)
	{
		// The map scrolls until the pointer leaves the edge. A finger lifts without leaving it.
		const bool atEdge = autoScroll && !e->mouse().Touch;
		scrollLeftM = atEdge && e->mouse().X < MOUSE_SCROLL_MARGIN;
		scrollRightM = atEdge && e->mouse().X >= dpySize.x - MOUSE_SCROLL_MARGIN;
		scrollUpM = atEdge && e->mouse().Y < MOUSE_SCROLL_MARGIN;
		scrollDownM = atEdge && e->mouse().Y >= dpySize.y - MOUSE_SCROLL_MARGIN;
	}
	else if (e->type() == EVENT_WINDOW_DEACTIVATE)
	{
		// These latch until an opposing event arrives. Switching away with the pointer at
		// a screen edge, or with a scroll key held, would otherwise leave the map drifting
		// in the background - the matching key release goes to whichever app took focus.
		scrollLeftM = scrollRightM = scrollUpM = scrollDownM = false;
		scrollLeftKB = scrollRightKB = scrollUpKB = scrollDownKB = false;
	}
}

void TileView::handleFinger(Event *e)
{
	const auto &finger = e->finger();
	const auto middle = [this]()
	{
		Vec2<float> sum{0.0f, 0.0f};
		for (const auto &f : fingers)
		{
			sum += Vec2<float>(f.second);
		}
		return sum / static_cast<float>(fingers.size());
	};
	const auto spread = [this]()
	{
		return glm::distance(Vec2<float>(fingers.begin()->second),
		                     Vec2<float>(fingers.rbegin()->second));
	};

	if (e->type() == EVENT_FINGER_DOWN)
	{
		fingers[finger.Id] = {finger.X, finger.Y};
		pinchSpread = spread();
		return;
	}
	if (e->type() == EVENT_FINGER_UP)
	{
		fingers.erase(finger.Id);
		if (!fingers.empty())
		{
			pinchSpread = spread();
		}
		return;
	}
	const auto moved = fingers.find(finger.Id);
	if (moved == fingers.end())
	{
		// It went down on a form, so it is not a gesture on the map.
		return;
	}
	const auto before = middle();
	moved->second = {finger.X, finger.Y};
	const auto drag = middle() - before;
	if (scene3d && viewMode == TileViewMode::Isometric && fingers.size() == 2)
	{
		// Drag both fingers to turn and tilt, and pinch about their midpoint. Queue both
		// alongside keyboard and wheel input so picking still uses the displayed camera.
		orbitDrag += drag;
		const auto distance = spread();
		if (pinchSpread > 1 && distance > 1)
		{
			zoomBy *= static_cast<double>(distance) / pinchSpread;
			zoomAt = Vec2<int>(middle());
		}
		pinchSpread = distance;
		return;
	}
	if (viewMode == TileViewMode::Isometric)
	{
		setScreenCenterTile(centerPos - scrolled(drag));
	}
	else
	{
		setScreenCenterTile(centerPos -
		                    Vec3<float>{drag.x / stratTileSize.x, drag.y / stratTileSize.y, 0});
	}

	// Pinching in shows the strategy map; spreading two fingers returns to the place between them.
	constexpr float PINCH_RATIO = 1.4f;
	if (fingers.size() != 2)
	{
		return;
	}
	if (spread() * PINCH_RATIO < pinchSpread)
	{
		pinchSpread = spread();
		showStrategyMap(true);
	}
	else if (spread() > pinchSpread * PINCH_RATIO)
	{
		pinchSpread = spread();
		if (viewMode == TileViewMode::Strategy)
		{
			const auto place = offsetScreenToTileCoords(middle(), 0.0f);
			setScreenCenterTile(Vec3<float>{place.x, place.y, centerPos.z});
		}
		showStrategyMap(false);
	}
}

void TileView::applyOrbit()
{
	constexpr double DEGREES_PER_SECOND = 90;
	const auto now = std::chrono::steady_clock::now();
	const double dt = std::min(0.1, std::chrono::duration<double>(now - lastOrbit).count());
	lastOrbit = now;
	if (resetOrbit)
	{
		orbit.resetAngles();
		orbit.scale = CLASSIC_SCALE;
		resetOrbit = false;
	}
	orbit.orbit(orbitKeys.x * dt * DEGREES_PER_SECOND + orbitDrag.x * .36,
	            orbitKeys.y * dt * DEGREES_PER_SECOND / 2 + orbitDrag.y * .27);
	orbitDrag = {0, 0};
	if (zoomBy == 1)
		return;
	// Keep what is under the pointer where it is.
	const auto local = [&]() { return Vec2<float>(zoomAt) - this->viewOffset(); };
	const auto before = this->screenToTileCoords(local(), centerPos.z);
	orbit.scale = std::clamp(orbit.scale * zoomBy, CLASSIC_SCALE / 4, 18.0);
	zoomBy = 1;
	this->setScreenCenterTile(centerPos + before - this->screenToTileCoords(local(), centerPos.z));
}

void TileView::showStrategyMap(bool show)
{
	setViewMode(show ? TileViewMode::Strategy : TileViewMode::Isometric);
}

bool TileView::isTransition() { return false; }

void TileView::setViewMode(TileViewMode newMode)
{
	if (newMode != TileViewMode::Isometric)
		orbitKeys = {0, 0};
	viewMode = newMode;
}

TileViewMode TileView::getViewMode() const { return this->viewMode; }

Vec2<int> TileView::getScreenOffset() const
{
	Vec2<float> screenOffset = this->tileToScreenCoords(this->centerPos);

	return Vec2<int>{dpySize.x / 2 - screenOffset.x, dpySize.y / 2 - screenOffset.y};
}

Vec2<float> TileView::viewOffset() const
{
	if (!scene3d)
		return Vec2<float>{getScreenOffset()};
	return Vec2<float>{dpySize / 2} - this->tileToScreenCoords(this->centerPos);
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

void TileView::applyScrolling()
{
	// Where the input wants to go: a speed in screen pixels per second, the same in every
	// direction. It used to be a step in tiles per update, so the isometric view moved twice as
	// fast sideways as up and down, and everything moved faster the faster the simulation ran.
	constexpr float EASE_SECONDS = 0.06f; // time constant to reach full speed, and to stop
	constexpr float MAX_STEP_SECONDS = 0.1f;
	const auto now = std::chrono::steady_clock::now();
	float dt = 0.0f;
	if (lastScrollTime != std::chrono::steady_clock::time_point{})
	{
		dt = std::min(MAX_STEP_SECONDS, std::chrono::duration<float>(now - lastScrollTime).count());
	}
	lastScrollTime = now;
	// Frames reach the screen on the display's beat, not when they started drawing, so a step
	// measured between draw starts jitters by up to a period and so does the motion. Count whole
	// render periods instead: every displayed frame then moves the view by the same amount.
	const float period = static_cast<float>(fw().renderPeriodSeconds());
	if (period > 0.0f && dt > 0.0f)
	{
		dt = std::max(1.0f, std::round(dt / period)) * period;
	}

	Vec2<float> wanted{0.0f, 0.0f};
	wanted.x -= (scrollLeftKB || scrollLeftM) ? 1.0f : 0.0f;
	wanted.x += (scrollRightKB || scrollRightM) ? 1.0f : 0.0f;
	wanted.y -= (scrollUpKB || scrollUpM) ? 1.0f : 0.0f;
	wanted.y += (scrollDownKB || scrollDownM) ? 1.0f : 0.0f;
	if (wanted.x != 0.0f || wanted.y != 0.0f)
	{
		wanted =
		    glm::normalize(wanted) * static_cast<float>(std::max(1, Options::scrollSpeed.get()));
	}
	// Ease towards it, so starting and stopping glide instead of snapping.
	scrollVelocity += (wanted - scrollVelocity) * (1.0f - std::exp(-dt / EASE_SECONDS));
	if (wanted.x == 0.0f && wanted.y == 0.0f && glm::length(scrollVelocity) < 1.0f)
	{
		scrollVelocity = {0.0f, 0.0f};
	}
	if (scrollVelocity.x == 0.0f && scrollVelocity.y == 0.0f)
	{
		return;
	}

	// Screen movement this frame, mapped back to tiles through the view's own projection.
	const Vec2<float> d = scrollVelocity * dt;
	Vec3<float> newPos = this->centerPos;
	if ((scene3d || mapShown()) && this->viewMode == TileViewMode::Isometric)
	{
		newPos += scrolled(d);
	}
	else if (this->viewMode == TileViewMode::Isometric)
	{
		// tileToScreenCoords: x = (tx - ty) * w/2, y = (tx + ty) * h/2 at a fixed level.
		const float a = d.x / (isoTileSize.x / 2.0f);
		const float b = d.y / (isoTileSize.y / 2.0f);
		newPos.x += (a + b) / 2.0f;
		newPos.y += (b - a) / 2.0f;
	}
	else if (this->viewMode == TileViewMode::Strategy)
	{
		newPos.x += d.x / stratTileSize.x;
		newPos.y += d.y / stratTileSize.y;
	}
	else
	{
		LogError("Unknown view mode");
	}

	this->setScreenCenterTile(newPos);
}

void TileView::followTour()
{
	if (!Tour::running())
		return;
	const auto pose = Tour::pose(dpySize, map.size, sceneTile);
	orbit.yaw = pose.yaw;
	orbit.pitch = pose.pitch;
	orbit.scale = pose.scale;
	centerPos = pose.center;
}

CityCamera TileView::sceneCamera(float z) const
{
	CityCamera camera = orbit;
	camera.center = Vec3<double>(this->offsetScreenToTileCoords(Vec2<float>(dpySize) / 2.0f, z)) *
	                Vec3<double>(map.voxelMapSize);
	return camera;
}

bool TileView::faded(Vec3<double> place) const
{
	return tilePlugin && tilePlugin->open(Vec3<int>(glm::floor(place)) - Vec3<int>{20, 20, 1});
}

Collision TileView::findClicked(Vec3<float> from, Vec3<float> to,
                                const std::set<TileObject::Type> &types) const
{
	const auto way = to - from;
	const auto voxels = glm::abs(way * Vec3<float>(map.voxelMapSize));
	// Enough to leave a voxel.
	const auto step = way * 1.5f / std::max({voxels.x, voxels.y, voxels.z});
	// A collision search goes from voxel to voxel, so at an edge it may step into a model that has
	// faded. Go on behind that voxel.
	while (auto hit = map.findCollision(from, to, types, nullptr, true))
	{
		if (hit.obj->getType() != TileObject::Type::Scenery || !faded(hit.position))
			return hit;
		from = hit.position + step;
		if (!(glm::dot(to - from, way) > 0))
			break;
	}
	return {};
}

std::pair<float, float> TileView::solid(Vec3<double> start, Vec3<double> way, double from,
                                        double to) const
{
	double first = to;
	while (from < to)
	{
		// Look just past the edge, into the part that the line enters.
		const auto part = glm::floor(start + way * (from + 1e-6));
		const bool open = faded(part);
		if (open && first < to)
			return {float(first), float(from)};
		if (!open && first == to)
			first = from;
		double next = to;
		for (int axis : {0, 1, 2})
			if (std::abs(way[axis]) > 1e-6)
				next = std::min(next,
				                (part[axis] + (way[axis] > 0 ? 1 : 0) - start[axis]) / way[axis]);
		from = std::max(next, from + 1e-6);
		if (open)
			// Just past the edge, or it could count as part of the model in front.
			from += .01 / glm::length(way);
	}
	return {float(std::min(first, to)), float(to)};
}

std::pair<Vec3<float>, Vec3<float>> TileView::clickRay(Vec2<float> screen) const
{
	const auto local = screen - this->viewOffset();
	auto top = this->screenToTileCoords(local, 12.99f);
	auto bottom = this->screenToTileCoords(local, 0.0f);
	if (scene3d)
	{
		// Stay a little inside, or rounding would put the first point off the map, where
		// a collision search ends at once.
		float from = 0, to = 1;
		const auto way = bottom - top;
		for (int axis : {0, 1})
		{
			const float edge[] = {0.01f, map.size[axis] - 0.01f};
			if (std::abs(way[axis]) < 1e-6f)
				continue;
			float a = (edge[0] - top[axis]) / way[axis], b = (edge[1] - top[axis]) / way[axis];
			from = std::max(from, std::min(a, b));
			to = std::min(to, std::max(a, b));
		}
		if (from < to)
		{
			using Type = TileObject::Type;
			const auto start = top, first = top + way * from, last = top + way * to;
			for (float at = from; at < to;)
			{
				const auto [begin, end] = solid(start, way, at, to);
				top = start + way * begin;
				if (end >= to ||
				    findClicked(top, start + way * end, {Type::Scenery, Type::Vehicle}))
					break;
				at = end;
			}
			bottom = last;
			// Vehicles never fade.
			if (top != first)
				if (auto hit = map.findCollision(first, top, {Type::Vehicle}, nullptr, true))
					return {hit.position, bottom};
			// The picture sets wheels on its own ramps, which are smoother than the game's
			// blocks, so on a slope a car shows a little above its place in the game.
			const auto seen = findClicked(top, bottom, {Type::Scenery, Type::Vehicle});
			if (seen && seen.obj->getType() == Type::Vehicle)
				return {top, bottom};
			for (float lift : {2.0f / 16, 4.0f / 16})
			{
				const Vec3<float> lower{0, 0, lift};
				const auto hit = map.findCollision(first - lower, bottom - lower, {Type::Vehicle},
				                                   nullptr, true);
				if (!hit || (seen && hit.position.z + lift < seen.position.z))
					continue;
				const auto car = std::static_pointer_cast<TileObjectVehicle>(hit.obj)->getVehicle();
				if (car->type->isGround() && car->position.z != std::floor(car->position.z))
					return {hit.position, bottom};
			}
		}
	}
	return {top, bottom};
}

int TileView::uiAnimationSteps()
{
	const auto now = std::chrono::steady_clock::now();
	if (lastUiAnimation == std::chrono::steady_clock::time_point{})
	{
		lastUiAnimation = now;
		return 1;
	}
	uiAnimationCarry +=
	    std::min(0.25, std::chrono::duration<double>(now - lastUiAnimation).count()) * 60.0;
	lastUiAnimation = now;
	const int steps = static_cast<int>(uiAnimationCarry);
	uiAnimationCarry -= steps;
	return steps;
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

void TileView::refreshDisplaySize()
{
	const Vec2<int> next{fw().displayGetWidth(), fw().displayGetHeight()};
	if (next != dpySize)
	{
		dpySize = next;
	}
}

void TileView::update()
{
	refreshDisplaySize();
	// Scrolling is applied per rendered frame (CityTileView/BattleTileView::render), not here:
	// update() runs at the simulation rate, which is neither the display rate nor fixed.
}
}; // namespace OpenApoc
