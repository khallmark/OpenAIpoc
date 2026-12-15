#include "game/ui/tileview/cityexplorer.h"
#include "forms/ui.h"
#include "framework/event.h"
#include "framework/font.h"
#include "framework/framework.h"
#include "framework/image.h"
#include "framework/keycodes.h"
#include "framework/palette.h"
#include "framework/renderer.h"
#include "game/state/city/city.h"
#include "game/state/city/scenery.h"
#include "game/state/rules/city/scenerytiletype.h"
#include "library/strings_format.h"
#include "library/voxel.h"
#include <algorithm>
#include <cmath>
#include <map>

namespace OpenApoc
{
namespace
{
void stamp(CityMesh::Tile &tile, sp<Image> image)
{
	if (auto lazy = std::dynamic_pointer_cast<LazyImage>(image))
		image = lazy->getRealImage();
	auto sprite = std::dynamic_pointer_cast<PaletteImage>(image);
	if (!sprite)
		return;
	PaletteImageLock lock(sprite, ImageLockUse::Read);
	for (unsigned y = 0; y < std::min(49u, sprite->size.y); y++)
	{
		for (unsigned x = 0; x < std::min(65u, sprite->size.x); x++)
		{
			if (auto index = lock.get({x, y}))
				tile.sprite[y * 65 + x] = index;
		}
	}
}
} // namespace

CityExplorer::CityExplorer(const City &city, sp<Palette> day, sp<Palette> twilight)
    : day(day), twilight(twilight)
{
	std::map<const SceneryTileType *, int> ids;
	for (const auto &part : city.scenery)
	{
		// Undo extractCityMap's padded border and extra ground level.
		const auto pos = Vec3<int>(part->currentPosition) - Vec3<int>{20, 20, 1};
		if (part->destroyed || pos.x < 0 || pos.y < 0 || pos.z < 0 || pos.x >= 100 ||
		    pos.y >= 100 || pos.z >= 10)
			continue;
		const auto *type = part->type.get();
		if (!type || !type->voxelMap)
			continue;
		auto [it, inserted] = ids.try_emplace(type, mesh.tiles.size());
		mesh.layout[pos.x + 100 * pos.y + 10000 * pos.z] = it->second;
		if (!inserted)
			continue;
		auto &tile = mesh.tiles.emplace_back();
		tile.building = type->tile_type == SceneryTileType::TileType::General && type->value;
		stamp(tile, type->sprite);
		stamp(tile, type->overlaySprite);
		for (int i = 0; i < 32 * 32 * 16; i++)
			tile.solid[i] = type->voxelMap->getBit({i % 32, i / 32 % 32, i / 1024});
	}
	mesh.build();
}

void CityExplorer::begin()
{
	const double w = fw().displayGetWidth(), h = fw().displayGetHeight();
	camera.center = {60 * 32, 57 * 32, 54};
	camera.orbit(-12, 1);
	camera.scale = std::min(std::max(w / 1050, h / 1080), h / 620);
	auto font = ui().getFont("smallset");
	hint = font->getString(tr("Drag: pan    Right drag: orbit    Wheel: zoom    Home: map    R: "
	                          "reset    D: dusk    P: paint    Esc: return"))
	           ->toRGBImage(font->getPalette());
}

void CityExplorer::zoom(double factor, Vec2<double> cursor)
{
	camera.zoom(factor, cursor, mesh.pickHeight(camera, cursor));
}

void CityExplorer::eventOccurred(Event *event)
{
	const Vec2<int> size{fw().displayGetWidth(), fw().displayGetHeight()};
	switch (event->type())
	{
		case EVENT_MOUSE_DOWN:
			dragStart = {event->mouse().X, event->mouse().Y};
			return;
		case EVENT_MOUSE_MOVE:
		{
			const auto &mouse = event->mouse();
			const Vec2<int> pos{mouse.X, mouse.Y};
			const auto delta = pos - dragStart;
			dragStart = pos;
			if (Event::isPressed(mouse.Button, Event::MouseButton::Right))
				camera.orbit(delta.x * 0.36, delta.y * 0.27);
			else if (Event::isPressed(mouse.Button, Event::MouseButton::Left))
				camera.pan(delta);
			else
				return;
			break;
		}
		case EVENT_MOUSE_SCROLL:
		{
			const auto &mouse = event->mouse();
			zoom(std::pow(1.2, mouse.WheelVertical), Vec2<int>{mouse.X, mouse.Y} - size / 2);
			break;
		}
		case EVENT_KEY_DOWN:
			switch (event->keyboard().KeyCode)
			{
				case SDLK_ESCAPE:
					fw().stageQueueCommand({StageCmd::Command::POP});
					return;
				case SDLK_HOME:
					camera.fit(size);
					break;
				case SDLK_r:
					camera.resetAngles();
					break;
				case SDLK_d:
					dusk = !dusk;
					break;
				case SDLK_p:
					original = !original;
					break;
				case SDLK_LEFT:
					camera.pan({45, 0});
					break;
				case SDLK_RIGHT:
					camera.pan({-45, 0});
					break;
				case SDLK_UP:
					camera.pan({0, 45});
					break;
				case SDLK_DOWN:
					camera.pan({0, -45});
					break;
				case SDLK_q:
					camera.orbit(-6, 0);
					break;
				case SDLK_e:
					camera.orbit(6, 0);
					break;
				case SDLK_w:
					camera.orbit(0, 4);
					break;
				case SDLK_s:
					camera.orbit(0, -4);
					break;
				case SDLK_PLUS:
				case SDLK_EQUALS:
					zoom(1.45, {0, 0});
					break;
				case SDLK_MINUS:
					zoom(1 / 1.45, {0, 0});
					break;
				default:
					return;
			}
			break;
		default:
			return;
	}
	settle = std::chrono::steady_clock::now() + std::chrono::milliseconds(150);
	frame.reset();
}

void CityExplorer::render()
{
	const Vec2<unsigned> size(fw().displayGetWidth(), fw().displayGetHeight());
	if (!size.x || !size.y)
		return;
	// Use a smaller buffer while moving, then redraw once at rest. The HUD stays native size.
	const double budget = std::chrono::steady_clock::now() < settle ? 360000 : 3600000;
	const double ratio = std::min(1.0, std::sqrt(budget / size.x / size.y));
	const Vec2<unsigned> target(std::round(size.x * ratio), std::round(size.y * ratio));
	if (!frame || frame->size != target)
	{
		frame = mksp<RGBImage>(target);
		RGBImageLock lock(frame);
		auto projection = camera;
		projection.scale *= ratio;
		mesh.render(projection, target, (dusk ? twilight : day)->colours,
		            static_cast<Colour *>(lock.getData()), original);
	}
	auto &r = *fw().renderer;
	r.drawScaled(frame, {0, 0}, size);
	const Vec2<float> position{(float(size.x) - hint->size.x) / 2,
	                           float(size.y) - hint->size.y - 10};
	r.drawFilledRect(position - Vec2<float>{8, 4}, Vec2<float>(hint->size) + Vec2<float>{16, 8},
	                 {16, 23, 32, 220});
	r.draw(hint, position);
}

} // namespace OpenApoc
