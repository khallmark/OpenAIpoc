// Structural collapse in the battlescape, on small synthetic maps and without rendering.
// The expected counts record OpenApoc's current rules. They are the control for later work on the
// original game's rules, so a change here is a change in what falls.
#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battleexplosion.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battleitem.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battlescanner.h"
#include "game/state/battle/battleunit.h"
#include "game/state/gamestate.h"
#include "game/state/rules/battle/battlemap.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tileobject_battlemappart.h"
#include "test_helpers.h"
#include <algorithm>
#include <map>
#include <random>
#include <set>
#include <tuple>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

namespace
{

using Type = BattleMapPartType::Type;
// Ordered by level first, so traces read from the ground up.
using Key = std::tuple<int, int, int, Type>;

sp<GameState> g_state;

Key post(int x, int y, int z) { return {z, y, x, Type::Feature}; }
Key slab(int x, int y, int z) { return {z, y, x, Type::Ground}; }

StateRef<BattleMapPartType> partType(Type type, bool bedrock)
{
	const UString id = bedrock                 ? "BATTLEMAPPART_COLLAPSE_BEDROCK"
	                   : type == Type::Feature ? "BATTLEMAPPART_COLLAPSE_POST"
	                                           : "BATTLEMAPPART_COLLAPSE_SLAB";
	auto &entry = g_state->battleMapTiles[id];
	if (!entry)
	{
		entry = mksp<BattleMapPartType>();
		entry->type = type;
		entry->constitution = bedrock ? 255 : 20;
		entry->provides_support = type == Type::Feature;
		entry->floor = type == Type::Ground;
		entry->height = 1;
		entry->size = 6;
	}
	StateRef<BattleMapPartType> ref{g_state.get(), id};
	// Bedrock breaks into itself, so landing debris never opens the bottom of the map.
	if (bedrock)
		entry->destroyed_ground_tile = ref;
	return ref;
}

// Floors on z, each resting on a row of posts one level down.
std::set<Key> span()
{
	std::set<Key> parts{post(4, 6, 0), post(8, 6, 0)};
	for (int x = 4; x <= 8; x++)
		parts.insert(slab(x, 6, 1));
	return parts;
}
std::set<Key> cornerSlab()
{
	std::set<Key> parts{post(4, 4, 0), post(9, 4, 0), post(4, 9, 0), post(9, 9, 0)};
	for (int x = 4; x <= 9; x++)
		for (int y = 4; y <= 9; y++)
			parts.insert(slab(x, y, 1));
	return parts;
}
std::set<Key> tower()
{
	std::set<Key> parts;
	for (int z = 1; z <= 3; z++)
		for (int y = 4; y <= 6; y++)
		{
			parts.insert({post(4, y, z - 1), post(8, y, z - 1)});
			for (int x = 4; x <= 8; x++)
				parts.insert(slab(x, y, z));
		}
	return parts;
}

struct Result
{
	// Raised parts that never moved.
	std::set<Key> standing;
	// Every tick on which a part started to fall or was destroyed.
	std::vector<std::tuple<int, Key, bool>> trace;
	bool settled = false;
};

// Destroys the cut parts in one tick and runs the battle until nothing moves. heapSeed changes only
// the addresses of the parts, never the order in which the battle holds them.
Result collapse(const std::set<Key> &layout, const std::vector<Key> &cuts, unsigned heapSeed = 0)
{
	constexpr Vec3<int> size{16, 16, 5};
	constexpr int maxTicks = 1200;

	auto &map = g_state->battle_maps["BATTLEMAP_COLLAPSE"];
	if (!map)
		map = mksp<BattleMap>();
	auto battle = mksp<Battle>();
	battle->mode = Battle::Mode::RealTime;
	battle->mission_type = Battle::MissionType::RaidHumans;
	battle->currentActiveOrganisation = battle->currentPlayer = g_state->getPlayer();
	battle->locationOwner = g_state->getAliens();
	battle->participants = {g_state->getPlayer(), g_state->getAliens()};
	battle->size = size;
	battle->battle_map = {g_state.get(), "BATTLEMAP_COLLAPSE"};
	g_state->current_battle = battle;
	g_state->rng.seed(1);

	std::vector<Key> keys;
	for (int y = 0; y < size.y; y++)
		for (int x = 0; x < size.x; x++)
			keys.push_back(slab(x, y, 0));
	const auto ground = keys.size();
	keys.insert(keys.end(), layout.begin(), layout.end());

	std::vector<size_t> allocation(keys.size());
	for (size_t i = 0; i < allocation.size(); i++)
		allocation[i] = i;
	if (heapSeed)
		std::shuffle(allocation.begin(), allocation.end(), std::mt19937(heapSeed));
	std::vector<sp<BattleMapPart>> parts(keys.size());
	for (auto i : allocation)
		parts[i] = mksp<BattleMapPart>();

	for (size_t i = 0; i < keys.size(); i++)
	{
		const auto [z, y, x, type] = keys[i];
		parts[i]->owner = g_state->getAliens();
		parts[i]->type = partType(type, i < ground);
		parts[i]->position = {x + 0.5f, y + 0.5f, static_cast<float>(z)};
		battle->map_parts.push_back(parts[i]);
	}
	battle->tileToLosBlock.assign(size.x * size.y * size.z, 0);
	battle->blockNeedsUpdate.assign(1, false);
	battle->initMap();
	battle->initialMapPartLinkUp();

	for (auto &cut : cuts)
		parts[std::find(keys.begin(), keys.end(), cut) - keys.begin()]->die(*g_state);

	Result result;
	std::vector<bool> fell(keys.size()), gone(keys.size());
	for (int tick = 1; tick <= maxTicks && !result.settled; tick++)
	{
		battle->update(*g_state, 1);
		result.settled = true;
		for (size_t i = ground; i < keys.size(); i++)
		{
			const auto &part = *parts[i];
			if (part.falling && !fell[i])
			{
				fell[i] = true;
				result.trace.emplace_back(tick, keys[i], false);
			}
			if (part.destroyed && !gone[i])
			{
				gone[i] = true;
				result.trace.emplace_back(tick, keys[i], true);
			}
			if (!part.destroyed && (part.falling || part.willCollapse()))
				result.settled = false;
		}
	}
	for (size_t i = ground; i < keys.size(); i++)
		if (!fell[i] && !gone[i])
			result.standing.insert(keys[i]);
	g_state->current_battle = nullptr;
	return result;
}

struct Scene
{
	const char *name;
	std::set<Key> parts;
	std::vector<Key> cuts;
	size_t standing;
};

std::vector<Scene> scenes()
{
	return {
	    {"span, one post cut", span(), {post(4, 6, 0)}, 3},
	    {"span, both posts cut", span(), {post(4, 6, 0), post(8, 6, 0)}, 0},
	    {"slab, one corner cut", cornerSlab(), {post(4, 4, 0)}, 23},
	    {"slab, all corners cut",
	     cornerSlab(),
	     {post(4, 4, 0), post(9, 4, 0), post(4, 9, 0), post(9, 9, 0)},
	     0},
	    {"tower, ground posts cut", tower(), {post(4, 4, 0), post(4, 5, 0), post(4, 6, 0)}, 27},
	    {"tower, top posts cut", tower(), {post(4, 4, 2), post(4, 5, 2), post(4, 6, 2)}, 51},
	};
}

bool test_intact_structures_stand()
{
	for (const auto &layout : {span(), cornerSlab(), tower()})
	{
		const auto result = collapse(layout, {});
		TEST_CHECK(result.settled && result.trace.empty() && result.standing == layout,
		           "An undamaged structure of {0} parts lost {1}", layout.size(),
		           layout.size() - result.standing.size());
	}
	return true;
}

bool test_severed_supports()
{
	for (const auto &scene : scenes())
	{
		const auto result = collapse(scene.parts, scene.cuts);
		TEST_CHECK(result.settled, "{0}: parts were still falling at the end", scene.name);
		TEST_CHECK(result.standing.size() == scene.standing, "{0}: {1} parts stand, expected {2}",
		           scene.name, result.standing.size(), scene.standing);
	}

	// The half of the span nearest the surviving post is what stays up.
	TEST_CHECK(collapse(span(), {post(4, 6, 0)}).standing ==
	               std::set<Key>({post(8, 6, 0), slab(7, 6, 1), slab(8, 6, 1)}),
	           "The wrong half of the span fell");
	// Losing the top posts must not disturb the storeys below them.
	const auto top = collapse(tower(), {post(4, 4, 2), post(4, 5, 2), post(4, 6, 2)}).standing;
	for (const auto &part : tower())
		TEST_CHECK(std::get<0>(part) >= 2 || top.count(part),
		           "A part on level {0} fell with the top storey", std::get<0>(part));
	return true;
}

bool test_collapse_ignores_memory_layout()
{
	for (const auto &scene : scenes())
	{
		const auto expected = collapse(scene.parts, scene.cuts).trace;
		int different = 0;
		for (unsigned seed = 1; seed <= 40; seed++)
			different += collapse(scene.parts, scene.cuts, seed).trace != expected;
		TEST_CHECK(!different, "{0}: {1} of 40 memory layouts changed the collapse", scene.name,
		           different);
	}
	return true;
}

} // namespace

int main(int argc, char **argv)
{
	config().addPositionalArgument("common", "Common gamestate to load");
	config().addPositionalArgument("gamestate", "Gamestate to load");
	if (config().parseOptions(argc, argv))
		return EXIT_FAILURE;
	applyDeterministicTestConfig();

	Framework fw("OpenApoc", false);
	g_state = mksp<GameState>();
	if (!loadStartedGameState(*g_state, config().getString("common"),
	                          config().getString("gamestate")))
		return EXIT_FAILURE;

	const int rc = runTestSuite({
	    {"intact_structures_stand", test_intact_structures_stand},
	    {"severed_supports", test_severed_supports},
	    {"collapse_ignores_memory_layout", test_collapse_ignores_memory_layout},
	});
	g_state.reset();
	return rc;
}
