// The Overspawn: how a Mothership drops it and how it tears a building down (UFO2P.EXE kind 2).
#include "framework/logger.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/scenery.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/scenerytiletype.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/organisation.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_vehicle.h"
#include "library/line.h"
#include <optional>

namespace OpenApoc
{

namespace
{
// A tile takes 0x180 / (3 * speed) frames to cross (0x39a16). A car does it in this many ticks
// at speed 1, which makes a frame 9 ticks at the Overspawn's speed of 4.
const int TICKS_PER_TILE_AT_SPEED_1 = TICK_SCALE * VELOCITY_SCALE_CITY_X;
// The size of the area FUN_00070e6c searches, and where the original's map starts on ours
const int ORIGINAL_SIZE = 100;

// The ground tile it stands on or in. Its position is the middle of its body.
Vec3<int> groundTile(const Vehicle &v)
{
	return v.position - Vec3<float>{0, 0, v.type->size.begin()->second.z / 2.0f};
}

Vec3<float> positionOn(const VehicleType &type, Vec3<int> ground)
{
	return (Vec3<float>)ground + Vec3<float>{0.5f, 0.5f, type.size.begin()->second.z / 2.0f};
}

const Scenery *sceneryAt(TileMap &map, Vec3<int> at)
{
	return map.tileIsValid(at) ? map.getTile(at)->presentScenery.get() : nullptr;
}

bool isOpenGround(const Scenery &scenery, SceneryTileType::WalkMode mode)
{
	return scenery.type->tile_type == SceneryTileType::TileType::General &&
	       scenery.type->walk_mode == mode && scenery.type->value == 0;
}

// FUN_00071150: bare level ground to land on.
bool canDropAt(TileMap &map, Vec3<int> at)
{
	if (const auto here = sceneryAt(map, at))
	{
		return isOpenGround(*here, SceneryTileType::WalkMode::Into) && !here->type->isHill;
	}
	const auto below = sceneryAt(map, at - Vec3<int>{0, 0, 1});
	return below && isOpenGround(*below, SceneryTileType::WalkMode::Onto);
}

std::optional<Vec3<int>> dropPoint(TileMap &map, Vec3<int> from)
{
	for (auto at = from; at.z > 0; at.z--)
	{
		if (canDropAt(map, at))
		{
			return at;
		}
		if (sceneryAt(map, at))
		{
			break;
		}
	}
	return {};
}

// FUN_00041ef8: it stands on ground and roads, and walks through buildings that rest on the ground.
bool canStandAt(TileMap &map, Vec3<int> at)
{
	const auto below = sceneryAt(map, at - Vec3<int>{0, 0, 1});
	const auto onTop = below && below->type->walk_mode == SceneryTileType::WalkMode::Onto;
	const auto here = sceneryAt(map, at);
	if (!here)
	{
		return onTop;
	}
	if (here->type->walk_mode == SceneryTileType::WalkMode::Into)
	{
		return true;
	}
	return onTop && below->type->value == 0 &&
	       (here->type->value != 0 || here->type->walk_mode == SceneryTileType::WalkMode::None);
}

class RampageTileHelper : public CanEnterTileHelper
{
	TileMap &map;

  public:
	RampageTileHelper(TileMap &map) : map(map) {}

	bool canEnterTile(Tile *from, Tile *to, bool, bool, bool) const override
	{
		const auto step = to->position - from->position;
		return std::abs(step.x) + std::abs(step.y) == 1 && canStandAt(map, to->position);
	}
	bool canEnterTile(Tile *from, Tile *to, bool, bool &, float &cost, bool &, bool, bool,
	                  bool) const override
	{
		cost = 1.0f;
		return canEnterTile(from, to, false, false, false);
	}
	float getDistance(Vec3<float> from, Vec3<float> to) const override
	{
		return std::abs(to.x - from.x) + std::abs(to.y - from.y);
	}
	float getDistance(Vec3<float> from, Vec3<float> toStart, Vec3<float> toEnd) const override
	{
		return getDistance(from, (toStart + toEnd) / 2.0f);
	}
};

// FUN_00041644: the first tile it cannot walk through in the space it is about to fill.
sp<Scenery> obstacle(TileMap &map, const Vehicle &v, Vec3<int> at)
{
	for (int z = 0; z < v.type->size.begin()->second.z; z++)
	{
		const auto tile = at + Vec3<int>{0, 0, z};
		const auto scenery = sceneryAt(map, tile);
		if (scenery && scenery->type->walk_mode == SceneryTileType::WalkMode::None)
		{
			return map.getTile(tile)->presentScenery;
		}
	}
	return nullptr;
}

void tearDown(GameState &state, Vehicle &v, Scenery &scenery)
{
	if (scenery.building)
	{
		Scenery::chargeCityDamage(state, scenery.type->value);
		scenery.building->owner->adjustRelationTo(state, v.owner, -25.0f, true);
		scenery.building->underAttack(state, v.owner);
	}
	v.city->placeDoodad({&state, "DOODAD_3_EXPLOSION"}, scenery.getPosition());
	scenery.die(state, true);
}
} // namespace

Vec3<int> VehicleMission::findOverspawnDropPoint(GameState &state, City &city)
{
	const Vec2<int> centre = {randBoundsInclusive(state.rng, 0, ORIGINAL_SIZE - 1),
	                          randBoundsInclusive(state.rng, 0, ORIGINAL_SIZE - 1)};
	// FUN_00070e6c walks a square spiral: x up, y up, x down, y down, with growing sides.
	Vec2<int> at = centre;
	Vec2<int> step = {1, 0};
	for (int side = 1; side < 2 * ORIGINAL_SIZE; side++)
	{
		for (int i = 0; i < side; i++, at += step)
		{
			if (at.x < 0 || at.y < 0 || at.x >= ORIGINAL_SIZE || at.y >= ORIGINAL_SIZE)
			{
				continue;
			}
			if (const auto found = dropPoint(
			        *city.map, {at.x + CITY_BORDER, at.y + CITY_BORDER, city.map->size.z - 1}))
			{
				return *found;
			}
		}
		step = {-step.y, step.x};
	}
	return {-1, -1, -1};
}

bool VehicleMission::dropOverspawn(GameState &state, Vehicle &v)
{
	const auto at = dropPoint(*v.city->map, v.position);
	if (!at)
	{
		return false;
	}
	const StateRef<VehicleType> type = {&state, "VEHICLETYPE_OVERSPAWN"};
	auto overspawn = v.city->placeVehicle(state, type, v.owner, positionOn(*type, *at), 0.0f);
	overspawn->setMission(state, rampage(state, *overspawn));
	return true;
}

VehicleMission VehicleMission::rampage(GameState &state, const Vehicle &v)
{
	VehicleMission mission;
	mission.type = MissionType::Rampage;
	mission.targetBuilding = v.city->pickAlienTarget(state);
	return mission;
}

// UFO2P FUN_0003b4b8: a random place in the building with something of value above it, or else
// another building.
bool VehicleMission::planRampage(GameState &state, const Vehicle &v)
{
	static const int TRIES = 15;
	static const int PATH_ITERATIONS = 2000;

	auto &map = *v.city->map;
	const auto at = groundTile(v);
	for (int i = 0; targetBuilding && i < TRIES; i++)
	{
		const auto &bounds = targetBuilding->bounds;
		Vec3<int> to = {randBoundsExclusive(state.rng, bounds.p0.x, bounds.p1.x),
		                randBoundsExclusive(state.rng, bounds.p0.y, bounds.p1.y), 1};
		while (to.z < map.size.z && !canStandAt(map, to))
		{
			to.z++;
		}
		bool worthwhile = false;
		for (int z = to.z; z < map.size.z; z++)
		{
			const auto scenery = sceneryAt(map, {to.x, to.y, z});
			worthwhile |= scenery && scenery->type->value != 0;
		}
		if (!worthwhile || to == at)
		{
			continue;
		}
		const auto path = map.findShortestPath(at, to, PATH_ITERATIONS, RampageTileHelper{map});
		currentPlannedPath.assign(path.begin(), path.end());
		if (!currentPlannedPath.empty() && currentPlannedPath.front() == at)
		{
			currentPlannedPath.pop_front();
		}
		if (!currentPlannedPath.empty())
		{
			targetLocation = to;
			return true;
		}
	}
	targetBuilding = v.city->pickAlienTarget(state);
	return false;
}

void VehicleMission::updateRampage(GameState &state, Vehicle &v, unsigned int ticks)
{
	// Looks for a new building once a second while it has nowhere to go
	static const unsigned int IDLE_TICKS = TICKS_PER_SECOND;

	auto &map = *v.city->map;
	const float ticksPerTile = TICKS_PER_TILE_AT_SPEED_1 / v.getSpeed();
	v.animationDelay += ticks;
	while (ticks > 0 && v.tileObject)
	{
		// The ground can go from under it
		const auto at = groundTile(v);
		if (!canStandAt(map, at) && !sceneryAt(map, at))
		{
			if (at.z <= 1)
			{
				v.die(state);
				return;
			}
			v.setPosition(v.position - Vec3<float>{0, 0, 1});
			currentPlannedPath.clear();
			continue;
		}
		if (currentPlannedPath.empty() && blockedWaitTicks == 0 && !planRampage(state, v))
		{
			if (!targetBuilding)
			{
				// 0x3b629: nothing left to destroy
				v.die(state, true);
				return;
			}
			blockedWaitTicks = IDLE_TICKS;
		}
		if (currentPlannedPath.empty())
		{
			const auto wait = std::min(ticks, blockedWaitTicks);
			blockedWaitTicks -= wait;
			ticks -= wait;
			continue;
		}

		const auto next = currentPlannedPath.front();
		const auto goal = positionOn(*v.type, next);
		const auto way = goal - v.position;
		if (way.x != 0.0f || way.y != 0.0f)
		{
			v.facing = v.goalFacing =
			    std::fmod(std::atan2(way.x, -way.y) + 2.0f * (float)M_PI, 2.0f * (float)M_PI);
			v.updateSprite(state);
		}
		if (auto blocking = obstacle(map, v, next))
		{
			if (timeToSnooze == 0)
			{
				timeToSnooze = RAMPAGE_TICKS_PER_TILE;
			}
			const auto spent = std::min(ticks, timeToSnooze);
			timeToSnooze -= spent;
			ticks -= spent;
			if (timeToSnooze == 0)
			{
				tearDown(state, v, *blocking);
			}
			continue;
		}
		timeToSnooze = 0;
		if (!canStandAt(map, next))
		{
			currentPlannedPath.clear();
			continue;
		}
		const float needed = glm::length(Vec2<float>{way.x, way.y}) * ticksPerTile;
		if (needed <= ticks)
		{
			ticks -= std::max(1u, (unsigned)std::ceil(needed)) > ticks
			             ? ticks
			             : std::max(1u, (unsigned)std::ceil(needed));
			v.setPosition(goal);
			currentPlannedPath.pop_front();
		}
		else
		{
			v.setPosition(v.position + way * ((float)ticks / needed));
			ticks = 0;
		}
		v.goalPosition = v.position;
	}
}

// Ten walking frames a tile, or six for each tile it breaks (over-.uf)
std::vector<sp<Image>> Vehicle::getWalkingLayers(VehicleType::Direction direction) const
{
	const int side = (static_cast<int>(direction) + 2) / 4 % 4 * 4;
	const auto left = missions.empty() ? 0 : missions.front().timeToSnooze;
	const auto &layers = (left > 0 ? type->attack_sprites : type->walk_sprites)
	                         .at(static_cast<VehicleType::Direction>(side));
	const size_t count = layers.size() / VehicleType::LAYERS_PER_FRAME;
	const size_t frame =
	    left > 0 ? (VehicleMission::RAMPAGE_TICKS_PER_TILE - left) / 18 : animationDelay / 29;
	const auto first = layers.begin() + frame % count * VehicleType::LAYERS_PER_FRAME;
	return {first, first + VehicleType::LAYERS_PER_FRAME};
}
} // namespace OpenApoc
