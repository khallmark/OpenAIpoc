#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/scenery.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/city/vequipment.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/scenerytiletype.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/rules/city/vequipmenttype.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/organisation.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tileobject_projectile.h"
#include "game/state/tilemap/tileobject_scenery.h"
#include "game/state/tilemap/tileobject_shadow.h"
#include "game/state/tilemap/tileobject_vehicle.h"
#include "game/ui/tileview/mapscene.h"
#include <algorithm>

namespace OpenApoc
{
static_assert(int(SceneryTileType::TileType::CityWall) == OA_CITY_WALL);
static_assert(int(VehicleType::Banking::Left) == OA_BANK_LEFT &&
              int(VehicleType::Banking::Right) == OA_BANK_RIGHT &&
              int(VehicleType::Banking::Ascending) == OA_BANK_ASCENDING &&
              int(VehicleType::Banking::Descending) == OA_BANK_DESCENDING);

void MapScene::city(OAMapFrame &frame, const GameState &state, const Palette &palette,
                    const Palette &day, const Palette &dusk, const Palette &night,
                    const DrawCenter &center)
{
	begin();
	const auto &city = *state.current_city;
	const auto part = [&](const SceneryTileType *type, Vec3<int> cell)
	{
		OAMapPart result{};
		result.type = typeNumbers.at(type);
		put(result.cell, cell);
		put(result.position, Vec3<float>(cell));
		return result;
	};
	if (types.empty())
	{
		// The whole catalogue: a renderer may need pieces that no longer stand here.
		for (const auto &[id, type] : state.scenery_tile_types)
		{
			const bool building =
			    type->tile_type == SceneryTileType::TileType::General && type->value;
			const bool walkable = type->walk_mode != SceneryTileType::WalkMode::None;
			addType(type.get(), id, int(type->tile_type),
			        (building ? OA_PART_BUILDING : 0) | (walkable ? OA_PART_WALKABLE : 0),
			        sprite(type->sprite, type->imageOffset),
			        sprite(type->overlaySprite, type->imageOffset), type->voxelMap);
		}
		for (const auto &[cell, type] : city.initial_tiles)
			original.push_back(part(&*type, cell));
	}

	for (const auto &scenery : city.scenery)
	{
		if (scenery->destroyed || !scenery->tileObject)
			continue;
		auto shown = part(&*scenery->type, scenery->initialPosition);
		put(shown.position, scenery->currentPosition);
		shown.state = scenery->falling          ? OA_PART_FALLS
		              : scenery->willCollapse() ? OA_PART_WILL_FALL
		                                        : OA_PART_RESTS;
		(scenery->falling ? moving : nextParts).push_back(shown);
	}

	lots.clear();
	for (const auto &building : city.buildings)
	{
		const auto &b = building->bounds;
		lots.push_back(
		    {building.id.c_str(), building->function.id.c_str(), {b.p0.x, b.p0.y, b.p1.x, b.p1.y}});
	}

	for (const auto &[id, vehicle] : state.vehicles)
	{
		const auto &v = *vehicle;
		if (!v.tileObject || v.city != state.current_city)
			continue;
		addEffect(OA_EFFECT_SMOKE, v.smokeDoodad, 0);
		const bool owned = v.owner == state.getPlayer();
		OAVehicle shown{};
		shown.id = id.c_str();
		shown.type = v.type.id.c_str();
		shown.banking = int(v.banking);
		shown.flags = (v.type->isGround() ? OA_VEHICLE_GROUND : 0) |
		              (owned ? OA_VEHICLE_OWNED : 0) | (v.isCloaked() ? OA_VEHICLE_CLOAKED : 0) |
		              (v.stunTicksRemaining > 0 ? OA_VEHICLE_STUNNED : 0) |
		              (v.crashed ? OA_VEHICLE_CRASHED : 0) | (v.falling ? OA_VEHICLE_FALLING : 0);
		put(shown.position, v.position + center(v.tileObject) - v.tileObject->getCenter());
		put(shown.velocity, v.velocity);
		shown.facing = v.facing;
		// A shadow that found no ground lies at zero.
		const float ground = v.shadowObject ? v.shadowObject->getPosition().z : 0;
		shown.ground = ground > 0 ? ground : -1;
		shown.health = float(v.getHealth()) / std::max(1, v.getMaxHealth());
		shown.shield = -1;
		shown.mountCount = -1;

		sp<Image> image;
		if (v.type->type == VehicleType::Type::UFO)
			image = v.crashed ? v.type->crashed_sprite : *v.animationFrame;
		else if (const auto bank = v.type->directional_sprites.find(v.banking);
		         bank != v.type->directional_sprites.end())
			if (const auto way = bank->second.find(v.direction); way != bank->second.end())
				image = way->second;
		shown.sprite = sprite(image, v.type->image_offset);

		if (owned)
		{
			if (const int most = v.getMaxShield(); most > 0)
				shown.shield = std::clamp(float(v.getShield()) / most, 0.0f, 1.0f);
			using Mission = VehicleMission::MissionType;
			if (!v.missions.empty() && (v.missions.front().type == Mission::AttackVehicle ||
			                            v.missions.front().type == Mission::AttackBuilding))
				shown.flags |= OA_VEHICLE_AIMING;
			auto &list = mounts.emplace_back();
			for (const auto &item : v.equipment)
			{
				OAMount mount{item->type.id.c_str(), -1, 1, -1};
				int slot = 0;
				for (const auto &place : v.type->equipment_layout_slots)
				{
					if (place.bounds.within(item->equippedPosition))
					{
						mount.slot = slot;
						mount.inside = place.type == EquipmentSlotType::VehicleGeneral;
						break;
					}
					slot++;
				}
				if (item->type->type == EquipmentSlotType::VehicleWeapon && item->reloadTime > 0)
					mount.sinceShot = std::max(0, item->type->fire_delay - item->reloadTime) /
					                  float(TICKS_PER_SECOND);
				list.push_back(mount);
			}
			shown.mounts = list.data();
			shown.mountCount = int(list.size());
		}
		vehicles.push_back(shown);
	}

	for (const auto &doodad : city.doodads)
		addEffect(OA_EFFECT, doodad, 0);
	for (size_t i = 0; i < city.portals.size(); i++)
		addEffect(OA_EFFECT_GATE, city.portals[i], int(i));
	for (const auto &shot : city.projectiles)
		addShot(shot, shot->firerVehicle.id.empty() ? nullptr : shot->firerVehicle.id.c_str(),
		        center, [](Vec3<float>) { return true; });

	frame.map = state.current_city.id.c_str();
	frame.dayPalette = bytes(day);
	frame.duskPalette = bytes(dusk);
	frame.nightPalette = bytes(night);
	finish(frame, palette);
}
} // namespace OpenApoc
