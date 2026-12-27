// What the live 3D battle hands to its renderer for impacts, gas and shots, and what the renderer
// makes of it. A recording renderer stands in for the module, on a made-up map whose left half
// the player has discovered, and the module's battleEffects() is called as it is. Needs no game
// data and no graphics card: the pictures are made here too.
#include "framework/configfile.h"
#include "framework/framework.h"
#include "framework/image.h"
#include "framework/palette.h"
#include "framework/renderer.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battleexplosion.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battlescanner.h"
#include "game/state/battle/battleunit.h"
#include "game/state/city/vehicle.h"
#include "game/state/gamestate.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/organisation.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tilemap.h"
#include "game/ui/tileview/battleplugin.h"
#include "game/ui/tileview/citymesh.h"
#include "game/ui/tileview/groundgl.h"
#include "game/ui/tileview/live3d/effects.h"
#include "game/ui/tileview/tileview.h"
#include "tests/test_helpers.h"
#include <algorithm>
#include <cmath>
#include <glm/geometric.hpp>
#include <glm/trigonometric.hpp>
#include <vector>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

namespace
{
// The battle renderer under test only records.
struct Tape
{
	std::vector<OABlast> blasts;
	std::vector<OAScorch> scorches;
	std::vector<OABreak> breaks;
	std::vector<OACloud> clouds;
	std::vector<OAShot> shots;
	std::vector<OALight> lights;
	std::vector<uint8_t> pixels, discovered;
	int frames = 0;
};
Tape tape;

void *create(const char *) { return &tape; }
void destroy(void *) {}
int scene(void *, OABattleFrame *frame, OATileImage *image)
{
	tape.discovered.clear();
	if (frame->discovered)
		tape.discovered.assign(frame->discovered, frame->discovered + frame->size[0] *
		                                                                  frame->size[1] *
		                                                                  frame->size[2]);
	tape.breaks.assign(frame->breaks, frame->breaks + frame->breakCount);
	tape.scorches.assign(frame->scorches, frame->scorches + frame->scorchCount);
	tape.blasts.assign(frame->blasts, frame->blasts + frame->blastCount);
	tape.clouds.assign(frame->clouds, frame->clouds + frame->cloudCount);
	tape.shots.assign(frame->shots, frame->shots + frame->shotCount);
	tape.lights.assign(frame->lights, frame->lights + frame->lightCount);
	tape.pixels.assign(size_t(frame->width) * frame->height * 4, 0);
	tape.frames++;
	*image = {tape.pixels.data(), frame->width, frame->height, 0, 0, 0};
	return 1;
}
const OABattleRendererV4 recorder{
    sizeof(OABattleFrame), sizeof(OABattleUnit), create,        destroy, scene,
    sizeof(OABlast),       sizeof(OACloud),      sizeof(OAShot)};

// The plugin draws the renderer's picture and nothing else.
class Screen : public Renderer
{
	void setSurface(sp<Surface>) override {}
	sp<Surface> getSurface() override { return nullptr; }

  public:
	int drawn = 0;
	void clear(Colour) override {}
	void setPalette(sp<Palette>) override {}
	sp<Palette> getPalette() override { return nullptr; }
	void draw(const sp<Image> &, Vec2<float>) override { drawn++; }
	void drawFrame(const uint8_t *) override {}
	void drawRotated(const sp<Image> &, Vec2<float>, Vec2<float>, float) override {}
	void drawScaled(const sp<Image> &, Vec2<float>, Vec2<float>, Scaler) override {}
	void drawTinted(const sp<Image> &, Vec2<float>, Colour) override {}
	void drawFilledRect(Vec2<float>, Vec2<float>, Colour) override {}
	void drawRect(Vec2<float>, Vec2<float>, Colour, float) override {}
	Vec2<float> start{}, end{};
	void drawLine(Vec2<float> a, Vec2<float> b, Colour, float) override
	{
		start = a;
		end = b;
	}
	void flush() override {}
	UString getName() override { return "test"; }
	sp<Surface> getDefaultSurface() override { return nullptr; }
};

sp<Image> picture(Colour colour, int size = 8)
{
	auto image = mksp<RGBImage>(Vec2<unsigned>(size, size));
	RGBImageLock lock(image);
	for (int y = 0; y < size; y++)
		for (int x = 0; x < size; x++)
			lock.set({x, y}, colour);
	return image;
}

const Vec3<int> MAP{8, 4, 3};
// The player has discovered the tiles left of this.
const int KNOWN = 4;
const float TILE = 24;

// The game's names of what a hit, a blast or a grenade leaves, see extract_doodads.cpp.
const std::vector<UString> GAS{"DOODAD_18_SMOKE", "DOODAD_19_ALIEN_GAS", "DOODAD_20_STUN_GAS"};
const std::vector<UString> IMPACTS{"DOODAD_21_AP",
                                   "DOODAD_22_LASER",
                                   "DOODAD_23_PLASMA",
                                   "DOODAD_24_DISRUPTOR",
                                   "DOODAD_25_DEVASTATOR",
                                   "DOODAD_26_STUN",
                                   "DOODAD_27_SHIELD",
                                   "DOODAD_28_ENZYME",
                                   "DOODAD_29_EXPLODING_TERRAIN",
                                   "DOODAD_30_EXPLODING_PAYLOAD"};
// The tiles of an explosion that spreads, one for each way it can go.
const std::vector<UString> FIREBALL{
    "DOODAD_BATTLE_EXPLOSION_00", "DOODAD_BATTLE_EXPLOSION_01", "DOODAD_BATTLE_EXPLOSION_02",
    "DOODAD_BATTLE_EXPLOSION_10", "DOODAD_BATTLE_EXPLOSION_11", "DOODAD_BATTLE_EXPLOSION_12",
    "DOODAD_BATTLE_EXPLOSION_20", "DOODAD_BATTLE_EXPLOSION_21", "DOODAD_BATTLE_EXPLOSION_22"};

struct Field
{
	sp<GameState> state = mksp<GameState>();
	Battle *battle = nullptr;
	// One plugin for the life of the battle, as in the game: it remembers between frames.
	up<BattlePlugin> plugin = BattlePlugin::with(&recorder, "");
	BattlePlugin::Count count;

	Field()
	{
		state->organisations["ORG_TEST"] = mksp<Organisation>();
		auto type = mksp<BattleMapPartType>();
		state->battleMapTiles["BATTLEMAPPART_01test_GD_1"] = type;
		for (const auto *ids : {&GAS, &IMPACTS, &FIREBALL})
			for (const auto &id : *ids)
			{
				auto doodad = mksp<DoodadType>();
				doodad->lifetime = 16;
				doodad->frames.emplace_back(picture({200, 120, 40, 255}), 16);
				state->doodad_types[id] = doodad;
			}
		state->current_battle = mksp<Battle>();
		battle = state->current_battle.get();
		battle->size = MAP;
		battle->currentPlayer = {state.get(), "ORG_TEST"};
		auto &known = battle->visibleTiles[battle->currentPlayer];
		known.resize(size_t(MAP.x) * MAP.y * MAP.z);
		for (int z = 0; z < MAP.z; z++)
			for (int y = 0; y < MAP.y; y++)
				for (int x = 0; x < KNOWN; x++)
					known[(size_t(z) * MAP.y + y) * MAP.x + x] = true;
		// The renderer is asked for nothing without a map part.
		auto part = mksp<BattleMapPart>();
		part->type = {state.get(), "BATTLEMAPPART_01test_GD_1"};
		part->position = {.5f, .5f, 0};
		battle->map_parts.push_back(part);
		battle->initMap();
	}

	// The game ends a battle that is still running, which a made-up one cannot survive.
	~Field() { state->current_battle = nullptr; }

	sp<Projectile> shoot(std::vector<Vec3<float>> points, std::list<sp<Image>> pictures,
	                     Projectile::Type type = Projectile::Type::Beam)
	{
		auto shot = mksp<Projectile>();
		shot->type = type;
		shot->position = points.front();
		shot->spritePositions.assign(points.begin(), points.end());
		shot->projectile_sprites = std::move(pictures);
		battle->map->addObjectToMap(shot);
		battle->projectiles.insert(shot);
		return shot;
	}

	// Whether the player has discovered a tile.
	void know(Vec3<int> tile, bool known)
	{
		battle->visibleTiles[battle->currentPlayer]
		                    [(size_t(tile.z) * MAP.y + tile.y) * MAP.x + tile.x] = known;
	}

	// A frame of the floors below `top`.
	bool record(int top = MAP.z, bool reveal = false)
	{
		TEST_REQUIRE(plugin, "the recording renderer was refused");
		Screen screen;
		const int before = tape.frames;
		tape.clouds.clear();
		tape.shots.clear();
		tape.lights.clear();
		TEST_REQUIRE(plugin->scene(screen, *state, {16, 16}, CityCamera{}, {0, top, true, reveal},
		                           Palette{}, count),
		             "the plugin drew no frame");
		TEST_REQUIRE(tape.frames == before + 1 && screen.drawn == 1, "no frame was recorded");
		return true;
	}
};

bool at(const float *texels, Vec3<float> tiles)
{
	return std::abs(texels[0] - tiles.x * TILE) < .01f &&
	       std::abs(texels[1] - tiles.y * TILE) < .01f && std::abs(texels[2] - tiles.z * 20) < .01f;
}

// One of each, on a tile of its own that the player knows and on one that nobody has seen.
bool test_impacts_arrive_as_their_kind()
{
	std::vector<UString> all = GAS;
	all.insert(all.end(), IMPACTS.begin(), IMPACTS.end());
	TEST_REQUIRE(all.size() == 13, "the game has 13 impact types, the test {0}", all.size());
	// And the nine tiles of an explosion that spreads.
	all.insert(all.end(), FIREBALL.begin(), FIREBALL.end());
	for (const auto &id : all)
	{
		const bool gas = std::find(GAS.begin(), GAS.end(), id) != GAS.end(),
		           fireball = std::find(FIREBALL.begin(), FIREBALL.end(), id) != FIREBALL.end();
		Field field;
		const Vec3<float> seen{1.5f, 2.5f, .5f}, hidden{KNOWN + 1.5f, 2.5f, .5f};
		field.battle->placeDoodad({field.state.get(), id}, seen);
		field.battle->placeDoodad({field.state.get(), id}, hidden);
		if (!field.record())
			return false;
		TEST_REQUIRE(tape.clouds.size() == 1, "{0}: {1} clouds for one in sight and one out of it",
		             id, tape.clouds.size());
		const auto &cloud = tape.clouds.front();
		TEST_REQUIRE(at(cloud.position, seen), "{0}: the cloud is not on its tile", id);
		const int kind = gas                                   ? OA_SMOKE
		                 : fireball                            ? OA_FIREBALL
		                 : id == "DOODAD_26_STUN"              ? OA_STUN
		                 : id == "DOODAD_28_ENZYME"            ? OA_ENZYME
		                 : id == "DOODAD_25_DEVASTATOR"        ? OA_DEVASTATOR
		                 : id == "DOODAD_29_EXPLODING_TERRAIN" ? OA_DUST
		                 : id == "DOODAD_27_SHIELD"            ? OA_SHIELD
		                 : id == "DOODAD_30_EXPLODING_PAYLOAD" ? OA_BLAST
		                                                       : OA_IMPACT;
		TEST_REQUIRE(cloud.kind == kind, "{0} arrives as kind {1}", id, cloud.kind);
		TEST_REQUIRE(cloud.radius > 0 && cloud.alpha > 0, "{0}: nothing to see", id);
		// Gas does not burn. A hit lights its own tile and no other.
		TEST_REQUIRE(tape.lights.size() == (gas || kind == OA_DUST ? 0u : 1u), "{0}: {1} lights",
		             id, tape.lights.size());
		TEST_REQUIRE(gas || kind == OA_DUST || at(tape.lights.front().position, seen),
		             "{0}: the light is not on its tile", id);
	}
	return true;
}

// A hazard that the player can see, of the kind this puff brings.
sp<BattleHazard> settle(Field &field, const UString &puff, Vec3<float> at)
{
	auto &state = *field.state;
	auto type = mksp<HazardType>();
	type->doodadType = {&state, puff};
	state.hazard_types["HAZARD_" + puff] = type;
	auto hazard = mksp<BattleHazard>();
	hazard->hazardType = {&state, "HAZARD_" + puff};
	hazard->position = at;
	hazard->value = BattleHazard::MAX_VALUE;
	hazard->sprite = picture({200, 200, 200, 255});
	field.battle->hazards.insert(hazard);
	field.battle->map->addObjectToMap(hazard);
	return hazard;
}

// The made-up puff is small and the settled cloud fills its tile, which tells them apart.
const float PUFF = 8, SETTLED = 15;

// The cloud that settles on a tile replaces the puff that brought it, and no other gas.
bool test_settled_gas_replaces_the_puff()
{
	Field field;
	auto &state = *field.state;
	const Vec3<float> seen{1.5f, 2.5f, .5f};
	field.battle->placeDoodad({&state, "DOODAD_18_SMOKE"}, seen);
	auto hazard = settle(field, "DOODAD_18_SMOKE", seen);
	hazard->ticksUntilVisible = 5;
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.clouds.size() == 1 && tape.clouds[0].kind == OA_SMOKE &&
	                 tape.clouds[0].radius == PUFF,
	             "the puff alone: {0} clouds", tape.clouds.size());
	hazard->ticksUntilVisible = 0;
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.clouds.size() == 1 && tape.clouds[0].kind == OA_SMOKE && tape.lights.empty(),
	             "the settled cloud alone: {0} clouds, {1} lights", tape.clouds.size(),
	             tape.lights.size());
	TEST_REQUIRE(tape.clouds[0].radius == SETTLED, "the puff stayed and the cloud is missing");
	// Alien gas reaches the tile where the smoke lies.
	field.battle->placeDoodad({&state, "DOODAD_19_ALIEN_GAS"}, seen);
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.clouds.size() == 2, "smoke hides a puff of another gas: {0} clouds",
	             tape.clouds.size());
	return true;
}

// A grenade starts with the gas picture from its damage type. It must not burn.
bool test_gas_grenade_does_not_flash()
{
	Field field;
	auto &state = *field.state;
	auto smoke = mksp<DamageType>();
	smoke->explosionDoodad = {&state, "DOODAD_18_SMOKE"};
	state.damage_types["DAMAGETYPE_TEST_SMOKE"] = smoke;
	state.damage_types["DAMAGETYPE_TEST_EXPLOSIVE"] = mksp<DamageType>();
	const Vec3<int> where{1, 2, 0};
	auto explosion = field.battle->addExplosion(state, where, {}, {&state, "DAMAGETYPE_TEST_SMOKE"},
	                                            40, 10, field.battle->currentPlayer, {});
	for (const char *when : {"as it goes off", "when the explosion is over"})
	{
		if (!field.record())
			return false;
		TEST_REQUIRE(tape.clouds.size() == 1, "{0}: {1} clouds for the grenade", when,
		             tape.clouds.size());
		TEST_REQUIRE(tape.clouds[0].kind == OA_SMOKE, "{0}: the grenade arrives as kind {1}", when,
		             tape.clouds[0].kind);
		TEST_REQUIRE(tape.lights.empty(), "{0}: the grenade lights its tile", when);
		TEST_REQUIRE(at(tape.clouds[0].position, Vec3<float>(where) + Vec3<float>{.5f, .5f, .5f}),
		             "{0}: the puff is not in the middle of its tile", when);
		// Its first picture can outlive the explosion.
		field.battle->explosions.erase(explosion);
	}
	// The smoke that has settled there takes over from it too.
	settle(field, "DOODAD_18_SMOKE", Vec3<float>(where) + Vec3<float>{.5f, .5f, .5f});
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.clouds.size() == 1 && tape.clouds[0].radius == SETTLED,
	             "the settled smoke does not replace the grenade's puff");

	// A payload that does explode is the middle of its fireball, with a light.
	Field other;
	other.state->damage_types["DAMAGETYPE_TEST_EXPLOSIVE"] = mksp<DamageType>();
	other.battle->addExplosion(*other.state, where, {},
	                           {other.state.get(), "DAMAGETYPE_TEST_EXPLOSIVE"}, 40, 10,
	                           other.battle->currentPlayer, {});
	if (!other.record())
		return false;
	TEST_REQUIRE(tape.clouds.empty() && tape.blasts.size() == 1 &&
	                 tape.blasts.front().look == OA_LAUNCHER && tape.lights.size() == 1,
	             "one payload must have one blast and one light");
	return true;
}

bool test_two_explosions_on_one_tile()
{
	for (bool smokeFirst : {false, true})
	{
		Field field;
		auto &state = *field.state;
		auto smoke = mksp<DamageType>();
		smoke->explosionDoodad = {&state, "DOODAD_18_SMOKE"};
		state.damage_types["DAMAGETYPE_TEST_SMOKE"] = smoke;
		state.damage_types["DAMAGETYPE_TEST_EXPLOSIVE"] = mksp<DamageType>();
		for (bool gas : {smokeFirst, !smokeFirst})
			field.battle->addExplosion(
			    state, {1, 2, 0}, {&state, "DOODAD_30_EXPLODING_PAYLOAD"},
			    {&state, gas ? "DAMAGETYPE_TEST_SMOKE" : "DAMAGETYPE_TEST_EXPLOSIVE"}, 40, 10,
			    field.battle->currentPlayer, {});
		if (!field.record())
			return false;
		TEST_CHECK(tape.clouds.size() == 1 && tape.clouds[0].kind == OA_SMOKE &&
		               tape.blasts.size() == 2 && tape.blasts[smokeFirst ? 0 : 1].look == OA_GAS &&
		               tape.blasts[smokeFirst ? 1 : 0].look == OA_LAUNCHER &&
		               tape.lights.size() == 1,
		           "Expected smoke and a fireball with one light, smoke first {0}, lights {1}",
		           smokeFirst, tape.lights.size());

		// A save carries the two payload pictures but no link. Neither borrows a nearby type.
		for (auto &d : field.battle->doodads)
			d->explosionSpread.reset();
		if (!field.record())
			return false;
		TEST_CHECK(tape.clouds.size() == 2 && tape.clouds[0].kind == OA_BLAST &&
		               tape.clouds[1].kind == OA_BLAST && tape.lights.size() == 2,
		           "unlinked payloads must use their own impact picture");
	}
	return true;
}

// A picture with nothing in it shows nothing and lights nothing.
bool test_empty_picture_is_no_impact()
{
	Field field;
	auto type = mksp<DoodadType>();
	type->lifetime = 16;
	type->frames.emplace_back(picture({0, 0, 0, 0}), 16);
	field.state->doodad_types["DOODAD_TEST_EMPTY"] = type;
	field.battle->placeDoodad({field.state.get(), "DOODAD_TEST_EMPTY"}, {1.5f, 2.5f, .5f});
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.clouds.empty() && tape.lights.empty(), "{0} clouds and {1} lights",
	             tape.clouds.size(), tape.lights.size());
	return true;
}

// A row of points from the head at `from`, a twelfth of a tile apart toward smaller x.
std::vector<Vec3<float>> row(Vec3<float> from, int count)
{
	std::vector<Vec3<float>> points;
	for (int i = 0; i < count; i++)
		points.push_back(from - Vec3<float>{i / 12.f, 0, 0});
	return points;
}

// A tracer as the game's: a pale head, a yellow body and a red tail.
std::list<sp<Image>> tracer()
{
	static const auto pale = picture({255, 255, 220, 255}), yellow = picture({255, 220, 0, 255}),
	                  red = picture({255, 0, 0, 255});
	std::list<sp<Image>> pictures(3, pale);
	pictures.insert(pictures.end(), 12, yellow);
	pictures.insert(pictures.end(), 6, red);
	return pictures;
}

bool test_shot_keeps_its_colours()
{
	Field field;
	const auto points = row({3.5f, 1.5f, .5f}, 21);
	field.shoot(points, tracer());
	// Out of sight from end to end.
	field.shoot(row({KNOWN + 3.5f, 1.5f, .5f}, 21), tracer());
	if (!field.record())
		return false;
	const auto &shots = tape.shots;
	TEST_REQUIRE(shots.size() == 3, "{0} stretches for three colours", shots.size());
	TEST_REQUIRE(at(shots.front().to, points.front()), "the first stretch does not start the shot");
	TEST_REQUIRE(at(shots.back().from, points.back()), "the last stretch does not end the shot");
	for (size_t i = 1; i < shots.size(); i++)
	{
		TEST_REQUIRE(std::equal(shots[i].to, shots[i].to + 3, shots[i - 1].from),
		             "stretch {0} does not follow the one before", i);
		// Marked as more of the same projectile, and thin.
		TEST_REQUIRE(shots[i].width < 0 && -shots[i].width <= shots[0].width * .6f,
		             "stretch {0} has width {1}", i, shots[i].width);
	}
	TEST_REQUIRE(shots[0].width > 0, "the head has width {0}", shots[0].width);
	const auto &pale = shots[0].color, &yellow = shots[1].color, &red = shots[2].color;
	TEST_REQUIRE(pale[0] > .9f && pale[1] > .9f && pale[2] > .7f, "the head is not pale");
	TEST_REQUIRE(yellow[0] > .9f && yellow[1] > .7f && yellow[2] < .2f, "the body is not yellow");
	TEST_REQUIRE(red[0] > .9f && red[1] < .2f && red[2] < .2f, "the tail is not red");
	// Each colour covers its own pictures: two colours meet halfway between theirs.
	TEST_REQUIRE(at(shots[0].from, (points[2] + points[3]) * .5f) &&
	                 at(shots[1].from, (points[14] + points[15]) * .5f),
	             "the colours change at the wrong places");
	TEST_REQUIRE(tape.lights.size() == 1, "{0} lights for one shot", tape.lights.size());
	TEST_REQUIRE(field.count.shots == 1, "one projectile is counted as {0}", field.count.shots);
	return true;
}

bool test_shot_of_one_colour_stays_whole()
{
	Field field;
	const auto points = row({3.5f, 1.5f, .5f}, 21);
	field.shoot(points, std::list<sp<Image>>(21, picture({80, 255, 60, 255})));
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 1, "{0} stretches for one colour", tape.shots.size());
	TEST_REQUIRE(at(tape.shots[0].to, points.front()) && at(tape.shots[0].from, points.back()),
	             "the stretch is not the whole shot");
	return true;
}

bool test_shot_has_four_stretches_at_most()
{
	Field field;
	std::list<sp<Image>> pictures;
	for (int i = 0; i < 12; i++)
		pictures.push_back(picture(
		    {uint8_t(255 * (i % 2)), uint8_t(255 * (i / 2 % 2)), uint8_t(40 * (i / 4)), 255}));
	field.shoot(row({3.5f, 1.5f, .5f}, 12), pictures);
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 4, "{0} stretches for twelve colours", tape.shots.size());
	return true;
}

// A shot that leaves the discovered tiles ends where they end.
bool test_shot_ends_at_the_unknown()
{
	Field field;
	// The head is half a tile inside, the tail runs out to the right.
	std::vector<Vec3<float>> points;
	for (int i = 0; i < 21; i++)
		points.push_back({KNOWN - .5f + i / 12.f, 1.5f, .5f});
	field.shoot(points, tracer());
	// Its head is out of sight: nothing of it may show, though the tail comes into view.
	auto hidden = points;
	std::reverse(hidden.begin(), hidden.end());
	for (auto &point : hidden)
		point.y = 2.5f;
	field.shoot(hidden, tracer());
	if (!field.record())
		return false;
	TEST_REQUIRE(!tape.shots.empty(), "the part in sight is missing");
	for (const auto &shot : tape.shots)
	{
		TEST_REQUIRE(shot.from[0] < KNOWN * TILE && shot.to[0] < KNOWN * TILE,
		             "a stretch reaches x {0} on undiscovered tiles",
		             std::max(shot.from[0], shot.to[0]));
		TEST_REQUIRE(std::abs(shot.to[1] - 1.5f * TILE) < .01f, "the hidden shot shows");
	}
	for (const auto &light : tape.lights)
		TEST_REQUIRE(light.position[0] < KNOWN * TILE &&
		                 light.position[0] + light.tail[0] < KNOWN * TILE,
		             "a light reaches undiscovered tiles");
	return true;
}

bool sameEnds(const OAShot &shot) { return std::equal(shot.to, shot.to + 3, shot.from); }

// A colour with a single picture still has a length, at the tail and in a shot of two pictures.
bool test_single_picture_keeps_its_colour()
{
	const auto orange = picture({255, 120, 0, 255}), yellow = picture({255, 255, 0, 255}),
	           blue = picture({0, 60, 255, 255});
	for (const int length : {2, 9})
	{
		Field field;
		const auto points = row({3.5f, 1.5f, .5f}, length);
		std::list<sp<Image>> pictures(length - 1, orange);
		pictures.push_back(length == 2 ? yellow : blue);
		field.shoot(points, pictures);
		if (!field.record())
			return false;
		const auto &shots = tape.shots;
		TEST_REQUIRE(shots.size() == 2, "{0} pictures: {1} stretches for two colours", length,
		             shots.size());
		TEST_REQUIRE(!sameEnds(shots[0]) && !sameEnds(shots[1]),
		             "{0} pictures: a colour has no length", length);
		TEST_REQUIRE(at(shots[0].to, points.front()) && at(shots[1].from, points.back()),
		             "{0} pictures: the shot does not run from head to tail", length);
		TEST_REQUIRE(shots[1].color[0] < .99f || length == 2, "the tail is not blue");
		TEST_REQUIRE(shots[1].color[2] > .9f || length == 2, "the tail is not blue");
	}
	return true;
}

// Projectiles that start in the same place are still one tracer each.
bool test_shots_from_one_place_stay_apart()
{
	Field field;
	const Vec3<float> start{2.5f, 1.5f, .5f};
	for (int i = 0; i < 3; i++)
		field.shoot({start}, {picture({255, 120, 0, 255})});
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 3, "{0} stretches for three shots", tape.shots.size());
	for (const auto &shot : tape.shots)
		TEST_REQUIRE(shot.width > 0 && sameEnds(shot), "a shot of one picture is no head alone");
	TEST_REQUIRE(field.count.shots == 3, "three projectiles are counted as {0}", field.count.shots);
	return true;
}

// The pictures trail the projectile. Once it is on a tile that nobody has seen, it is gone.
bool test_shot_is_gone_once_it_is_out_of_sight()
{
	Field field;
	auto shot = field.shoot(row({KNOWN - .01f, 1.5f, .5f}, 12), tracer());
	if (!field.record())
		return false;
	TEST_REQUIRE(!tape.shots.empty(), "the shot in sight is missing");
	shot->position.x = KNOWN + .01f;
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.empty() && tape.lights.empty(),
	             "{0} stretches and {1} lights of a projectile on an undiscovered tile",
	             tape.shots.size(), tape.lights.size());
	return true;
}

// A tail that bends around a tile nobody has seen is not drawn straight through it.
bool test_shot_does_not_cut_an_unknown_corner()
{
	Field field;
	field.know({2, 1, 0}, false);
	field.shoot({{3.2f, 1.5f, .5f},
	             {3.2f, 2.1f, .5f},
	             {2.5f, 2.2f, .5f},
	             {1.8f, 2.1f, .5f},
	             {1.8f, 1.5f, .5f}},
	            std::list<sp<Image>>(5, picture({80, 255, 60, 255})));
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 1 && sameEnds(tape.shots[0]),
	             "the tracer runs through the unknown tile");
	TEST_REQUIRE(tape.lights.size() == 1 && tape.lights[0].tail[0] == 0 &&
	                 tape.lights[0].tail[1] == 0,
	             "its light runs through the unknown tile");
	return true;
}

bool test_short_shot_crosses_a_corner()
{
	Field field;
	field.know({1, 0, 0}, false);
	auto shot = field.shoot({{.99f, .98f, .5f}, {1.01946f, 1.00946f, .5f}}, tracer());
	if (!field.record())
		return false;
	TEST_CHECK(tape.shots.size() == 1 && sameEnds(tape.shots[0]),
	           "a short tracer crossed the unknown corner");
	TEST_CHECK(tape.lights.size() == 1 && tape.lights[0].tail[0] == 0 &&
	               tape.lights[0].tail[1] == 0,
	           "its light crossed the unknown corner");

	// Going back exactly through the corner does not enter either neighbouring tile.
	shot->position = {1.01f, 1.01f, .5f};
	shot->spritePositions = {shot->position, {.99f, .99f, .5f}};
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 1 && !sameEnds(tape.shots[0]),
	             "the visible diagonal was cut short");
	return true;
}

// Two colour stretches turn around the hidden tile. Their single light cannot cut across it.
bool test_light_stays_inside_a_bend()
{
	Field field;
	field.know({1, 0, 0}, false);
	field.shoot({{.5f, .5f, .5f}, {.5f, 1.5f, .5f}, {.5f, 1.5f, .5f}, {1.5f, 1.25f, .5f}},
	            {picture({255, 0, 0, 255}), picture({255, 0, 0, 255}), picture({0, 255, 0, 255}),
	             picture({0, 255, 0, 255})});
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 2, "the two visible stretches should remain");
	TEST_REQUIRE(tape.lights.size() == 1 && tape.lights[0].tail[0] == 0,
	             "the light cuts through the unknown tile");
	return true;
}

// A shot that comes down into the floors on show ends where they end.
bool test_shot_stays_on_the_floors_shown()
{
	Field field;
	std::vector<Vec3<float>> points;
	for (int i = 0; i < 21; i++)
		points.push_back({2.5f, 1.5f, .5f + i / 10.f});
	field.shoot(points, tracer());
	// Its head is two storeys up. A shot still shows on the one above the view.
	auto above = points;
	std::reverse(above.begin(), above.end());
	for (auto &point : above)
		point.y = 2.5f;
	field.shoot(above, tracer());
	if (!field.record(1))
		return false;
	TEST_REQUIRE(!tape.shots.empty(), "the part on the floor is missing");
	for (const auto &shot : tape.shots)
		TEST_REQUIRE(shot.from[2] < 40 && shot.to[2] < 40 &&
		                 std::abs(shot.to[1] - 1.5f * TILE) < .01f,
		             "a stretch reaches up to {0}", std::max(shot.from[2], shot.to[2]));
	for (const auto &light : tape.lights)
		TEST_REQUIRE(light.position[2] < 40 && light.position[2] + light.tail[2] < 40,
		             "a light reaches the second floor above");
	return true;
}

// A missile is as long as its pictures, where a beam repeats them.
bool test_missile_ends_with_its_pictures()
{
	Field field;
	const auto points = row({3.5f, 1.5f, .5f}, 21);
	auto missile = field.shoot(points, std::list<sp<Image>>(5, picture({255, 140, 0, 255})),
	                           Projectile::Type::Missile);
	field.state->damage_types["DAMAGETYPE_EXPLOSIVE"] = mksp<DamageType>();
	missile->damageType = {field.state.get(), "DAMAGETYPE_EXPLOSIVE"};
	missile->damage = 110;
	missile->depletionRate = 14;
	missile->firingPayload = "AEQUIPMENTTYPE_DIMENSION_MISSILE";
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 1, "{0} stretches for a missile", tape.shots.size());
	TEST_REQUIRE(at(tape.shots[0].from, points[4]), "the missile is longer than its pictures");
	OABattleFrame frame{};
	frame.shots = tape.shots.data();
	frame.shotCount = 1;
	GroundCamera camera{};
	camera.level = 1;
	GroundFx fx;
	bool requested = false;
	battleShots(frame, camera, fx,
	            [&](const char *name, glm::vec3 head, glm::vec3 way)
	            {
		            requested = name == missile->firingPayload && head.x == 84 && way.x > 0;
		            return Missile{};
	            });
	TEST_REQUIRE(requested && fx.sprites.size() == 22 && fx.beams.size() == 12 &&
	                 fx.beams[0] == 84 && fx.beams[4] == tape.shots.front().from[0] &&
	                 fx.sprites[0] == 84,
	             "a missing missile model must keep the head glow and trail");
	// The save keeps the guided shot and its pictures but omits firingPayload.
	missile->firingPayload.clear();
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 1 && !tape.shots.front().missile, "guessed a saved missile");
	frame.shots = tape.shots.data();
	GroundFx saved;
	battleShots(frame, camera, saved);
	TEST_REQUIRE(saved.sprites.size() == 22 && saved.sprites[0] == 84 && saved.beams.size() == 12 &&
	                 saved.beams[0] == 84 && saved.beams[4] == tape.shots.front().from[0],
	             "unknown missile lost its glow or trail");
	// The same as a beam runs to the end of its points.
	Field beam;
	beam.shoot(points, std::list<sp<Image>>(5, picture({255, 140, 0, 255})));
	if (!beam.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 1 && at(tape.shots[0].from, points.back()),
	             "the beam does not repeat its pictures");
	return true;
}

// ---- What the module's battleEffects() makes of a frame.

// The numbers of a sprite and of a beam, see addSprite() and ground/effects.js.
const int SPRITE = 22, BEAM = 12;
enum
{
	SIZE = 3,
	RED,
	GREEN,
	BLUE,
	ALPHA,
	SHAPE
};
const float GLOW = 0, FIRE = 1, SMOKE = 2;

GroundFx effects(const std::vector<OACloud> &clouds, const std::vector<OAShot> &shots = {})
{
	OABattleFrame frame{};
	frame.clouds = clouds.data();
	frame.cloudCount = int(clouds.size());
	frame.shots = shots.data();
	frame.shotCount = int(shots.size());
	GroundCamera camera{};
	camera.level = 9;
	auto fx = battleEffects(frame, camera);
	battleShots(frame, camera, fx);
	return fx;
}

std::vector<const float *> sprites(const GroundFx &fx, float shape)
{
	std::vector<const float *> found;
	for (size_t i = 0; i + SPRITE <= fx.sprites.size(); i += SPRITE)
		if (fx.sprites[i + SHAPE] == shape)
			found.push_back(&fx.sprites[i]);
	return found;
}

bool finite(const GroundFx &fx)
{
	for (const auto *list : {&fx.sprites, &fx.beams, &fx.lights, &fx.tints, &fx.tails})
		for (const float v : *list)
			if (!std::isfinite(v))
				return false;
	return true;
}

OACloud cloud(int kind, float x, float radius = 10, float age = .5f)
{
	OACloud c{};
	c.kind = kind;
	c.position[0] = x;
	c.position[1] = 50;
	c.position[2] = 10;
	c.radius = radius;
	c.color[0] = .2f;
	c.color[1] = .4f;
	c.color[2] = 1;
	c.alpha = 1;
	c.age = age;
	c.seed = .3f;
	return c;
}

bool test_missile_exhaust()
{
	Field field;
	field.know({0, 1, 0}, false);
	auto missile = field.shoot({{24.5f / TILE, 1.5f, .5f}, {23.5f / TILE, 1.5f, .5f}}, tracer(),
	                           Projectile::Type::Missile);
	missile->position.x = 25.25f / TILE;
	missile->firingPayload = "AEQUIPMENTTYPE_HEAVY_LAUNCHER_HE_MISSILE";
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 1 && tape.shots[0].missile && !tape.discovered.empty(),
	             "clipped missile has no discovery map");
	OABattleFrame frame{};
	frame.size[0] = MAP.x;
	frame.size[1] = MAP.y;
	frame.size[2] = MAP.z;
	frame.discovered = tape.discovered.data();
	frame.shots = tape.shots.data();
	frame.shotCount = 1;
	GroundCamera camera{};
	camera.level = 1;
	GroundFx fx;
	// Heavy Launcher HE bounds, in texels.
	bool drawn = false;
	const auto prepare = [&](const char *, glm::vec3 head, glm::vec3)
	{
		const glm::vec3 half(.744f, 2.7324f, .744f);
		glm::mat4 place{{0, -1, 0, 0}, {1, 0, 0, 0}, {0, 0, -1 / 1.633f, 0}, {head, 1}};
		return Missile{place, {-half, half}, [&] { drawn = true; }};
	};
	battleShots(frame, camera, fx, prepare);
	TEST_REQUIRE(!drawn && fx.beams.size() == BEAM && fx.beams[0] == 25.25f &&
	                 fx.sprites.size() == SPRITE && fx.sprites[0] == 25.25f,
	             "missile extended into the hidden tile");
	if (!field.record(MAP.z, true))
		return false;
	TEST_REQUIRE(!tape.shots.empty() && !tape.shots[0].missile, "map reveal bypassed model bounds");

	// Pictures one texel apart. The first two colours both end inside the missile.
	missile->position.x = 1.5f;
	missile->spritePositions.clear();
	missile->projectile_sprites = {picture({255, 255, 255, 255}), picture({255, 255, 0, 255})};
	missile->projectile_sprites.insert(missile->projectile_sprites.end(), 5,
	                                   picture({255, 0, 0, 255}));
	for (int x = 36; x >= 30; x--)
		missile->spritePositions.push_back({x / TILE, 1.5f, .5f});
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 3 && !tape.discovered.empty(),
	             "expected three visible colours");
	frame.discovered = tape.discovered.data();
	frame.shots = tape.shots.data();
	frame.shotCount = int(tape.shots.size());
	GroundFx visible;
	battleShots(frame, camera, visible, prepare);
	TEST_REQUIRE(drawn && visible.beams.size() == BEAM && visible.beams[0] == 36 - 2.7324f &&
	                 visible.sprites.size() == SPRITE && visible.sprites[0] == visible.beams[0] &&
	                 visible.beams[4] == 30 && visible.beams[9] == 0,
	             "trail did not start at the exhaust in the third colour");
	// Turn sideways inside the body, then keep going parallel to the exhaust plane.
	OAShot bend[] = {{{35, 36, 10}, {36, 36, 10}, {}, 1, {}, 0, 0, "missile"},
	                 {{35, 38, 10}, {35, 36, 10}, {}, -1, {}, 0, 0, nullptr},
	                 {{35, 40, 10}, {35, 38, 10}, {}, -1, {}, 0, 0, nullptr}};
	auto bent = frame;
	bent.shots = bend;
	bent.shotCount = 3;
	GroundFx trail;
	battleShots(bent, camera, trail, prepare);
	TEST_REQUIRE(trail.beams.size() == 2 * BEAM && trail.beams[0] == 35 &&
	                 std::abs(trail.beams[1] - 36.744f) < .001f && trail.beams[5] == 38 &&
	                 trail.beams[BEAM + 1] == 38 && trail.beams[BEAM + 5] == 40,
	             "sharp bend lost the trail outside the missile");

	// Even when the entire trail is known, the nose can cross the next tile boundary.
	drawn = false;
	for (auto &part : tape.shots)
	{
		part.to[0] += 11;
		part.from[0] += 11;
	}
	tape.discovered[MAP.x + 2] = 0;
	GroundFx nose;
	battleShots(frame, camera, nose, prepare);
	TEST_REQUIRE(!drawn && nose.beams.size() == 3 * BEAM && nose.beams[0] == 47,
	             "missile nose crossed the discovery boundary");
	return true;
}

bool test_hit_shapes()
{
	for (auto [kind, mesh] :
	     {std::pair{OA_STUN, "arc"}, {OA_ENZYME, "drops"}, {OA_DEVASTATOR, "shield"}})
	{
		TEST_REQUIRE(impactShape(kind) && std::string(impactShape(kind)) == mesh,
		             "wrong mesh for {0}", int(kind));
		const auto hit = cloud(kind, 50);
		OABattleFrame frame{};
		frame.clouds = &hit;
		frame.cloudCount = 1;
		GroundCamera camera{};
		camera.level = 1;
		const auto fallback = effects({cloud(OA_IMPACT, 50)});
		TEST_REQUIRE(!fallback.sprites.empty() &&
		                 battleEffects(frame, camera).sprites == fallback.sprites,
		             "missing mesh lost the tinted impact for {0}", int(kind));
		const auto fx =
		    battleEffects(frame, camera, EffectCost::Full, [](const OACloud &) { return true; });
		TEST_REQUIRE(sprites(fx, FIRE).empty() &&
		                 fx.sprites.size() == (kind == OA_DEVASTATOR ? SPRITE : 0) &&
		                 sprites(fx, 5).size() == size_t(kind == OA_DEVASTATOR),
		             "wrong burst for {0}", int(kind));
		TEST_REQUIRE(fx.hitGlows.size() == (kind == OA_DEVASTATOR ? 0 : SPRITE) &&
		                 (fx.hitGlows.empty() || (fx.hitGlows[8] == GLOW && fx.hitGlows[7] > 0 &&
		                                          fx.hitGlows[4] == hit.color[0])),
		             "wrong backdrop for {0}", int(kind));
	}
	const auto dust = effects({cloud(OA_DUST, 50)});
	TEST_REQUIRE(sprites(dust, SMOKE).size() == 3 && dust.sprites.size() == 3 * SPRITE,
	             "broken wall must leave only dust");
	return true;
}

bool test_blast_layers()
{
	for (auto member : {&OABattleRendererV4::blastSize, &OABattleRendererV4::cloudSize,
	                    &OABattleRendererV4::shotSize})
	{
		auto bad = recorder;
		--(bad.*member);
		TEST_REQUIRE(!BattlePlugin::with(&bad, ""), "a mismatched effect layout was accepted");
	}
	Field field;
	auto &state = *field.state;
	state.damage_types["DAMAGETYPE_EXPLOSIVE"] = mksp<DamageType>();
	state.damage_types["DAMAGETYPE_EXPLOSIVE"]->explosive = true;
	// Extracted equipment and damage type both leave the explosion graphic empty.
	auto payload = [&](const char *id, int power, int depletion)
	{
		auto item = mksp<AEquipmentType>();
		item->damage_type = {&state, "DAMAGETYPE_EXPLOSIVE"};
		item->damage = power;
		item->explosion_depletion_rate = depletion;
		state.agent_equipment[id] = item;
		return item;
	};
	auto he = payload("AEQUIPMENTTYPE_HEAVY_LAUNCHER_HE_MISSILE", 90, 11);
	auto dimension = payload("AEQUIPMENTTYPE_DIMENSION_MISSILE", 110, 14);
	auto vortex = payload("AEQUIPMENTTYPE_VORTEX_MINE", 150, 19);
	auto detonate = [&](int x, const sp<AEquipmentType> &item)
	{
		field.battle->addExplosion(state, {x, 1, 0}, item->explosion_graphic, item->damage_type,
		                           item->damage, item->explosion_depletion_rate,
		                           field.battle->currentPlayer, {});
	};
	detonate(0, he);
	detonate(1, dimension);
	detonate(2, vortex);
	detonate(KNOWN, dimension);
	field.battle->placeDoodad({&state, FIREBALL.front()}, {3.5f, 1.5f, .5f});
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.blasts.size() == 3 && tape.blasts[0].look == OA_LAUNCHER &&
	                 tape.blasts[0].radius == 62 && tape.blasts[1].look == OA_DIMENSION &&
	                 tape.blasts[1].radius == 84 && tape.blasts[1].color[2] == 1 &&
	                 tape.blasts[2].look == OA_VORTEX && tape.blasts[2].radius == 72 &&
	                 tape.blasts[1].id != tape.blasts[2].id &&
	                 at(tape.blasts[2].position, {2.5f, 1.5f, .5f}) && tape.clouds.size() == 1,
	             "wrong blast for empty payload graphics");
	auto b = tape.blasts.back();
	field.battle->explosions.clear();
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.blasts.size() == 3 && tape.blasts.back().id == b.id,
	             "repeated frame replaced the blast");
	state.gameTime.addTicks(TICKS_PER_SECOND / 4);
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.blasts.back().id == b.id && tape.blasts.back().seconds == .25f,
	             "blast lost the game clock");
	field.battle->breaks.push_back({1,
	                                state.gameTime.getTicks(),
	                                "BATTLEMAPPART_01test_GD_1",
	                                {.5f, .5f, 0},
	                                Vec3<int>{2, 1, 0},
	                                false});
	for (int x : {0, 1, 2})
		field.know({x, 1, 0}, false);
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.breaks.size() == 1 && !tape.breaks.front().blasted &&
	                 tape.breaks.front().blast[0] == 0,
	             "debris disclosed the blast centre");
	TEST_REQUIRE(tape.blasts.empty() && tape.clouds.size() == 1, "a hidden centre escaped");
	if (!field.record(MAP.z, true))
		return false;
	TEST_REQUIRE(tape.blasts.empty(), "undiscovered centre sent with map reveal");
	// A mod can duplicate a signature. Two different blasts can also share a tile.
	while (!field.battle->doodads.empty())
		field.battle->doodads.front()->remove(state);
	payload("AEQUIPMENTTYPE_OTHER", 110, 14);
	detonate(3, dimension);
	field.know({2, 1, 0}, true);
	detonate(2, vortex);
	detonate(2, he);
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.blasts.size() == 3 &&
	                 std::all_of(tape.blasts.begin(), tape.blasts.end(),
	                             [](const OABlast &blast) { return blast.look == OA_LAUNCHER; }),
	             "ambiguous blasts must stay ordinary");
	OABattleFrame frame{};
	frame.blasts = &b;
	frame.blastCount = 1;
	GroundCamera camera{};
	camera.level = 9;
	b.seconds = .07f;
	const auto fresh = battleEffects(frame, camera);
	TEST_REQUIRE(sprites(fresh, GLOW).size() == 1, "missing flash");
	TEST_REQUIRE(sprites(fresh, 5).size() == 1, "missing shockwave");
	TEST_REQUIRE(sprites(fresh, FIRE).size() == 26, "missing rolling fire");
	TEST_REQUIRE(!fresh.beams.empty(), "missing sparks");
	b.seconds = .4f;
	const auto later = battleEffects(frame, camera);
	TEST_REQUIRE(sprites(later, SMOKE).size() == 22 && sprites(later, GLOW).empty(),
	             "missing smoke or lingering flash");
	b.look = OA_GAS;
	const auto gas = battleEffects(frame, camera);
	TEST_REQUIRE(gas.beams.empty() && gas.sprites.empty(), "gas must use its puff alone");
	return true;
}

bool test_scorches()
{
	Field field;
	auto &state = *field.state;
	state.damage_types["DAMAGETYPE_TEST"] = mksp<DamageType>();
	field.battle->addExplosion(state, {1, 1, 0}, {}, {&state, "DAMAGETYPE_TEST"}, 40, 10,
	                           field.battle->currentPlayer, {});
	settle(field, GAS[0], {.5f, 1.5f, .5f});
	auto fire = settle(field, GAS[1], {2.5f, 1.5f, .5f});
	state.hazard_types[fire->hazardType.id]->fire = true;
	// Spread on (1,3) and (2,3). Only the even tile should leave soot.
	for (float x : {1.5f, 2.5f})
		field.battle->placeDoodad({&state, "DOODAD_BATTLE_EXPLOSION_12"}, {x, 3.5f, .5f});
	if (!field.record() || !field.record())
		return false;
	auto marked = [](float x, float y, float radius)
	{
		return std::any_of(tape.scorches.begin(), tape.scorches.end(),
		                   [&](const OAScorch &m)
		                   {
			                   return m.position[0] == x && m.position[1] == y &&
			                          m.position[2] == 3 && m.radius == radius;
		                   });
	};
	TEST_REQUIRE(tape.scorches.size() == 3 && marked(36, 36, 38) && marked(60, 36, 28) &&
	                 marked(36, 84, 38),
	             "wrong centre, fire or alternating spread marks");
	field.battle->hazards.clear();
	while (!field.battle->doodads.empty())
		field.battle->doodads.front()->remove(state);
	state.gameTime.addTicks(6 * TICKS_PER_SECOND);
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.blasts.empty() && tape.clouds.empty() && tape.scorches.size() == 3,
	             "soot did not outlast its source");
	OABattleFrame frame{};
	frame.scorches = tape.scorches.data();
	frame.scorchCount = int(tape.scorches.size());
	GroundCamera camera{};
	camera.level = 1;
	const auto fx = battleEffects(frame, camera);
	TEST_REQUIRE(fx.scorch.size() == 12 && fx.scorch[2] == 3 && fx.burn.size() == 6 &&
	                 fx.burn[0] > 0 && fx.burn[1] == 0 && fx.sprites.empty() && fx.lights.empty(),
	             "cold soot on the floor only");
	field.know({1, 1, 0}, false);
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.scorches.size() == 2 && marked(60, 36, 28) && marked(36, 84, 38),
	             "mark revealed hidden blast");
	return true;
}

bool test_scorch_height()
{
	Field field;
	field.battle->placeDoodad({field.state.get(), FIREBALL.front()}, {1.5f, 1.5f, 1.5f});
	auto *tile = field.battle->map->getTile(1, 1, 1);
	tile->height = .5f;
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.scorches.size() == 1 && tape.scorches.front().position[2] == 30,
	             "soot was buried under the raised surface");
	tile->height = .075f;
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.scorches.size() == 1 && tape.scorches.front().position[2] == 23,
	             "the same tile kept a mark at its old height");
	return true;
}

bool test_scorch_limit()
{
	Field field;
	auto &battle = *field.battle;
	auto &state = *field.state;
	state.damage_types["DAMAGETYPE_TEST"] = mksp<DamageType>();
	auto centre = [&](Vec3<int> p)
	{
		battle.addExplosion(state, p, {}, {&state, "DAMAGETYPE_TEST"}, 40, 10, battle.currentPlayer,
		                    {});
	};
	// An odd centre, then all 48 even tiles. The first spread mark becomes a centre too.
	centre({1, 0, 0});
	battle.placeDoodad({&state, FIREBALL.front()}, {.5f, .5f, .5f});
	if (!field.record())
		return false;
	centre({0, 0, 0});
	for (int z = 0; z < MAP.z; z++)
		for (int y = 0; y < MAP.y; y++)
			for (int x = 0; x < MAP.x; x++)
			{
				field.know({x, y, z}, true);
				if ((x + y) % 2 == 0 && (x || y || z))
					battle.placeDoodad({&state, FIREBALL.front()}, {x + .5f, y + .5f, z + .5f});
			}
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.scorches.size() == 48 && tape.scorches[0].position[0] == 36 &&
	                 tape.scorches[1].position[0] == 12 && tape.scorches[2].position[0] == 108,
	             "expected the oldest spread mark to go before either centre");
	return true;
}

bool test_blast_room_and_cost()
{
	OABattleFrame frame{};
	frame.size[0] = frame.size[1] = 3;
	frame.size[2] = 2;
	OABattlePart sides[] = {
	    {1, 1, 1, OA_GROUND, 1}, {2, 1, 0, OA_LEFT_WALL, 1}, {1, 1, 0, OA_RIGHT_WALL, 1}};
	frame.parts = sides;
	frame.partCount = 3;
	OABlast b{7, OA_LAUNCHER, {36, 36, 10}, 62, {1, .5f, .2f}, .25f};
	frame.blasts = &b;
	frame.blastCount = 1;
	OALight lights[8]{};
	frame.lights = lights;
	frame.lightCount = 8;
	GroundCamera camera{};
	camera.level = 2;
	camera.yaw = -.7;
	const auto fx = battleEffects(frame, camera);
	TEST_REQUIRE(!fx.sprites.empty(), "room hid the whole blast");
	for (size_t i = 0; i < fx.sprites.size(); i += SPRITE)
	{
		const auto *s = fx.sprites.data() + i;
		TEST_REQUIRE(s[0] < 48 && s[1] > 24 && s[2] < 20 && s[11] == 46 && s[12] == 26 &&
		                 s[13] == 18,
		             "a sprite crossed the wall or roof");
	}
	for (size_t i = 0; i < fx.beams.size(); i += BEAM)
		for (int j : {0, 4})
			TEST_REQUIRE(fx.beams[i + j] < 48 && fx.beams[i + j + 1] > 24 &&
			                 fx.beams[i + j + 2] < 20,
			             "spark escaped room");
	frame.partCount = 0;
	const auto open = battleEffects(frame, camera);
	TEST_REQUIRE(open.sprites[13] > 1000 && open.beams.size() > fx.beams.size(),
	             "opening a room did not release its sparks");
	uint8_t known[18]{};
	known[4] = known[5] = known[7] = known[1] = known[3] = 1;
	frame.discovered = known;
	const auto corner = battleEffects(frame, camera);
	for (size_t i = 0; i < corner.sprites.size(); i += SPRITE)
	{
		const auto *s = corner.sprites.data() + i;
		TEST_REQUIRE((s[0] >= 24 && s[0] < 48) || (s[1] >= 24 && s[1] < 48),
		             "puff moved into an unknown corner");
	}
	frame.discovered = nullptr;
	for (float age : {.07f, .4f})
	{
		b.seconds = age;
		const auto full = battleEffects(frame, camera),
		           less = battleEffects(frame, camera, EffectCost::LessSmoke),
		           low = battleEffects(frame, camera, EffectCost::Low);
		TEST_REQUIRE(full.lights.size() == 32 && less.lights.size() == 32 &&
		                 low.lights.size() == 16,
		             "wrong light budget");
		TEST_REQUIRE(less.sprites == low.sprites && full.beams == low.beams,
		             "light limit changed particle timing");
		if (age < .1f)
			TEST_REQUIRE(full.sprites == low.sprites && sprites(low, GLOW).size() == 1,
			             "flash missing or retimed");
		else
			TEST_REQUIRE(sprites(low, SMOKE).size() < sprites(full, SMOKE).size() &&
			                 sprites(low, FIRE).size() == sprites(full, FIRE).size(),
			             "smoke must go first");
	}
	return true;
}

bool test_lone_impact_keeps_its_look()
{
	for (const bool crowded : {false, true})
	{
		std::vector<OACloud> clouds{cloud(OA_BLAST, 50)};
		if (crowded)
		{
			// A shield that breaks under a hit, and a fireball next door.
			clouds.push_back(cloud(OA_BLAST, 50));
			clouds.push_back(cloud(OA_FIREBALL, 55));
			clouds.push_back(cloud(OA_FIREBALL, 45));
		}
		const auto fx = effects(clouds);
		const auto flames = sprites(fx, FIRE);
		TEST_REQUIRE(flames.size() >= 6, "{0} flames", flames.size());
		for (int i = 0; i < 6; i++)
		{
			const float *flame = flames[i];
			TEST_REQUIRE(std::abs(flame[SIZE] - 10) < .001f, "crowded {0}: a flame of size {1}",
			             crowded, flame[SIZE]);
			TEST_REQUIRE(std::abs(flame[BLUE] - 1) < .001f && std::abs(flame[RED] - .2f) < .001f,
			             "crowded {0}: the colour is {1} {2} {3}", crowded, flame[RED],
			             flame[GREEN], flame[BLUE]);
		}
	}
	return true;
}

// The tiles of a fireball reach each other and dim each other, the same in any order. One that
// burns alone is not dimmed.
bool test_fireball_tiles_burn_as_one()
{
	const auto alone = effects({cloud(OA_FIREBALL, 50)});
	const auto lone = sprites(alone, FIRE);
	TEST_REQUIRE(lone.size() == 6, "{0} flames", lone.size());
	TEST_REQUIRE(std::abs(lone[0][SIZE] - 11.5f) < .001f, "a flame of size {0}", lone[0][SIZE]);
	TEST_REQUIRE(std::abs(lone[0][BLUE] - 1) < .001f, "a tile alone is dimmed to {0}",
	             lone[0][BLUE]);
	std::vector<OACloud> row{cloud(OA_FIREBALL, 30), cloud(OA_FIREBALL, 50), cloud(OA_FIREBALL, 70),
	                         cloud(OA_FIREBALL, 500)};
	// Smoke and a hit between them change nothing.
	row.push_back(cloud(OA_SMOKE, 50));
	row.push_back(cloud(OA_BLAST, 50));
	const auto forward = effects(row);
	auto blues = [](const GroundFx &fx)
	{
		std::vector<float> all;
		for (const float *flame : sprites(fx, FIRE))
			if (std::abs(flame[SIZE] - 11.5f) < .001f)
				all.push_back(flame[BLUE]);
		std::sort(all.begin(), all.end());
		return all;
	};
	std::reverse(row.begin(), row.end());
	const auto there = blues(forward), back = blues(effects(row));
	TEST_REQUIRE(there.size() == 24, "{0} flames of four tiles", there.size());
	for (size_t i = 0; i < there.size(); i++)
		TEST_REQUIRE(std::abs(there[i] - back[i]) < .0001f, "the order of the tiles shows");
	// The middle one is the dimmest, the far one as bright as a tile alone.
	TEST_REQUIRE(there.front() < there[6] - .01f && there[6] < .99f,
	             "tiles that overlap are not dimmed: {0} {1}", there.front(), there[6]);
	TEST_REQUIRE(std::abs(there.back() - 1) < .001f, "a far tile is dimmed to {0}", there.back());
	return true;
}

// The classic frames of an impact stay bright for most of its life and say themselves how
// bright and how wide they are. The renderer takes nothing off that until the very end.
bool test_impact_is_as_bright_as_its_picture()
{
	const auto hit = effects({cloud(OA_IMPACT, 50, 10, .6f)});
	const auto stars = sprites(hit, 3);
	TEST_REQUIRE(stars.size() == 1 && stars[0][ALPHA] == 1 && sprites(hit, FIRE).empty(),
	             "a hit must keep its own brightness without a fireball");
	for (const int kind : {OA_FIREBALL, OA_BLAST})
	{
		const auto first = effects({cloud(kind, 50, 10, 0)}),
		           later = effects({cloud(kind, 50, 10, .6f)}),
		           last = effects({cloud(kind, 50, 10, .99f)});
		const auto fresh = sprites(first, FIRE), grown = sprites(later, FIRE),
		           over = sprites(last, FIRE);
		TEST_REQUIRE(fresh.size() == 6 && grown.size() == 6 && over.size() == 6,
		             "kind {0}: flames are missing", kind);
		TEST_REQUIRE(std::abs(fresh[0][ALPHA] - .8f) < .001f, "kind {0}: starts at alpha {1}", kind,
		             fresh[0][ALPHA]);
		for (const int value : {RED, GREEN, BLUE, ALPHA, SIZE})
			TEST_REQUIRE(std::abs(fresh[0][value] - grown[0][value]) < .001f,
			             "kind {0}: number {1} of a flame goes from {2} to {3} by age alone", kind,
			             value, fresh[0][value], grown[0][value]);
		TEST_REQUIRE(over[0][ALPHA] < .1f, "kind {0}: the last flame pops at alpha {1}", kind,
		             over[0][ALPHA]);
	}
	return true;
}

// A shield that breaks is arcs around a ball, in its own colour, and no fire.
bool test_shield_is_no_fire()
{
	const auto fx = effects({cloud(OA_SHIELD, 50)});
	TEST_REQUIRE(sprites(fx, FIRE).empty() && sprites(fx, SMOKE).empty(), "a shield that burns");
	const auto balls = sprites(fx, 9);
	TEST_REQUIRE(balls.size() == 1 && balls[0][SIZE] > 10 && balls[0][BLUE] == 1,
	             "{0} balls for a shield", balls.size());
	TEST_REQUIRE(finite(effects({cloud(OA_SHIELD, 50, 0)})), "a number that is none");
	return true;
}

// Pictures with nothing in them, two on one spot: nothing to draw and no bad numbers.
bool test_empty_fireball_is_harmless()
{
	for (const int kind : {OA_FIREBALL, OA_BLAST})
	{
		const auto fx = effects({cloud(kind, 50, 0), cloud(kind, 50, 0), cloud(kind, 50)});
		TEST_REQUIRE(finite(fx), "kind {0}: a number that is none", kind);
		TEST_REQUIRE(sprites(fx, FIRE).size() == 6, "kind {0}: {1} flames for one fire", kind,
		             sprites(fx, FIRE).size());
	}
	return true;
}

OAShot stretch(float from, float to, float width)
{
	OAShot s{};
	s.from[0] = from;
	s.to[0] = to;
	s.color[0] = 1;
	s.width = width;
	return s;
}

// One tracer for each projectile: a glow on its head, an even line, a point at its tail. A
// projectile that begins where another ends is not its tail.
bool test_tracer_is_one_line()
{
	const auto fx = effects({}, {stretch(40, 50, .8f), stretch(30, 40, -.4f), stretch(10, 30, -.4f),
	                             stretch(0, 10, .8f)});
	TEST_REQUIRE(fx.beams.size() == 4 * BEAM, "{0} numbers for four beams", fx.beams.size());
	const float even = 1, pointed = 0, styles[]{even, even, pointed, pointed};
	for (int i = 0; i < 4; i++)
	{
		const float *beam = &fx.beams[i * BEAM];
		TEST_REQUIRE(beam[7] == styles[i], "beam {0} has style {1}", i, beam[7]);
		TEST_REQUIRE(beam[3] > 0, "beam {0} has width {1}", i, beam[3]);
		// The round end is the head.
		TEST_REQUIRE(beam[0] > beam[4], "beam {0} points the wrong way", i);
	}
	TEST_REQUIRE(sprites(fx, GLOW).size() == 2, "{0} glows for two projectiles",
	             sprites(fx, GLOW).size());
	// Heads alone, on one spot.
	const auto heads = effects({}, {stretch(5, 5, .8f), stretch(5, 5, .8f)});
	TEST_REQUIRE(heads.beams.empty() && sprites(heads, GLOW).size() == 2,
	             "two heads alone give {0} beams and {1} glows", heads.beams.size() / BEAM,
	             sprites(heads, GLOW).size());
	return true;
}

bool test_firing_flash()
{
	OABattleUnit unit{};
	unit.hasMuzzle = 1;
	unit.muzzle[0] = 37;
	unit.muzzle[1] = 28;
	unit.muzzle[2] = 9;
	OAShot shot = stretch(40, 50, 1);
	shot.release.firer = 1;
	OABattleFrame frame{};
	frame.units = &unit;
	frame.shots = &shot;
	frame.unitCount = frame.shotCount = 1;
	GroundCamera camera{};
	camera.level = 1;
	for (int hand : {OA_AT_EASE, OA_AIMING, OA_FIRING})
	{
		unit.hand = unit.nextHand = hand;
		GroundFx fx;
		battleShots(frame, camera, fx);
		const auto flash = sprites(fx, 3);
		TEST_REQUIRE(flash.size() == size_t(hand == OA_FIRING), "wrong muzzle flash for hand {0}",
		             hand);
		if (!flash.empty())
			TEST_REQUIRE(std::equal(unit.muzzle, unit.muzzle + 3, flash.front()),
			             "flash missed posed muzzle");
	}
	shot.seconds = .08f;
	GroundFx late;
	battleShots(frame, camera, late);
	TEST_REQUIRE(sprites(late, 3).empty(), "the flash followed an old projectile");
	return true;
}

// The same path that trims energy trails must keep a solid round short, even after
// displacing it from the centre of the firer to the saved socket.
bool test_round_from_muzzle()
{
	Field field;
	auto shot = field.shoot(row({2.5f, 1.5f, .5f}, 13), tracer());
	shot->firingPayload = "AEQUIPMENTTYPE_AUTO_CANNON_AP_CLIP";
	shot->firingWeapon = "AEQUIPMENTTYPE_AUTO_CANNON";
	shot->launchPosition = shot->spritePositions.back();
	shot->targetPosition = {4.f, 1.5f, .5f};
	shot->launch.tipKnown = true;
	shot->launch.tip = shot->launchPosition + Vec3<float>{0, .5f, 0};
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 1 && tape.shots.front().tracer == 8 && tape.lights.empty(),
	             "a cannon round must have one short tracer without a beam light");
	const auto fx = effects({}, tape.shots);
	TEST_REQUIRE(fx.beams.size() == BEAM && std::abs(fx.beams[1] - 42) < .01f,
	             "the head halfway to the original path must retain half the muzzle offset");
	const float dx = fx.beams[0] - fx.beams[4], dy = fx.beams[1] - fx.beams[5];
	TEST_REQUIRE(std::abs(std::hypot(dx, dy) - 8) < .01f, "the tracer must stop at eight texels");
	// Both endpoints of the shifted line are known. Its middle cuts the corner of (2,2).
	OAShot shifted{
	    {36, 36, 10}, {60, 36, 10}, {1, 0, 0}, 1, {0, {36, 36, 10}, {36, 54, 10}, 1}, 0, 0};
	OABattleFrame frame{};
	frame.size[0] = frame.size[1] = 3;
	frame.size[2] = 1;
	frame.shots = &shifted;
	frame.shotCount = 1;
	uint8_t discovered[]{1, 1, 1, 1, 1, 1, 1, 1, 0};
	frame.discovered = discovered;
	GroundCamera camera{};
	camera.level = 1;
	GroundFx hidden;
	battleShots(frame, camera, hidden);
	TEST_REQUIRE(hidden.beams.empty(), "a displaced shot crossed an unknown corner");
	discovered[8] = 1;
	GroundFx visible;
	battleShots(frame, camera, visible);
	TEST_REQUIRE(visible.beams.size() == BEAM, "a displaced shot stayed hidden after discovery");
	field.know({1, 1, 0}, false);
	if (!field.record())
		return false;
	TEST_REQUIRE(tape.shots.size() == 1 && !tape.shots.front().release.tipKnown &&
	                 tape.shots.front().from[0] >= 2 * TILE,
	             "a clipped round must not reach back to a hidden muzzle");
	return true;
}

// Smoke and gas do not glow, and settle no thicker than lets a soldier show through.
bool test_smoke_is_no_fire()
{
	const auto fx = effects({cloud(OA_SMOKE, 50)});
	TEST_REQUIRE(sprites(fx, FIRE).empty() && sprites(fx, GLOW).empty(), "smoke that burns");
	const auto puffs = sprites(fx, SMOKE);
	TEST_REQUIRE(puffs.size() == 3, "{0} puffs", puffs.size());
	for (const float *puff : puffs)
		TEST_REQUIRE(puff[ALPHA] > .25f && puff[ALPHA] < .45f && puff[10] == 0,
		             "a puff of alpha {0}", puff[ALPHA]);
	return true;
}

bool test_short_beam()
{
	Field field;
	const Vec3<float> hit{2.5f, 1.5f, .5f};
	auto shot = field.shoot(row(hit, 13), tracer());
	shot->firingWeapon = "AEQUIPMENTTYPE_LASER";
	shot->targetPosition = hit;
	shot->launchPosition = shot->spritePositions.back();
	shot->launch.tipKnown = true;
	shot->launch.tip = shot->launchPosition + Vec3<float>{0, .25f, 0};
	if (!field.record())
		return false;
	const auto fx = effects({}, tape.shots);
	TEST_REQUIRE(!fx.beams.empty(), "no beam");
	const auto &b = fx.beams;
	TEST_REQUIRE(std::abs(b[0] - 60) < .001f && std::abs(b[1] - 36) < .001f &&
	                 std::abs(b[b.size() - BEAM + 5] - 42) < .001f,
	             "beam should run from the barrel at y=42 to the hit at y=36, got {0}", b[1]);
	return true;
}

bool test_targeting()
{
	struct View : TileView
	{
		using TileView::dpySize;
		using TileView::drawLink;
		using TileView::orbit;
		using TileView::pathAnchor;
		using TileView::pathIconPosition;
		using TileView::scene3d;
		using TileView::sceneTile;
		using TileView::TileView;
		using TileView::vehicleAnchor;
		void render() override {}
	};
	Field field;
	auto &map = *field.battle->map;
	View view(map, {48, 24, 40}, {8, 8}, TileViewMode::Strategy);
	view.dpySize = {960, 540};
	view.centerPos = {3, 2, 1};
	Screen screen;
	const Vec3<int> tile{5, 2, 1};
	map.getTile(tile)->height = .25f;
	map.getTile(4, 1, 1)->height = .75f;
	const Vec3<float> soldier{1.875f, 1.125f, .875f};
	const auto floor = view.pathAnchor(tile, false);
	view.drawLink(screen, floor, soldier, {255, 255, 0});
	TEST_REQUIRE(screen.start == Vec2<float>(500, 274) && screen.end == Vec2<float>(471, 263),
	             "map line at {0} to {1}", screen.start, screen.end);
	TEST_REQUIRE(view.pathAnchor(tile, true) == Vec3<float>(5, 2, 1.75f),
	             "wrong large unit footprint");
	Vehicle craft;
	craft.hasStepStart = true;
	craft.stepStartPosition = {1, 1, 1};
	craft.position = {2, 1.5f, 1.5f};
	map.stepFraction = .25f;
	const auto hull = view.vehicleAnchor(craft);
	view.drawLink(screen, hull, floor, {150, 250, 20});
	TEST_REQUIRE(screen.start == Vec2<float>(466, 263), "craft at {0}", screen.start);
	view.setViewMode(TileViewMode::Isometric);
	const Vec2<float> ring{24, 48};
	TEST_REQUIRE(view.pathIconPosition(tile, false) + ring == Vec2<float>(528, 296),
	             "Classic ring misses the stair");
	view.scene3d = true;
	for (const auto camera : {Vec3<double>{45, 30, 1}, {117, 18, 3}, {238, 71, .75}})
	{
		view.orbit.yaw = camera.x;
		view.orbit.pitch = camera.y;
		view.orbit.scale = camera.z * std::sqrt(2.);
		const double yaw = glm::radians(camera.x), pitch = glm::radians(camera.y);
		for (bool battle : {false, true})
		{
			// Independent shader math. A battle floor is 20 map texels, not 40.
			view.sceneTile = battle ? Vec3<double>{24, 24, 40} : Vec3<double>{32, 32, 16};
			auto project = [&](Vec3<double> at)
			{
				auto d = at - Vec3<double>(view.centerPos);
				d *= battle ? Vec3<double>{24, 24, 20} : Vec3<double>{32, 32, 16};
				const double up = battle ? 2.30940108 : std::sqrt(2. / 3.);
				const double xy = battle ? 1.41421356 : 1.;
				const double zoom = battle ? camera.z : camera.z * std::sqrt(2.);
				return Vec2<float>{480 + zoom * xy * (d.x * std::sin(yaw) - d.y * std::cos(yaw)),
				                   270 + zoom * (xy * (d.x * std::cos(yaw) + d.y * std::sin(yaw)) *
				                                     std::sin(pitch) -
				                                 up * d.z * std::cos(pitch))};
			};
			view.drawLink(screen, battle ? soldier : hull, floor, {255, 0, 0});
			const auto source = project(battle ? soldier : Vec3<float>{1.25f, 1.125f, 1.125f});
			const auto target = project({5.5, 2.5, 1.25});
			TEST_REQUIRE(glm::distance(screen.start, source) < .001f &&
			                 glm::distance(screen.end, target) < .001f,
			             "yaw {0} got {1} -> {2}, expected {3} -> {4}", camera.x, screen.start,
			             screen.end, source, target);
			if (battle)
				TEST_REQUIRE(glm::distance(view.pathIconPosition(tile, false) + ring, target) <
				                 .001f,
				             "yaw {0} ring misses the stair", camera.x);
		}
	}
	return true;
}

bool test_strategy_stops_orbit()
{
	struct View : TileView
	{
		using TileView::orbitKeys;
		using TileView::TileView;
		void render() override {}
	};
	Field field;
	View view(*field.battle->map, {48, 24, 40}, {8, 8}, TileViewMode::Isometric);
	view.orbitKeys = {-1, 1};
	view.setViewMode(TileViewMode::Strategy);
	view.setViewMode(TileViewMode::Isometric);
	TEST_REQUIRE(view.orbitKeys == Vec2<int>(0, 0), "Strategy left yaw or pitch held");
	return true;
}

bool test_uploaded_coats()
{
	GroundMesh map;
	map.pictureLayers = 1;
	map.pictures.push_back({0, 0, 0, 1, {1, 2, 3, 4}, {5, 6, 7, 8}});
	map.coat.resize(2);
	map.vertices.resize(8);
	map.releaseCoats();
	TEST_REQUIRE(!map.pictures.capacity() && !map.coat.capacity(),
	             "Upload buffers still allocated");
	TEST_REQUIRE(map.pictureLayers == 1 && map.vertices.size() == 8, "Lost live mesh data");
	return true;
}

} // namespace

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}
	applyDeterministicTestConfig();
	Framework fw("OpenApoc", false);
	return runTestSuite({
	    {"missile_exhaust", test_missile_exhaust},
	    {"hit_shapes", test_hit_shapes},
	    {"blast_room_and_cost", test_blast_room_and_cost},
	    {"scorches", test_scorches},
	    {"scorch_height", test_scorch_height},
	    {"scorch_limit", test_scorch_limit},
	    {"blast_layers", test_blast_layers},
	    {"targeting", test_targeting},
	    {"short_beam", test_short_beam},
	    {"strategy_stops_orbit", test_strategy_stops_orbit},
	    {"uploaded_coats", test_uploaded_coats},
	    {"impacts_arrive_as_their_kind", test_impacts_arrive_as_their_kind},
	    {"settled_gas_replaces_the_puff", test_settled_gas_replaces_the_puff},
	    {"two_explosions_on_one_tile", test_two_explosions_on_one_tile},
	    {"gas_grenade_does_not_flash", test_gas_grenade_does_not_flash},
	    {"empty_picture_is_no_impact", test_empty_picture_is_no_impact},
	    {"shot_keeps_its_colours", test_shot_keeps_its_colours},
	    {"shot_of_one_colour_stays_whole", test_shot_of_one_colour_stays_whole},
	    {"shot_has_four_stretches_at_most", test_shot_has_four_stretches_at_most},
	    {"shot_ends_at_the_unknown", test_shot_ends_at_the_unknown},
	    {"single_picture_keeps_its_colour", test_single_picture_keeps_its_colour},
	    {"shots_from_one_place_stay_apart", test_shots_from_one_place_stay_apart},
	    {"shot_is_gone_once_it_is_out_of_sight", test_shot_is_gone_once_it_is_out_of_sight},
	    {"shot_does_not_cut_an_unknown_corner", test_shot_does_not_cut_an_unknown_corner},
	    {"short_shot_crosses_a_corner", test_short_shot_crosses_a_corner},
	    {"light_stays_inside_a_bend", test_light_stays_inside_a_bend},
	    {"shot_stays_on_the_floors_shown", test_shot_stays_on_the_floors_shown},
	    {"missile_ends_with_its_pictures", test_missile_ends_with_its_pictures},
	    {"lone_impact_keeps_its_look", test_lone_impact_keeps_its_look},
	    {"fireball_tiles_burn_as_one", test_fireball_tiles_burn_as_one},
	    {"impact_is_as_bright_as_its_picture", test_impact_is_as_bright_as_its_picture},
	    {"shield_is_no_fire", test_shield_is_no_fire},
	    {"empty_fireball_is_harmless", test_empty_fireball_is_harmless},
	    {"tracer_is_one_line", test_tracer_is_one_line},
	    {"firing_flash", test_firing_flash},
	    {"round_from_muzzle", test_round_from_muzzle},
	    {"smoke_is_no_fire", test_smoke_is_no_fire},
	});
}
