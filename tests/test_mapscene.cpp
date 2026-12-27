// What a native map renderer may learn about a battle. Uses made-up types, so no game data.
#include "framework/configfile.h"
#include "framework/image.h"
#include "framework/palette.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battlescanner.h"
#include "game/state/battle/battleunit.h"
#include "game/state/city/agentmission.h"
#include "game/state/gamestate.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/shared/agent.h"
#include "game/state/shared/organisation.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_battlemappart.h"
#include "game/state/tilemap/tileobject_battleunit.h"
#include "game/state/tilemap/tileobject_projectile.h"
#include "game/ui/tileview/mapscene.h"
#include "tests/test_helpers.h"
#include <cstring>

using namespace OpenApoc;

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
		return EXIT_FAILURE;

	auto state = mksp<GameState>();
	state->organisations["ORG_ME"] = mksp<Organisation>();
	state->organisations["ORG_ENEMY"] = mksp<Organisation>();
	const StateRef<Organisation> me{state.get(), "ORG_ME"}, enemy{state.get(), "ORG_ENEMY"};

	TileMap map{{4, 3, 2},
	            {24, 24, 20},
	            {24, 24, 20},
	            {{TileObject::Type::Ground, TileObject::Type::Unit, TileObject::Type::Projectile,
	              TileObject::Type::Hazard}}};
	auto battle = mksp<Battle>();
	state->current_battle = battle;
	battle->size = {4, 3, 2};
	battle->currentPlayer = me;
	battle->visibleTiles[me] = std::vector<bool>(4 * 3 * 2, false);
	battle->visibleTiles[enemy] = std::vector<bool>(4 * 3 * 2, true);
	battle->visibleUnits[me];

	const auto addPart = [&](const UString &id, Vec3<int> cell)
	{
		auto type = mksp<BattleMapPartType>();
		type->type = BattleMapPartType::Type::Ground;
		state->battleMapTiles[id] = type;
		auto part = mksp<BattleMapPart>();
		part->type = {state.get(), id};
		part->position = Vec3<float>(cell) + Vec3<float>{0.5f, 0.5f, 0.0f};
		map.addObjectToMap(part);
		battle->map_parts.push_back(part);
		return part;
	};
	addPart("BATTLEMAPPART_KNOWN", {3, 1, 0});
	addPart("BATTLEMAPPART_SECRET", {1, 2, 1});
	const auto discover = [&](int x, int y, int z)
	{ battle->visibleTiles[me][(z * 3 + y) * 4 + x] = true; };
	discover(3, 1, 0);

	auto body = mksp<AgentBodyType>();
	state->agent_body_types["AGENTBODYTYPE_TEST"] = body;
	auto type = mksp<AgentType>();
	type->bodyType = {state.get(), "AGENTBODYTYPE_TEST"};
	type->animation_packs.resize(1);
	state->agent_types["AGENTTYPE_TEST"] = type;
	const auto addUnit = [&](const UString &id, StateRef<Organisation> owner)
	{
		auto agent = mksp<Agent>();
		agent->type = {state.get(), "AGENTTYPE_TEST"};
		agent->owner = owner;
		agent->current_stats.health = agent->modified_stats.health = 10;
		const auto agentId = "AGENT_" + id;
		state->agents[agentId] = agent;
		auto unit = mksp<BattleUnit>();
		unit->agent = {state.get(), agentId};
		unit->id = id;
		unit->owner = owner;
		unit->facing = {1, 0};
		unit->position = {0.5f, 0.5f, 0.0f};
		body->size[BodyState::Standing][unit->facing] = {1, 1, 1};
		body->height[BodyState::Standing] = 32;
		battle->units[id] = unit;
		map.addObjectToMap(unit);
	};
	addUnit("BATTLEUNIT_MINE", me);
	addUnit("BATTLEUNIT_HIDDEN", enemy);

	// An unseen enemy on an undiscovered tile fires into view.
	auto shot = mksp<Projectile>();
	shot->type = Projectile::Type::Beam;
	shot->firerUnit = {state.get(), "BATTLEUNIT_HIDDEN"};
	shot->firerPosition = {1.5f, 2.5f, 1.5f};
	shot->position = {3.5f, 1.5f, 0.5f};
	shot->spritePositions = {shot->position, {2.5f, 1.5f, 0.5f}};
	shot->projectile_sprites = {mksp<PaletteImage>(Vec2<unsigned>{3, 2}, 7)};
	map.addObjectToMap(shot);
	battle->projectiles.insert(shot);

	MapScene scene;
	Palette palette;
	OAMapFrame frame{};
	const auto read = [&](bool reveal = false)
	{
		frame = {};
		scene.battle(frame, *state, palette, reveal);
	};
	const auto name = [&](uint32_t i) { return frame.partTypes[frame.parts[i].type].id; };

	read();
	TEST_REQUIRE(frame.partCount == 1 && !std::strcmp(name(0), "BATTLEMAPPART_KNOWN"),
	             "undiscovered part leaked");
	TEST_REQUIRE(frame.partTypeCount == 1, "the catalogue names an undiscovered part");
	TEST_REQUIRE(frame.parts[0].cell[0] == 3 && frame.parts[0].cell[1] == 1 &&
	                 frame.parts[0].cell[2] == 0 && frame.parts[0].position[0] == 3,
	             "wrong cell");
	TEST_REQUIRE(frame.unitCount == 1 && !std::strcmp(frame.units[0].id, "BATTLEUNIT_MINE") &&
	                 frame.units[0].flags & OA_UNIT_OWNED,
	             "unseen enemy leaked");
	TEST_REQUIRE(frame.effectCount == 1 && frame.effects[0].kind == OA_EFFECT_BEAM &&
	                 frame.effects[0].position[0] == 3.5f,
	             "only the stretch in view belongs to the scene");
	TEST_REQUIRE(!frame.effects[0].firer && !frame.effects[0].originKnown &&
	                 frame.effects[0].origin[0] == 0,
	             "a shot gave away who fired it");
	const auto &picture = frame.effects[0].sprite;
	TEST_REQUIRE(picture.width == 3 && picture.height == 2 && picture.bytes == 1 &&
	                 picture.pixels[5] == 7,
	             "wrong picture");
	const auto number = frame.effects[0].group;
	const auto first = frame.partsRevision;
	read();
	TEST_REQUIRE(frame.partsRevision == first, "nothing changed");

	discover(1, 2, 1);
	battle->visibleUnits[me].insert({state.get(), "BATTLEUNIT_HIDDEN"});
	read();
	TEST_REQUIRE(frame.partCount == 2 && frame.partsRevision != first, "discovery not reported");
	TEST_REQUIRE(!std::strcmp(frame.partTypes[0].id, "BATTLEMAPPART_KNOWN"),
	             "a type changed its place");
	TEST_REQUIRE(frame.unitCount == 2, "seen enemy missing");
	TEST_REQUIRE(frame.effects[0].firer &&
	                 !std::strcmp(frame.effects[0].firer, "BATTLEUNIT_HIDDEN") &&
	                 frame.effects[0].originKnown && frame.effects[0].origin[1] == 2.5f,
	             "the shot of a seen enemy has an origin");
	TEST_REQUIRE(frame.effects[0].group == number, "a shot changed its number");

	// The other side takes its turn at the same screen.
	battle->currentPlayer = enemy;
	read();
	TEST_REQUIRE(frame.unitCount == 1 && !std::strcmp(frame.units[0].id, "BATTLEUNIT_HIDDEN"),
	             "the other player sees a unit that its side has not seen");
	battle->currentPlayer = me;
	battle->visibleUnits[me].clear();
	read(true);
	TEST_REQUIRE(frame.unitCount == 2, "the debug option shows everyone");

	// The same value is a table index for fire and a density for gas.
	state->fireHazardPowerTable = {0, 60};
	state->doodad_types["DOODAD_TEST"] = mksp<DoodadType>();
	auto hazardType = mksp<HazardType>();
	hazardType->doodadType = {state.get(), "DOODAD_TEST"};
	state->hazard_types["HAZARD_TEST"] = hazardType;
	auto hazard = mksp<BattleHazard>();
	hazard->hazardType = {state.get(), "HAZARD_TEST"};
	hazard->position = {3.5f, 1.5f, 0.5f};
	hazard->value = 1;
	hazard->sprite = mksp<PaletteImage>(Vec2<unsigned>{2, 2}, 9);
	map.addObjectToMap(hazard);
	battle->hazards.insert(hazard);
	hazardType->fire = true;
	read();
	TEST_REQUIRE(frame.effectCount == 2 && frame.effects[1].kind == OA_EFFECT_FIRE &&
	                 std::abs(frame.effects[1].age - .2f) < .001f &&
	                 frame.effects[1].sprite.pixels[0] == 9,
	             "fire must use current power and the Classic picture");
	hazardType->fire = false;
	read();
	TEST_REQUIRE(frame.effects[1].kind == OA_EFFECT_GAS &&
	                 std::abs(frame.effects[1].age - 62.f / 63) < .001f,
	             "a thin cloud must stay faint");
	// This battle was never set up, so the game cannot finish it.
	state->current_battle = nullptr;
	return EXIT_SUCCESS;
}
