// How the original's city falls down, from UFO2P.EXE. The evidence and the comparison with the
// original's own code are in docs/original-game/findings/city-collapse.md.
//
// Nothing in the original's city looks for support. A tile that breaks leaves an empty cell, and
// whatever stood on it falls as one column that hits what is below as a single weight. Only a
// tile next to the gap, with nothing beneath it, comes down with it.
#include "framework/framework.h"
#include "framework/sound.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/scenery.h"
#include "game/state/city/vehicle.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/citycommonsamplelist.h"
#include "game/state/rules/city/scenerytiletype.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/shared/doodad.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_doodad.h"
#include "game/state/tilemap/tileobject_scenery.h"
#include "game/state/tilemap/tileobject_vehicle.h"
#include "library/strings_format.h"
#include <algorithm>

namespace OpenApoc
{

namespace
{
// The original counts levels from 0, here the ground is level 1
constexpr int GROUND = 1;
constexpr int TOP = 10;
constexpr size_t MAX_COLUMNS = 64;
constexpr size_t MAX_QUEUED = 128;
constexpr int UNITS_PER_LEVEL = 16;
constexpr int MAX_FALLING_SPEED = 20;
constexpr int INDESTRUCTIBLE = 255;
// The main loop at 0x10E45 moves the columns on every second vanilla tick
constexpr unsigned TICKS_PER_STEP = 8;
// Damage of the vehicle weapons 12 and 10, which the original has falling scenery fire
constexpr int COLUMN_DAMAGE = 68;
constexpr int DEBRIS_DAMAGE = 50;
// The human city's four heaps of rubble, heaviest first
constexpr int FIRST_RUBBLE = 212;

const Vec3<int> UP{0, 0, 1};
const Vec3<int> SIDES[] = {{-1, 0, 0}, {1, 0, 0}, {0, -1, 0}, {0, 1, 0}};

bool isAlienCity(const City &city) { return city.id == "CITYMAP_ALIEN"; }

UString tilePrefix(const City &city)
{
	return SceneryTileType::getPrefix() + (isAlienCity(city) ? "ALIENMAP_" : "CITYMAP_");
}

StateRef<SceneryTileType> tileType(GameState &state, const City &city, int index)
{
	const auto id = format("{0}{1}", tilePrefix(city), index);
	return state.scenery_tile_types.count(id) ? StateRef<SceneryTileType>{&state, id}
	                                          : StateRef<SceneryTileType>{};
}

sp<Scenery> standingAt(const City &city, const Vec3<int> &cell)
{
	return city.map->tileIsValid(cell) ? city.map->getTile(cell)->presentScenery : nullptr;
}

sp<Vehicle> vehicleAt(const City &city, const Vec3<int> &cell)
{
	for (const auto &o : city.map->getTile(cell)->intersectingObjects)
	{
		if (o->getType() == TileObject::Type::Vehicle)
		{
			return std::static_pointer_cast<TileObjectVehicle>(o)->getVehicle();
		}
	}
	return nullptr;
}

void hitVehicle(GameState &state, Vehicle &vehicle, int damage, VehicleType::ArmourDirection side)
{
	const auto armour = vehicle.type->armour.find(side);
	vehicle.applyDamage(state, randDamage050150(state.rng, damage),
	                    armour == vehicle.type->armour.end() ? 0.0f : armour->second);
}

Vec3<float> centreOf(const Vec3<int> &cell) { return Vec3<float>(cell) + 0.5f; }

void explodeAt(GameState &state, City &city, const Vec3<int> &cell)
{
	city.placeDoodad({&state, "DOODAD_3_EXPLOSION"}, centreOf(cell));
}

// 0x80528: dust fills an empty cell once, and a craft caught in it is hit twice
void raiseDust(GameState &state, City &city, const Vec3<int> &cell)
{
	const StateRef<DoodadType> dust{&state, "DOODAD_5_SMOKE_EXPLOSION"};
	for (const auto &o : city.map->getTile(cell)->ownedObjects)
	{
		if (o->getType() == TileObject::Type::Doodad &&
		    std::static_pointer_cast<TileObjectDoodad>(o)->getOwner()->type == dust)
		{
			return;
		}
	}
	city.placeDoodad(dust, centreOf(cell));
	if (auto vehicle = vehicleAt(city, cell))
	{
		hitVehicle(state, *vehicle, DEBRIS_DAMAGE, VehicleType::ArmourDirection::Rear);
		if (vehicle->tileObject)
		{
			hitVehicle(state, *vehicle, DEBRIS_DAMAGE, VehicleType::ArmourDirection::Top);
		}
	}
}

// What a landing column does to the cells around it
void shakeAround(GameState &state, City &city, const Vec3<int> &centre, int impact)
{
	for (int x = centre.x - 1; x <= centre.x + 1; x++)
	{
		for (int y = centre.y - 1; y <= centre.y + 1; y++)
		{
			const Vec3<int> cell{x, y, centre.z};
			if (!city.map->tileIsValid(cell))
			{
				continue;
			}
			const auto scenery = standingAt(city, cell);
			if (!scenery)
			{
				raiseDust(state, city, cell);
			}
			else if (cell != centre && scenery->type->constitution != INDESTRUCTIBLE &&
			         scenery->type->constitution < impact && city.breakScenery(state, cell))
			{
				explodeAt(state, city, cell);
			}
		}
	}
}
} // namespace

bool City::breakScenery(GameState &state, const Vec3<int> &cell)
{
	if (!map->tileIsValid(cell) || cell.z < GROUND || collapseQueue.size() >= MAX_QUEUED)
	{
		return false;
	}
	int massAbove = 0;
	for (auto above = cell + UP; above.z < size.z; above += UP)
	{
		if (const auto scenery = standingAt(*this, above))
		{
			massAbove += scenery->type->mass;
		}
	}
	if (const auto scenery = standingAt(*this, cell))
	{
		// It becomes the first of its damaged tiles that can still carry what stands on it. Some
		// alien tiles lead back to each other, so stop once every one of them has failed.
		std::set<UString> failed;
		auto type = scenery->type;
		do
		{
			failed.insert(type.id);
			type = type->damagedTile;
		} while (type && type->strength < massAbove && !failed.count(type.id));
		if (!type && cell.z == GROUND)
		{
			type = tileType(state, *this, 1);
			if (!type)
			{
				type = scenery->type;
			}
		}
		if (type)
		{
			scenery->becomeDamaged(state, type);
		}
		else
		{
			scenery->remove(state);
		}
	}
	if (cell.z > GROUND && !standingAt(*this, cell))
	{
		collapseQueue.push_back(cell);
	}
	return true;
}

void City::dropColumns(GameState &state)
{
	// Cells that empty because of the ones that already have
	std::vector<Vec3<int>> undermined;
	const auto undermine = [&](const Vec3<int> &gap)
	{
		for (const auto &side : SIDES)
		{
			const auto beside = gap + side;
			if (standingAt(*this, beside) && !standingAt(*this, beside - UP) &&
			    undermined.size() < MAX_QUEUED)
			{
				undermined.push_back(beside - UP);
			}
		}
	};

	const auto queued = collapseQueue.size();
	size_t done = 0;
	for (; done < queued; done++)
	{
		const auto gap = collapseQueue[done];
		auto column = std::find_if(fallingColumns.begin(), fallingColumns.end(),
		                           [](const FallingColumn &c) { return c.parts.empty(); });
		if (column == fallingColumns.end())
		{
			if (fallingColumns.size() == MAX_COLUMNS)
			{
				break;
			}
			column = fallingColumns.emplace(column);
		}
		if (gap.z >= TOP)
		{
			continue;
		}
		undermine(gap);

		*column = {};
		column->bottom = gap + UP;
		column->target = std::max(gap.z - 1, GROUND);
		for (auto cell = column->bottom; const auto scenery = standingAt(*this, cell); cell += UP)
		{
			column->parts.push_back(scenery);
			column->mass += scenery->type->mass;
			scenery->startFalling(state);
			undermine(cell);
		}
		column->height = (int)column->parts.size();
	}
	// With every column in use the original goes through the whole queue again next time
	if (done == queued)
	{
		collapseQueue.erase(collapseQueue.begin(), collapseQueue.begin() + queued);
	}
	for (const auto &cell : undermined)
	{
		if (cell.z > GROUND)
		{
			breakScenery(state, cell);
		}
	}
}

void City::moveColumns(GameState &state)
{
	for (auto &column : fallingColumns)
	{
		if (column.parts.empty())
		{
			continue;
		}
		if (column.hasArrived())
		{
			const Vec3<int> target{column.bottom.x, column.bottom.y, column.target};
			const auto vehicle = vehicleAt(*this, target);
			if (vehicle)
			{
				hitVehicle(state, *vehicle, COLUMN_DAMAGE, VehicleType::ArmourDirection::Bottom);
				column.speed = 0;
			}
			if (standingAt(*this, target) || target.z == GROUND)
			{
				landColumn(state, column, target);
			}
			else if (!vehicle)
			{
				column.target--;
				column.levels++;
			}
		}
		// A craft in the way holds the column up until it moves or dies
		if (!column.hasArrived())
		{
			column.fallen += column.speed >> 2;
			column.speed = std::min(column.speed + 1, MAX_FALLING_SPEED);
		}
	}
}

void City::landColumn(GameState &state, FallingColumn &column, const Vec3<int> &target)
{
	const int impact = column.mass + 4 * (column.levels - 1);
	const auto below = standingAt(*this, target);
	if (below && below->type->constitution != INDESTRUCTIBLE && below->type->strength < impact)
	{
		breakScenery(state, target);
		explodeAt(state, *this, target + UP);
		shakeAround(state, *this, target + UP, impact);
	}
	shakeAround(state, *this, {target.x, target.y, std::max(target.z, GROUND + 1)}, impact);

	// The lowest part breaks up and the rest comes down on the same spot
	const auto lowest = column.parts.front();
	column.parts.erase(column.parts.begin());
	const auto lastTile = lowest->type.id;
	lowest->remove(state);
	fw().soundBackend->playSample(state.city_common_sample_list->sceneryExplosion,
	                              centreOf(target));
	explodeAt(state, *this, target);
	if (!column.parts.empty() || isAlienCity(*this))
	{
		return;
	}
	// A light column leaves rubble only if its last tile comes late enough in the original's list
	const auto prefix = tilePrefix(*this);
	if (column.mass <= 5 && (lastTile.compare(0, prefix.size(), prefix) != 0 ||
	                         std::stoi(lastTile.substr(prefix.size())) < FIRST_RUBBLE))
	{
		return;
	}
	const int heap = column.mass <= 10 ? 3 : column.mass <= 25 ? 2 : column.mass <= 45 ? 1 : 0;
	if (const auto rubble = tileType(state, *this, FIRST_RUBBLE + heap))
	{
		placeRubble(state, target + UP, rubble);
	}
}

void City::placeRubble(GameState &state, const Vec3<int> &cell, StateRef<SceneryTileType> type)
{
	// The part that belongs here has fallen, so it can lie here as rubble until it is repaired
	auto found = std::find_if(scenery.begin(), scenery.end(),
	                          [&cell](const sp<Scenery> &s) { return s->initialPosition == cell; });
	if (found == scenery.end())
	{
		auto heap = mksp<Scenery>();
		heap->city = {&state, id};
		heap->initialPosition = cell;
		for (const auto &b : buildings)
		{
			if (b->bounds.within(Vec2<int>{cell.x, cell.y}))
			{
				heap->building = b;
				break;
			}
		}
		found = scenery.insert(scenery.end(), heap);
	}
	(*found)->becomeRubble(type);
}

void City::updateCollapse(GameState &state, unsigned int ticks)
{
	if (collapseQueue.empty() && fallingColumns.empty())
	{
		collapseTicks = 0;
		return;
	}
	for (collapseTicks += ticks; collapseTicks >= TICKS_PER_STEP; collapseTicks -= TICKS_PER_STEP)
	{
		dropColumns(state);
		moveColumns(state);
	}
	bool falling = false;
	for (const auto &column : fallingColumns)
	{
		// Between two steps, show it on its way to the next
		const float ahead = column.hasArrived() ? 0.0f
		                                        : (float)(column.speed >> 2) *
		                                              (float)collapseTicks / (float)TICKS_PER_STEP;
		for (const auto &part : column.parts)
		{
			auto position = Vec3<float>(part->initialPosition);
			position.z -= ((float)column.fallen + ahead) / (float)UNITS_PER_LEVEL;
			part->setPosition(position);
			falling = true;
		}
	}
	if (!falling)
	{
		fallingColumns.clear();
	}
}

bool FallingColumn::hasArrived() const
{
	const int landed = height - (int)parts.size();
	return fallen - UNITS_PER_LEVEL * landed >= UNITS_PER_LEVEL * levels;
}

bool FallingColumn::claim(const sp<Scenery> &part)
{
	const auto from = part->initialPosition - bottom;
	if (!part->falling || from.x != 0 || from.y != 0 || from.z < 0 || from.z >= height)
	{
		return false;
	}
	parts.insert(std::find_if(parts.begin(), parts.end(), [&part](const sp<Scenery> &other)
	                          { return other->initialPosition.z > part->initialPosition.z; }),
	             part);
	return true;
}

} // namespace OpenApoc
