// The original's psionic attack table, TACP.EXE v1.0 0x1C6F20 (docs/original-game/findings/
// A2-psi-panic-upkeep-divergence.md): the energy an attack costs to begin and at each check.

#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/battle/battle.h"
// mksp<Battle>() instantiates ~Battle(), which needs complete types for every StateRefMap<T>
// member (units/scanners/doors) - battle.h only forward-declares BattleScanner/BattleDoor.
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battlescanner.h"
#include "game/state/battle/battleunit.h"
#include "game/state/gamestate.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/rules/agenttype.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/agent.h"
#include "game/state/shared/equipment.h"
#include "library/sp.h"
#include "tests/test_helpers.h"

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static sp<GameState> g_state;

namespace
{

// psionics.txt initial ("if success attack begins") costs.
constexpr int PSI_INITIAL_CONTROL = 32;
constexpr int PSI_INITIAL_PANIC = 10;
constexpr int PSI_INITIAL_STUN = 16;
constexpr int PSI_INITIAL_PROBE = 8;

// Upkeep per check, as the original's table at TACP 0x1C6F20 holds it. A check comes every 19 of
// its ticks, which psionics.txt rounds to half a second.
constexpr int PSI_UPKEEP_PER_CHECK_CONTROL = 8 / 2;
// psionics.txt implies 2, but the original's table holds 3 (TACP 0x1C6F69).
constexpr int PSI_UPKEEP_PER_CHECK_PANIC = 3;
constexpr int PSI_UPKEEP_PER_CHECK_STUN = 10 / 2;
constexpr int PSI_UPKEEP_PER_CHECK_PROBE = 6 / 2;

// state.agent_types is a StateRefMap (std::map), so iteration is alphabetical by ID - the first
// role==Soldier && playable match is AGENTTYPE_ALIEN_GREY, whose equipment_layout has no
// RightHand-shaped slot a MindBender fits. Require an actual RightHand slot so this reliably
// lands on a normal humanoid (e.g. AGENTTYPE_X-COM_AGENT_HUMAN) instead.
StateRef<AgentType> findSoldierType(GameState &state)
{
	for (auto &t : state.agent_types)
	{
		if (!t.second || t.second->role != AgentType::Role::Soldier || !t.second->playable ||
		    !t.second->equipment_layout)
		{
			continue;
		}
		for (auto &slot : t.second->equipment_layout->slots)
		{
			if (slot.type == EquipmentSlotType::RightHand)
			{
				return {&state, t.first};
			}
		}
	}
	return {};
}

sp<BattleUnit> makeUnit(GameState &state, const sp<Battle> &battle, StateRef<Organisation> owner,
                        StateRef<AgentType> agentType)
{
	auto agent = state.agent_generator.createAgent(state, owner, agentType);
	auto unit = mksp<BattleUnit>();
	unit->id = BattleUnit::generateObjectID(state);
	unit->agent = agent;
	unit->owner = owner;
	battle->units[unit->id] = unit;
	return unit;
}

// Not every MindBender-type item fits a given agent's equipment_layout (alien-only items, wrong
// slot shape, etc.) - try each real one in turn and equip whichever actually fits, rather than
// assuming the first Type::MindBender entry found is wearable.
sp<AEquipment> equipFirstWorkingMindBender(GameState &state, StateRef<Agent> agent)
{
	for (auto &e : state.agent_equipment)
	{
		if (!e.second || e.second->type != AEquipmentType::Type::MindBender)
		{
			continue;
		}
		auto equipped =
		    agent->addEquipmentByType(state, {&state, e.first}, EquipmentSlotType::RightHand,
		                              /*allowFailure=*/true);
		if (equipped)
		{
			return equipped;
		}
	}
	return nullptr;
}

// Sets up an attacker mid-attack on a target (psiStatus/psiTarget/psiItem populated as
// BattleUnit::startAttackPsi() would leave them, without needing the LOS/Framework machinery
// startAttackPsi() itself requires), advances exactly one TICKS_PER_PSI_CHECK worth of real time
// via the real BattleUnit::updatePsi(), and returns how much psi_energy that single upkeep tick
// actually consumed.
int upkeepPerCheck(GameState &state, StateRef<Organisation> owner, StateRef<AgentType> agentType,
                   PsiStatus status)
{
	auto battle = mksp<Battle>();
	battle->mode = Battle::Mode::RealTime;
	battle->currentActiveOrganisation = owner;
	state.current_battle = battle;

	auto attacker = makeUnit(state, battle, owner, agentType);
	auto target = makeUnit(state, battle, owner, agentType);

	auto bender = equipFirstWorkingMindBender(state, attacker->agent);
	if (!bender)
	{
		return -1;
	}

	attacker->psiStatus = status;
	attacker->psiTarget = {&state, target->id};
	attacker->psiItem = bender->type;
	attacker->agent->modified_stats.psi_energy = 999;

	const int before = attacker->agent->modified_stats.psi_energy;
	attacker->updatePsi(state, TICKS_PER_PSI_CHECK);
	const int after = attacker->agent->modified_stats.psi_energy;
	return before - after;
}

} // namespace

// The cost table that every psionic attack reads, and what each check of a running attack takes
static bool test_psi_costs_match_prior_art()
{
	TEST_REQUIRE(BattleUnit::getPsiCost(PsiStatus::Control) == PSI_INITIAL_CONTROL,
	             "Control initial cost is {0}, psionics.txt says {1}",
	             BattleUnit::getPsiCost(PsiStatus::Control), PSI_INITIAL_CONTROL);
	TEST_REQUIRE(BattleUnit::getPsiCost(PsiStatus::Panic) == PSI_INITIAL_PANIC,
	             "Panic initial cost is {0}, psionics.txt says {1}",
	             BattleUnit::getPsiCost(PsiStatus::Panic), PSI_INITIAL_PANIC);
	TEST_REQUIRE(BattleUnit::getPsiCost(PsiStatus::Stun) == PSI_INITIAL_STUN,
	             "Stun initial cost is {0}, psionics.txt says {1}",
	             BattleUnit::getPsiCost(PsiStatus::Stun), PSI_INITIAL_STUN);
	TEST_REQUIRE(BattleUnit::getPsiCost(PsiStatus::Probe) == PSI_INITIAL_PROBE,
	             "Probe initial cost is {0}, psionics.txt says {1}",
	             BattleUnit::getPsiCost(PsiStatus::Probe), PSI_INITIAL_PROBE);

	// The upkeep column at its source, independent of the real-time cadence that spends it.
	TEST_CHECK(BattleUnit::getPsiCost(PsiStatus::Control, false) == PSI_UPKEEP_PER_CHECK_CONTROL,
	           "Control upkeep cost is {0}, psionics.txt implies {1}",
	           BattleUnit::getPsiCost(PsiStatus::Control, false), PSI_UPKEEP_PER_CHECK_CONTROL);
	TEST_CHECK(BattleUnit::getPsiCost(PsiStatus::Panic, false) == PSI_UPKEEP_PER_CHECK_PANIC,
	           "Panic upkeep cost is {0}, want {1}",
	           BattleUnit::getPsiCost(PsiStatus::Panic, false), PSI_UPKEEP_PER_CHECK_PANIC);
	TEST_CHECK(BattleUnit::getPsiCost(PsiStatus::Stun, false) == PSI_UPKEEP_PER_CHECK_STUN,
	           "Stun upkeep cost is {0}, psionics.txt implies {1}",
	           BattleUnit::getPsiCost(PsiStatus::Stun, false), PSI_UPKEEP_PER_CHECK_STUN);
	TEST_CHECK(BattleUnit::getPsiCost(PsiStatus::Probe, false) == PSI_UPKEEP_PER_CHECK_PROBE,
	           "Probe upkeep cost is {0}, psionics.txt implies {1}",
	           BattleUnit::getPsiCost(PsiStatus::Probe, false), PSI_UPKEEP_PER_CHECK_PROBE);
	return true;
}

static bool test_psi_upkeep_per_second()
{
	auto &state = *g_state;
	auto owner = state.getCivilian();
	auto agentType = findSoldierType(state);
	TEST_REQUIRE((bool)agentType, "no soldier agent type in loaded gamestate");

	const int control = upkeepPerCheck(state, owner, agentType, PsiStatus::Control);
	TEST_REQUIRE(control >= 0, "could not equip any MindBender-type item to test Control upkeep");
	TEST_CHECK(control == PSI_UPKEEP_PER_CHECK_CONTROL, "Control upkeep per check is {0}, want {1}",
	           control, PSI_UPKEEP_PER_CHECK_CONTROL);

	const int panic = upkeepPerCheck(state, owner, agentType, PsiStatus::Panic);
	TEST_REQUIRE(panic >= 0, "could not equip any MindBender-type item to test Panic upkeep");
	TEST_CHECK(panic == PSI_UPKEEP_PER_CHECK_PANIC, "Panic upkeep per check is {0}, want {1}",
	           panic, PSI_UPKEEP_PER_CHECK_PANIC);

	const int stun = upkeepPerCheck(state, owner, agentType, PsiStatus::Stun);
	TEST_REQUIRE(stun >= 0, "could not equip any MindBender-type item to test Stun upkeep");
	TEST_CHECK(stun == PSI_UPKEEP_PER_CHECK_STUN, "Stun upkeep per check is {0}, want {1}", stun,
	           PSI_UPKEEP_PER_CHECK_STUN);

	const int probe = upkeepPerCheck(state, owner, agentType, PsiStatus::Probe);
	TEST_REQUIRE(probe >= 0, "could not equip any MindBender-type item to test Probe upkeep");
	TEST_CHECK(probe == PSI_UPKEEP_PER_CHECK_PROBE, "Probe upkeep per check is {0}, want {1}",
	           probe, PSI_UPKEEP_PER_CHECK_PROBE);

	return true;
}

// psionics.txt: "Regen: 1/sec". BattleUnit::updateRegen() (public, battleunit.cpp:2328) applies
// psi regen once per TICKS_PER_SECOND of accumulated ticks - drive it directly.
static bool test_psi_regen_one_per_second()
{
	auto &state = *g_state;
	auto owner = state.getCivilian();
	auto agentType = findSoldierType(state);
	TEST_REQUIRE((bool)agentType, "no soldier agent type in loaded gamestate");

	auto battle = mksp<Battle>();
	battle->mode = Battle::Mode::RealTime;
	battle->currentActiveOrganisation = owner;
	state.current_battle = battle;

	auto unit = makeUnit(state, battle, owner, agentType);
	// Regen only fires while modified (current) psi_energy is below the stat ceiling.
	unit->agent->current_stats.psi_energy = 50;
	unit->agent->modified_stats.psi_energy = 40;

	unit->updateRegen(state, TICKS_PER_SECOND - 1);
	TEST_REQUIRE(unit->agent->modified_stats.psi_energy == 40,
	             "psi_energy changed to {0} before a full second accumulated",
	             unit->agent->modified_stats.psi_energy);

	unit->updateRegen(state, 1);
	TEST_REQUIRE(unit->agent->modified_stats.psi_energy == 41,
	             "psi_energy is {0} after exactly one second, expected +1 (41)",
	             unit->agent->modified_stats.psi_energy);

	return true;
}

int main(int argc, char **argv)
{
	config().addPositionalArgument("common", "Common gamestate to load");
	config().addPositionalArgument("gamestate", "Gamestate to load");
	if (config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}
	applyDeterministicTestConfig();

	const auto common = config().getString("common");
	const auto gamestate = config().getString("gamestate");
	if (common.empty() || gamestate.empty())
	{
		LogError("Must provide common and gamestate paths");
		return EXIT_FAILURE;
	}

	// applyDamageDirect() (reached via updatePsi -> applyPsiAttack for Panic/Stun) is safe
	// without a window, but keep parity with test_base_die.cpp and construct one headlessly.
	Framework fw("OpenApoc", false);
	g_state = mksp<GameState>();
	if (!loadStartedGameState(*g_state, common, gamestate))
	{
		return EXIT_FAILURE;
	}

	const int rc = runTestSuite({
	    {"psi_costs_match_prior_art", test_psi_costs_match_prior_art},
	    {"psi_upkeep_per_second", test_psi_upkeep_per_second},
	    {"psi_regen_one_per_second", test_psi_regen_one_per_second},
	});
	// Each battle-driving test above hand-builds a minimal Battle and points state.current_battle
	// at it, without the mission_type/mission_location_building a real battle would carry.
	// ~GameState() unconditionally calls Battle::finishBattle()/exitBattle() when current_battle
	// is set, which dereferences mission_location_building - clear it first so teardown doesn't
	// segfault on our synthetic battle.
	g_state->current_battle = nullptr;
	g_state.reset();
	return rc;
}
