#include "framework/configfile.h"
#include "framework/filesystem.h"
#include "framework/framework.h"
#include "framework/logger.h"
#include "framework/serialization/providers/filedataprovider.h"
#include "framework/serialization/serialize.h"
#include "game/state/gamestate.h"
#include "game/state/gamestate_serialize.h"
#include "tests/test_helpers.h"
#include <iostream>
#include <sstream>
#include <thread>
#include <unistd.h>

// We can't just use 'using namespace OpenApoc;' as:
// On windows VS it says
/* Error	C2678	binary '==': no operator found which takes a left - hand operand of type
'Concurrency::details::_Task_impl<_ReturnType>'
(or there is no acceptable conversion)	test_serialize	E :
\Projects\GitHub\OpenApoc\game\state\gamestate_serialize.h	106

My (JonnyH) assumption is that some part of the system library is defining some operator== for
std::shared_ptr<SomeInternalConcurrencyType>, but it resolves to our OpenApoc operator== instead.
*/

namespace OpenApoc
{
// Exercise SaveManager's replacement path with an archive that fails partway through writing.
bool writeArchiveWithBackup(SerializationArchive *archive, const UString &path, bool pack);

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
	TEST_REQUIRE(loaded.loadGame(slot) && loaded == state, "Unpacked roundtrip failed");
	auto replacement = SerializationArchive::createArchive();
	replacement->newRoot("", "gamestate");
	// The first document is a file, so it can't also be the second document's parent.
	replacement->newRoot("gamestate.xml/", "nested");
	TEST_CHECK(!writeArchiveWithBackup(replacement.get(), slot, false), "Accepted a partial save");
	GameState restored;
	TEST_CHECK(restored.loadGame(slot) && restored == state,
	           "Failed overwrite lost the previous save");
	for (bool pack : {true, true, false})
	{
		auto archive = SerializationArchive::createArchive();
		state.difficulty--;
		TEST_REQUIRE(state.serialize(archive.get()) &&
		                 writeArchiveWithBackup(archive.get(), slot, pack),
		             "Failed to replace the existing save");
		GameState updated;
		TEST_CHECK(updated.loadGame(slot) && updated == state, "Loaded stale data after overwrite");
	}
	for (const auto &entry : fs::directory_iterator(dir))
	{
		TEST_CHECK(entry.path() == slot || entry.path() == dir / "gamestate.xml",
		           "Left a temporary save: {0}", entry.path().string());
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
	if (*state != *read_gamestate)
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

	if (OpenApoc::TestHelpers::runTestSuite({{"unpacked save", OpenApoc::test_unpacked_save}}) !=
	    EXIT_SUCCESS)
	{
		return EXIT_FAILURE;
	}

	LogInfo("Loading \"{0}\"", gamestate_name);

	auto state = OpenApoc::mksp<OpenApoc::GameState>();

	{
		auto state2 = OpenApoc::mksp<OpenApoc::GameState>();
		if (*state != *state2)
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
