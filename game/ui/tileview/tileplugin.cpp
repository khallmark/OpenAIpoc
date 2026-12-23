#include "game/ui/tileview/tileplugin.h"
#include "framework/configfile.h"
#include "framework/image.h"
#include "framework/options.h"
#include "framework/palette.h"
#include "framework/renderer.h"
#include "game/state/city/city.h"
#include "game/state/city/scenery.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/city/vequipment.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/scenerytiletype.h"
#include "game/state/rules/city/vequipmenttype.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/organisation.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tileobject_doodad.h"
#include "game/state/tilemap/tileobject_shadow.h"
#include "game/state/tilemap/tileobject_vehicle.h"
#include <SDL_loadso.h>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <glm/glm.hpp>

namespace OpenApoc
{
namespace
{
// A data mod must never be able to opt the user into running native code.
ConfigOptionString rendererMod("Game", "TileRenderer",
                               "Trusted active mod containing the native tile renderer");
} // namespace

void *TilePlugin::open(UString &path)
{
	auto name = rendererMod.get();
	if (name.empty())
		return nullptr;
	auto mods = split(Options::modList.get(), ":");
	if (name.find_first_not_of(
	        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-") != UString::npos ||
	    std::find(mods.begin(), mods.end(), name) == mods.end())
	{
		LogWarning("Tile renderer must name an enabled mod folder: {0}", name);
		return nullptr;
	}
	path = Options::modPath.get() + "/" + name;
	auto library = SDL_LoadObject((path + "/tiles" TILE_PLUGIN_SUFFIX).c_str());
	if (!library)
		LogWarning("Cannot load tile renderer {0}: {1}", name, SDL_GetError());
	return library;
}

up<TilePlugin> TilePlugin::load()
{
	UString path;
	auto plugin = mkup<TilePlugin>();
	plugin->library = open(path);
	if (!plugin->library)
		return nullptr;
	auto name = rendererMod.get();
	if (auto scene = reinterpret_cast<decltype(&openapoc_tile_renderer_v4)>(
	        SDL_LoadFunction(plugin->library, "openapoc_tile_renderer_v4")))
	{
		auto api = scene();
		// The sizes catch a module built from another version of the header.
		if (!api || api->frameSize != sizeof(OASceneFrame) ||
		    api->objectSize != sizeof(OASceneObject) || !api->view.project ||
		    !api->view.unproject || !api->view.scroll || !api->create || !api->destroy ||
		    !api->scene || !(plugin->instance = api->create(path.c_str())))
		{
			LogWarning("Cannot initialize v4 tile renderer {0}, using classic", name);
			return nullptr;
		}
		plugin->api = api;
		LogInfo("Loaded v4 tile renderer {0}", name);
		return plugin;
	}
	return nullptr;
}

TilePlugin::~TilePlugin()
{
	if (instance)
		api->destroy(instance);
	if (library)
		SDL_UnloadObject(library);
}

OASprite ScenePictures::picture(const sp<Image> &image, Vec2<float> offset, const Palette &palette)
{
	if (!image)
		return {};
	auto &[key, rgb] = pictures[image];
	if (!rgb)
	{
		if (auto indexed = std::dynamic_pointer_cast<PaletteImage>(image))
			rgb = indexed->toRGBImage(mksp<Palette>(palette));
		else if (auto lazy = std::dynamic_pointer_cast<LazyImage>(image))
			return picture(lazy->getRealImage(), offset, palette);
		else
			rgb = std::dynamic_pointer_cast<RGBImage>(image);
		if (!rgb)
			return {};
		key = ++lastPicture;
	}
	RGBImageLock lock(rgb, ImageLockUse::Read);
	return {static_cast<const uint8_t *>(lock.getData()),
	        int(rgb->size.x),
	        int(rgb->size.y),
	        offset.x,
	        offset.y,
	        key};
}

bool TilePlugin::scene(Renderer &r, const GameState &state, Vec2<int> size, Vec3<float> center,
                       const Palette &palette, const SceneLook &look)
{
	const Vec3<float> tile{32, 32, 16}, border{20, 20, 1};
	if (state.current_city.id != "CITYMAP_HUMAN" || size.x <= 0 || size.y <= 0 ||
	    palette.colours.size() < 256 || !input.update(state))
		return false;
	// The last four entries pulse all the time for UI indicators.
	auto colours = reinterpret_cast<const uint8_t *>(palette.colours.data());
	if (sprites.picturePalette.size() != 252 * 4 ||
	    std::memcmp(sprites.picturePalette.data(), colours, sprites.picturePalette.size()))
	{
		sprites.picturePalette.assign(colours, colours + 252 * 4);
		sprites.pictures.clear();
	}

	std::vector<OASceneObject> objects;
	// Lists keep their elements in place, so the frame can point into them.
	std::list<std::vector<OAMount>> mounts;
	auto add = [&](Vec3<float> position, OASprite sprite) -> OASceneObject *
	{
		auto at = (position - border) * tile;
		OASceneObject object{};
		object.position[0] = at.x;
		object.position[1] = at.y;
		object.position[2] = at.z;
		object.ground = object.cloakSeconds = -1;
		object.sprite = sprite;
		objects.push_back(object);
		return &objects.back();
	};

	auto effect = [&](const sp<Doodad> &doodad)
	{
		if (doodad && doodad->tileObject)
			if (auto image = doodad->getSprite())
			{
				auto sprite =
				    sprites.picture(image, Vec2<float>(doodad->getImageOffset()) * -1.0f, palette);
				add(doodad->getPosition(), sprite);
			}
	};
	for (const auto &[id, v] : state.vehicles)
	{
		if (!v->tileObject || v->city != state.current_city)
			continue;
		effect(v->smokeDoodad);
		sp<Image> image;
		if (v->type->type == VehicleType::Type::UFO)
			image = v->crashed ? v->type->crashed_sprite : *v->animationFrame;
		else
		{
			const auto facing = v->facing;
			auto bank = v->type->directional_sprites.find(v->banking);
			if (bank == v->type->directional_sprites.end())
				bank = v->type->directional_sprites.find(VehicleType::Banking::Flat);
			if (bank != v->type->directional_sprites.end())
			{
				auto found = bank->second.find(VehicleType::getDirectionLarge(facing));
				if (found == bank->second.end())
					found = bank->second.find(VehicleType::getDirectionSmall(facing));
				if (found != bank->second.end())
					image = found->second;
			}
		}
		auto object =
		    add(v->tileObject->getCenter(),
		        sprites.picture(image, Vec2<float>(v->type->image_offset) * -1.0f, palette));
		object->id = id.c_str();
		object->road = v->type->isGround();
		object->kind = OA_VEHICLE;
		object->banking = int(v->banking);
		object->velocity[0] = v->velocity.x;
		object->velocity[1] = v->velocity.y;
		object->velocity[2] = v->velocity.z;
		object->health = float(v->getHealth()) / std::max(1, v->getMaxHealth());
		object->facing = v->facing;
		if (v->type->isGround())
			object->ground =
			    input.surface({object->position[0], object->position[1], object->position[2]});
		// A shadow that found no ground lies at zero, below this map's floor.
		else if (v->shadowObject)
			object->ground = (v->shadowObject->getCenter().z - border.z) * tile.z;
		object->cloaked = v->isCloaked();
		object->stunned = v->stunTicksRemaining > 0;
		object->crashed = v->crashed;
		object->falling = v->falling;
		object->type = v->type.id.c_str();
		object->mountCount = -1;
		if (v->owner != state.getPlayer())
			continue;
		if (v->hasCloak() && !object->cloaked)
			object->cloakSeconds =
			    (float(CLOAK_TICKS_REQUIRED_VEHICLE) - v->cloakTicksAccumulated) / TICKS_PER_SECOND;
		object->maxShield = v->getMaxShield();
		object->shield = v->getShield();
		using Mission = VehicleMission::MissionType;
		if (!v->missions.empty())
			object->aiming = v->missions.front().type == Mission::AttackVehicle ||
			                 v->missions.front().type == Mission::AttackBuilding;
		auto &list = mounts.emplace_back();
		for (const auto &item : v->equipment)
		{
			object->engine |= item->type->type == EquipmentSlotType::VehicleEngine;
			int slot = 0;
			for (const auto &place : v->type->equipment_layout_slots)
			{
				if (place.bounds.within(item->equippedPosition))
				{
					const bool weapon = item->type->type == EquipmentSlotType::VehicleWeapon;
					// The reload starts with the shot, also when that was the last round.
					const int since = item->type->fire_delay - item->reloadTime;
					list.push_back({item->type.id.c_str(),
					                place.type == EquipmentSlotType::VehicleGeneral ? -1 : slot,
					                weapon && item->reloadTime > 0
					                    ? std::max(0, since) / float(TICKS_PER_SECOND)
					                    : -1.f});
					break;
				}
				++slot;
			}
		}
		object->mounts = list.data();
		object->mountCount = int(list.size());
	}

	const auto &city = *state.current_city;
	for (const auto &part : city.scenery)
	{
		if (!part->tileObject || !(part->falling || part->willCollapse()))
			continue;
		// The city that the renderer knows leaves out the border.
		const auto from = part->initialPosition - Vec3<int>(border);
		const bool known = from.x >= 0 && from.y >= 0 && from.z >= 0 && from.x < 100 &&
		                   from.y < 100 && from.z < 10;
		const int cell = known ? 1 + from.x + 100 * from.y + 10000 * from.z : 0;
		if (!part->falling)
		{
			// It still stands as a part of the city, which needs no picture of it.
			if (cell)
			{
				auto &partObject = objects.emplace_back();
				partObject.kind = OA_SCENERY;
				partObject.cell = cell;
			}
			continue;
		}
		for (const auto &image : {part->type->sprite, part->type->overlaySprite})
			if (image)
			{
				auto object = add(
				    part->getPosition(),
				    sprites.picture(image, Vec2<float>(part->type->imageOffset) * -1.0f, palette));
				object->kind = OA_SCENERY;
				object->cell = cell;
			}
	}
	for (const auto &doodad : city.doodads)
		effect(doodad);
	for (const auto &portal : city.portals)
		effect(portal);
	for (const auto &shot : city.projectiles)
	{
		if (!shot->tileObject || shot->delay_ticks_remaining > 0 ||
		    shot->projectile_sprites.empty())
			continue;
		bool first = true;
		auto image = shot->projectile_sprites.begin();
		for (const auto &point : shot->spritePositions)
		{
			if (image == shot->projectile_sprites.end())
			{
				if (shot->type == Projectile::Type::Missile)
					break;
				image = shot->projectile_sprites.begin();
			}
			if (*image)
			{
				auto sample = add(point, sprites.picture(*image, {0, 0}, palette));
				sample->kind = OA_PROJECTILE;
				if (first)
				{
					auto tail = (shot->spritePositions.back() - point) * tile;
					sample->tail[0] = tail.x;
					sample->tail[1] = tail.y;
					sample->tail[2] = tail.z;
					first = false;
				}
			}
			++image;
		}
	}

	const auto bytes = [](const Palette &colours)
	{ return reinterpret_cast<const uint8_t *>(colours.colours.data()); };
	const auto &time = state.gameTime;
	auto hour = time.getHours();
	OASceneFrame frame{{input.tiles.data(), input.layout.data(), input.lots.data(),
	                    int(input.lots.size() / 4), colours, size.x, size.y},
	                   {center.x, center.y, center.z},
	                   objects.data(),
	                   int(objects.size()),
	                   hour + time.getMinutes() / 60. + time.getSeconds() / 3600.,
	                   bytes(look.day),
	                   bytes(look.dusk),
	                   state.gameTime.getTicks() / double(TICKS_PER_SECOND)};
	OATileImage result{};
	if (!api->scene(instance, &frame, &result) || !result.rgba || result.width != size.x ||
	    result.height != size.y)
		return false;
	if (!sceneImage)
		LogInfo("City renderer returned its first frame: {0}x{1}", size.x, size.y);
	// A picture that has not changed is still on the GPU.
	if (!sceneImage || sceneImage->size != Vec2<unsigned>(size) || !result.revision ||
	    result.revision != revision)
	{
		if (!sceneImage || sceneImage->size != Vec2<unsigned>(size))
			sceneImage = mksp<RGBImage>(Vec2<unsigned>(size));
		RGBImageLock lock(sceneImage);
		std::memcpy(lock.getData(), result.rgba, size_t(size.x) * size.y * 4);
		sceneImage->rendererPrivateData = nullptr;
		revision = result.revision;
	}
	r.draw(sceneImage, {0, 0});
	return true;
}
} // namespace OpenApoc
