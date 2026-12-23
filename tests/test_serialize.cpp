#include "framework/configfile.h"
#include "framework/filesystem.h"
#include "framework/framework.h"
#include "framework/logger.h"
#include "framework/serialization/providers/filedataprovider.h"
#include "framework/serialization/serialize.h"
#include "game/state/gamestate.h"
#include "game/state/gamestate_serialize.h"
#include "game/state/gamestateintrospect.h"
#include "game/state/savemanager.h"
#include "tests/test_helpers.h"
#include <csignal>
#include <iostream>
#include <sstream>
#include <sys/resource.h>
#include <thread>
#include <unistd.h>

namespace OpenApoc
{
bool test_unpacked_save()
{
	const auto dir = fs::temp_directory_path() / format("openapoc-unpacked-{0}", getpid());
	TEST_REQUIRE(fs::create_directory(dir), "Failed to create test directory");
	struct Cleanup
	{
		fs::path path;
		~Cleanup()
		{
			std::error_code ignored;
			fs::remove_all(path, ignored);
		}
	} cleanup{dir};

	const auto path = dir.string();
	GameState state;
	state.difficulty = 3;
	TEST_CHECK(!state.loadGame(path), "Loaded a directory without gamestate.xml");
	FileDataProvider files;
	TEST_REQUIRE(files.openArchive(path, true), "Failed to open unpacked archive");
	for (const auto *xml :
	     {"", "<wrong/>", "<gamestate/><wrong/>", "<gamestate/>junk", "<gamestate>"})
	{
		TEST_REQUIRE(files.saveDocument("gamestate.xml", xml), "Failed to write test XML");
		TEST_CHECK(!state.loadGame(path), "Loaded invalid gamestate.xml: {0}", xml);
	}
	auto malformed = SerializationArchive::readArchive(path);
	TEST_REQUIRE(malformed, "Failed to open malformed fixture");
	TEST_CHECK(!malformed->getRoot("", "gamestate") && !malformed->getRoot("", "gamestate"),
	           "Reused a partially parsed root");
	TEST_REQUIRE(files.saveDocument("gamestate.xml", "<gamestate/>"), "Failed to write patch");
	TEST_CHECK(state.loadGame(path) && state.difficulty == 3, "Empty patch changed the state");
	const auto blocked = (dir / "gamestate.xml" / "save").string();
	for (bool pack : {false, true})
	{
		TEST_CHECK(!state.saveGame(blocked, pack), "Created a save beneath a regular file");
	}

	fs::remove(dir / "gamestate.xml");
	fs::create_directory(dir / "gamestate.xml");
	TEST_CHECK(!state.loadGame(path), "Read gamestate.xml from a directory");
	TEST_CHECK(!files.saveDocument("gamestate.xml", "data"), "Wrote a document to a directory");
	TEST_CHECK(!state.saveGame(path, false), "Ignored unpacked save failure");
	GameState reference;
	TEST_CHECK(!state.saveGameDelta(path, reference, false), "Ignored delta save failure");
	TEST_CHECK(!state.saveGame(path, true), "Ignored packed save open failure");
#ifdef __linux__
	if (fs::is_character_file("/dev/full"))
	{
		FileDataProvider full;
		TEST_REQUIRE(full.openArchive("/dev", true), "Failed to open /dev");
		TEST_CHECK(!full.saveDocument("full", "data"), "Ignored buffered write failure");
	}
#endif

	const auto slot = (dir / "slot.save").string();
	TEST_REQUIRE(state.saveGame(slot, false), "Failed to save unpacked state");
	GameState loaded;
	TEST_REQUIRE(loaded.loadGame(slot) && compare(loaded, state), "Unpacked roundtrip failed");
	auto replacement = SerializationArchive::createArchive();
	replacement->newRoot("", "gamestate");
	// The first document is a file, so it can't also be the second document's parent.
	replacement->newRoot("gamestate.xml/", "nested");
	TEST_CHECK(!writeArchiveWithBackup(replacement.get(), slot, false), "Accepted a partial save");
	GameState restored;
	TEST_CHECK(restored.loadGame(slot) && compare(restored, state),
	           "Failed overwrite lost the previous save");
	for (bool pack : {true, true, false})
	{
		auto archive = SerializationArchive::createArchive();
		state.difficulty--;
		TEST_REQUIRE(state.serialize(archive.get()) &&
		                 writeArchiveWithBackup(archive.get(), slot, pack),
		             "Failed to replace the existing save");
		GameState updated;
		TEST_CHECK(updated.loadGame(slot) && compare(updated, state),
		           "Loaded stale data after overwrite");
	}
	for (const auto &entry : fs::directory_iterator(dir))
	{
		TEST_CHECK(entry.path() == slot || entry.path() == dir / "gamestate.xml",
		           "Left a temporary save: {0}", entry.path().string());
	}
	return true;
}

bool test_harness_save()
{
	const auto dir = fs::temp_directory_path() / format("openapoc-harness-save-{0}", getpid());
	TEST_REQUIRE(fs::create_directory(dir), "Failed to create test directory");
	struct Cleanup
	{
		fs::path path;
		~Cleanup()
		{
			std::error_code ignored;
			fs::remove_all(path, ignored);
		}
	} cleanup{dir};

	const auto slot = (dir / "checkpoint.save").string();
	GameState state;
	for (int difficulty : {3, 2})
	{
		state.difficulty = difficulty;
		TEST_REQUIRE(introspectGameState(state, "save " + slot) == "saved=" + slot,
		             "Harness save failed");
		GameState loaded;
		TEST_CHECK(loaded.loadGame(slot) && compare(loaded, state), "Harness save loaded wrong");
	}

	// Cut the next save off after its first bytes, as a full disk would
	rlimit previous;
	TEST_REQUIRE(getrlimit(RLIMIT_FSIZE, &previous) == 0, "Failed to read the file size limit");
	auto limit = previous;
	limit.rlim_cur = 64;
	const auto handler = std::signal(SIGXFSZ, SIG_IGN);
	TEST_REQUIRE(setrlimit(RLIMIT_FSIZE, &limit) == 0, "Failed to limit the file size");
	GameState next;
	next.difficulty = 1;
	const auto reply = introspectGameState(next, "save " + slot);
	setrlimit(RLIMIT_FSIZE, &previous);
	std::signal(SIGXFSZ, handler);
	TEST_CHECK(reply.empty(), "Reported a cut off save as saved");
	GameState kept;
	TEST_CHECK(kept.loadGame(slot) && compare(kept, state), "Failed save lost the previous one");

	TEST_CHECK(introspectGameState(state, "save " + dir.string()).empty() && fs::exists(slot),
	           "Replaced a directory with a save");
	for (const auto &entry : fs::directory_iterator(dir))
	{
		TEST_CHECK(entry.path() == slot, "Left a temporary save: {0}", entry.path().string());
	}
	return true;
}

bool test_link_cost_save()
{
	const auto dir = fs::temp_directory_path() / format("openapoc-link-cost-{0}", getpid());
	TEST_REQUIRE(fs::create_directory(dir), "Failed to create test directory");
	struct Cleanup
	{
		fs::path path;
		~Cleanup()
		{
			std::error_code ignored;
			fs::remove_all(path, ignored);
		}
	} cleanup{dir};
	const auto path = dir.string();

	using LinkCost = std::map<BattleUnitType, std::vector<int>>;
	const auto load = [&path](LinkCost &linkCost)
	{
		GameState state;
		const bool loaded = state.loadGame(path) && state.current_battle;
		if (loaded)
		{
			linkCost = state.current_battle->linkCost;
		}
		// Destroying a state ends its battle, which needs more than these saves hold
		state.current_battle = nullptr;
		return loaded;
	};

	// As many values as a base defense, with both ends of the grid and neighbours that differ
	LinkCost saved;
	auto &grid = saved[BattleUnitType::SmallWalker];
	grid.assign(1228 * 1228, -1);
	grid.front() = 0;
	grid[1229] = 12;
	grid[1230] = 56;
	grid.back() = 7;
	saved[BattleUnitType::LargeFlyer] = {-1, 3, 3, -1};
	saved[BattleUnitType::LargeWalker] = {};
	GameState state;
	state.current_battle = mksp<Battle>();
	state.current_battle->linkCost = saved;
	const bool written = state.saveGame(path, false);
	state.current_battle = nullptr;
	TEST_REQUIRE(written, "Failed to save link costs");
	TEST_CHECK(fs::file_size(dir / "gamestate" / "current_battle.xml") < 10000,
	           "Wrote a node per link cost");
	LinkCost loaded;
	TEST_CHECK(load(loaded) && loaded == saved, "Link costs changed over a save");

	FileDataProvider files;
	TEST_REQUIRE(files.openArchive(path, true), "Failed to open unpacked archive");
	const auto writeCosts = [&files](const UString &entry)
	{
		return files.saveDocument("gamestate/current_battle.xml",
		                          "<current_battle><linkCost><entry>" + entry +
		                              "</entry></linkCost></current_battle>");
	};
	// Older saves have a node per value
	TEST_REQUIRE(writeCosts("<key>SmallFlyer</key><value><entry>-1</entry><entry>5</entry>"
	                        "<entry>5</entry><sizeHint>3</sizeHint></value>"),
	             "Failed to write older link costs");
	LinkCost older;
	TEST_CHECK(load(older) && older == LinkCost({{BattleUnitType::SmallFlyer, {-1, 5, 5}}}),
	           "Loaded wrong older link costs");
	for (const auto *runs : {"-1", "-1 2 3", "-1 0", "-1 -2", "x 2", "1 2x", "1  2"})
	{
		TEST_REQUIRE(writeCosts(format("<type>SmallFlyer</type><runs>{0}</runs>", runs)),
		             "Failed to write invalid link costs");
		LinkCost broken;
		TEST_CHECK(!load(broken), "Loaded invalid link costs: {0}", runs);
	}
	return true;
}
} // namespace OpenApoc

bool test_gamestate_serialization_roundtrip(OpenApoc::sp<OpenApoc::GameState> state,
                                            OpenApoc::UString save_name)
{
	if (!state->saveGame(save_name))
	{

		LogWarning("Failed to save packed gamestate");
		return false;
	}

	auto read_gamestate = OpenApoc::mksp<OpenApoc::GameState>();
	if (!read_gamestate->loadGame(save_name))
	{
		LogWarning("Failed to load packed gamestate");
		return false;
	}

	// Disabled from 2017 (d55b7216) as unreliable. The flake was ctest -j processes sharing one
	// temp file - the name used only the thread id, which repeats across processes - not the
	// comparison itself.
	if (!OpenApoc::compare(*state, *read_gamestate))
	{
		LogWarning("Gamestate changed over serialization");

		return false;
	}
	return true;
}

bool test_gamestate_serialization(OpenApoc::sp<OpenApoc::GameState> state)
{

	std::stringstream ss;
	ss << "openapoc_test_serialize-" << getpid() << "-" << std::this_thread::get_id();
	auto tempPath = fs::temp_directory_path() / ss.str();
	OpenApoc::UString pathString(tempPath.string());
	LogInfo("Writing temp state to \"{0}\"", pathString);
	if (!test_gamestate_serialization_roundtrip(state, pathString))
	{
		LogWarning("Packed save test failed");
		return false;
	}

	fs::remove(tempPath);

	return true;
}

int main(int argc, char **argv)
{
	OpenApoc::config().addPositionalArgument("common", "Common gamestate to load");
	OpenApoc::config().addPositionalArgument("gamestate", "Gamestate to load");

	if (OpenApoc::config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}

	auto gamestate_name = OpenApoc::config().getString("gamestate");
	if (gamestate_name.empty())
	{
		std::cerr << "Must provide gamestate\n";
		OpenApoc::config().showHelp();
		return EXIT_FAILURE;
	}
	auto common_name = OpenApoc::config().getString("common");
	if (common_name.empty())
	{
		std::cerr << "Must provide common gamestate\n";
		OpenApoc::config().showHelp();
		return EXIT_FAILURE;
	}

	OpenApoc::Framework fw("OpenApoc", false);

	if (OpenApoc::TestHelpers::runTestSuite({{"unpacked save", OpenApoc::test_unpacked_save},
	                                         {"harness save", OpenApoc::test_harness_save},
	                                         {"link cost save", OpenApoc::test_link_cost_save}}) !=
	    EXIT_SUCCESS)
	{
		return EXIT_FAILURE;
	}

	LogInfo("Loading \"{0}\"", gamestate_name);

	auto state = OpenApoc::mksp<OpenApoc::GameState>();

	{
		auto state2 = OpenApoc::mksp<OpenApoc::GameState>();
		if (!OpenApoc::compare(*state, *state2))
		{
			LogError("Empty gamestate failed comparison");
			return EXIT_FAILURE;
		}
	}
	if (!state->loadGame(common_name))
	{
		LogError("Failed to load gamestate_common");
		return EXIT_FAILURE;
	}

	if (!state->loadGame(gamestate_name))
	{
		LogError("Failed to load supplied gamestate");
		return EXIT_FAILURE;
	}
	LogInfo("Testing non-started non-inited state");
	if (!test_gamestate_serialization(state))
	{
		LogError("Serialization test failed for non-started non-inited game");
		return EXIT_FAILURE;
	}

	LogInfo("Testing started non-inited state");
	state->startGame();

	if (!test_gamestate_serialization(state))
	{
		LogError("Serialization test failed for started non-inited game");
		return EXIT_FAILURE;
	}

	LogInfo("Testing started inited state");
	state->initState();
	state->fillPlayerStartingProperty();
	state->fillOrgStartingProperty();

	if (!test_gamestate_serialization(state))
	{
		LogError("Serialization test failed for started inited game");
		return EXIT_FAILURE;
	}

	LogInfo("Testing state with battle");
	LogInfo("--Test disabled until we find a way to compare sets properly (fails in sets of "
	        "pointers like hazards)--");
	if (false)
	{

		OpenApoc::StateRef<OpenApoc::Organisation> org = {state.get(),
		                                                  OpenApoc::UString("ORG_ALIEN")};
		auto v = OpenApoc::mksp<OpenApoc::Vehicle>();
		auto vID = OpenApoc::Vehicle::generateObjectID(*state);
		OpenApoc::sp<OpenApoc::VehicleType> vType;

		// Fine a vehicle type with a battlemap
		for (auto &vTypePair : state->vehicle_types)
		{
			if (vTypePair.second->battle_map)
			{
				vType = vTypePair.second;
				break;
			}
		}
		if (!vType)
		{
			LogError("No vehicle with BattleMap found");
			return EXIT_FAILURE;
		}
		LogInfo("Using vehicle map for \"{0}\"", vType->name);
		v->type = {state.get(), vType};
		v->name = OpenApoc::format("{0} {1}", v->type->name, ++v->type->numCreated);
		state->vehicles[vID] = v;

		OpenApoc::StateRef<OpenApoc::Vehicle> enemyVehicle = {state.get(), vID};
		OpenApoc::StateRef<OpenApoc::Vehicle> playerVehicle = {};

		std::list<OpenApoc::StateRef<OpenApoc::Agent>> agents;
		for (auto &a : state->agents)
		{

			if (a.second->type->role == OpenApoc::AgentType::Role::Soldier &&
			    a.second->owner == state->getPlayer())
			{
				agents.emplace_back(state.get(), a.second);
			}
		}

		OpenApoc::Battle::beginBattle(*state, false, org, agents, nullptr, playerVehicle,
		                              enemyVehicle);
		OpenApoc::Battle::enterBattle(*state);

		if (!test_gamestate_serialization(state))
		{
			LogError("Serialization test failed for in-battle game");
			return EXIT_FAILURE;
		}
		OpenApoc::Battle::finishBattle(*state);
		OpenApoc::Battle::exitBattle(*state);
	}

	LogInfo("test_serialize success");

	return EXIT_SUCCESS;
}
