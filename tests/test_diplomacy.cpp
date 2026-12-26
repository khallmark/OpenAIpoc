#include "framework/configfile.h"
#include "game/state/gamestate.h"
#include "game/state/shared/organisation.h"
#include "library/sp.h"
#include "tests/test_helpers.h"

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static bool addOrg(GameState &state, const UString &id, int balance, sp<Organisation> &out)
{
	out = mksp<Organisation>();
	out->id = id;
	out->balance = balance;
	state.organisations[id] = out;
	return true;
}

static bool test_bribe_cost()
{
	GameState state;
	state.difficulty = 0;
	sp<Organisation> target;
	sp<Organisation> other;
	addOrg(state, "ORG_TARGET", 100000, target);
	addOrg(state, "ORG_OTHER", 1000000, other);
	StateRef<Organisation> otherRef{&state, "ORG_OTHER"};

	target->current_relations[otherRef] = 75.0f;
	TEST_REQUIRE(target->costOfBribeBy(state, otherRef) == 0, "allied bribe cost should be 0");

	target->current_relations[otherRef] = -51.0f;
	const int hostileCost = target->costOfBribeBy(state, otherRef);
	target->current_relations[otherRef] = 0.0f;
	const int neutralCost = target->costOfBribeBy(state, otherRef);
	TEST_REQUIRE(hostileCost > 0, "hostile bribe cost {0}", hostileCost);
	TEST_REQUIRE(neutralCost > hostileCost, "neutral cost {0} should exceed hostile {1}",
	             neutralCost, hostileCost);

	// UFO2P.EXE file 0xF98D8: steps of five until the label changes, on a tenth of the balance
	const struct
	{
		int balance, difficulty;
		float relation;
		int cost;
	} cases[] = {
	    {100000, 0, 0, 25 * 1 * 100 + 5000},    {2319503, 4, 0, 25 * 5 * 400 + 17000},
	    {-100000, 0, -60, 15 * 1 * 100 + 5000}, {1999, 4, 74, 5 * 5 * 199 / 100 + 17000},
	    {100000, 0, -50, 5 * 1 * 100 + 5000},
	};
	for (const auto &c : cases)
	{
		target->balance = c.balance;
		state.difficulty = c.difficulty;
		target->current_relations[otherRef] = c.relation;
		TEST_CHECK(target->costOfBribeBy(state, otherRef) == c.cost,
		           "balance {0}, difficulty {1}, relation {2}: {3}, expected {4}", c.balance,
		           c.difficulty, c.relation, target->costOfBribeBy(state, otherRef), c.cost);
	}

	target->takenOver = true;
	TEST_CHECK(target->costOfBribeBy(state, otherRef) == 0 &&
	               !target->bribedBy(state, otherRef, 500000),
	           "a taken-over organisation took a bribe");
	return true;
}

static bool test_bribed_by()
{
	GameState state;
	state.difficulty = 0;
	sp<Organisation> target;
	sp<Organisation> other;
	addOrg(state, "ORG_TARGET", 0, target);
	addOrg(state, "ORG_OTHER", 1000000, other);
	StateRef<Organisation> otherRef{&state, "ORG_OTHER"};

	target->current_relations[otherRef] = 0.0f;
	const int cost = target->costOfBribeBy(state, otherRef);
	TEST_REQUIRE(cost > 0, "expected positive bribe cost");
	TEST_REQUIRE(!target->bribedBy(state, otherRef, 0), "zero bribe should fail");
	TEST_REQUIRE(!target->bribedBy(state, otherRef, cost - 1), "underpay should fail");
	TEST_REQUIRE(target->bribedBy(state, otherRef, cost), "exact cost should succeed");
	TEST_REQUIRE(target->getRelationTo(otherRef) == 25.0f, "neutral bribe should reach 25, got {0}",
	             target->getRelationTo(otherRef));
	TEST_REQUIRE(other->balance == 1000000 - cost, "payer balance {0}", other->balance);
	TEST_REQUIRE(target->balance == cost, "target balance {0}", target->balance);
	return true;
}

static bool test_sign_treaty()
{
	GameState state;
	sp<Organisation> target;
	sp<Organisation> other;
	addOrg(state, "ORG_TARGET", 0, target);
	addOrg(state, "ORG_OTHER", 50000, other);
	StateRef<Organisation> otherRef{&state, "ORG_OTHER"};

	target->current_relations[otherRef] = -20.0f;
	target->signTreatyWith(state, otherRef, 1000, false);
	TEST_REQUIRE(target->getRelationTo(otherRef) == 0.0f,
	             "negative relation treaty should go to 0, got {0}",
	             target->getRelationTo(otherRef));
	TEST_REQUIRE(target->balance == 1000, "treaty bribe not applied");
	TEST_REQUIRE(other->balance == 49000, "payer not charged");
	for (const auto &[before, after] : {std::pair{0.0f, 25.0f}, {10.0f, 35.0f}})
	{
		target->current_relations[otherRef] = before;
		target->signTreatyWith(state, otherRef, 1000, false);
		TEST_CHECK(target->getRelationTo(otherRef) == after, "a treaty at {0} gave {1}, not {2}",
		           before, target->getRelationTo(otherRef), after);
	}

	target->signTreatyWith(state, otherRef, 0, true);
	TEST_REQUIRE(target->getRelationTo(otherRef) == 100.0f, "forceAlliance should be 100, got {0}",
	             target->getRelationTo(otherRef));
	return true;
}

static bool test_player_relation_mirror()
{
	GameState state;
	sp<Organisation> player;
	sp<Organisation> megapol;
	addOrg(state, "ORG_X-COM", 0, player);
	addOrg(state, "ORG_MEGAPOL", 0, megapol);
	sp<Organisation> aliens;
	addOrg(state, "ORG_ALIEN", 0, aliens);
	state.player = {&state, "ORG_X-COM"};
	state.aliens = {&state, "ORG_ALIEN"};

	StateRef<Organisation> playerRef{&state, "ORG_X-COM"};
	megapol->adjustRelationTo(state, playerRef, -10.0f);
	TEST_REQUIRE(megapol->getRelationTo(playerRef) == -10.0f, "org side {0}",
	             megapol->getRelationTo(playerRef));
	TEST_REQUIRE(player->getRelationTo({&state, "ORG_MEGAPOL"}) == -10.0f, "player mirror {0}",
	             player->getRelationTo({&state, "ORG_MEGAPOL"}));

	// X-COM's view always mirrors what the other org thinks of X-COM (upstream 58b3d53a), so a
	// player-initiated adjust is re-mirrored straight away and the org's own view is untouched.
	player->adjustRelationTo(state, {&state, "ORG_MEGAPOL"}, 7.0f);
	TEST_REQUIRE(player->getRelationTo({&state, "ORG_MEGAPOL"}) == -10.0f, "player after {0}",
	             player->getRelationTo({&state, "ORG_MEGAPOL"}));
	TEST_REQUIRE(megapol->getRelationTo(playerRef) == -10.0f, "org view must stay -10, got {0}",
	             megapol->getRelationTo(playerRef));
	return true;
}

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}
	applyDeterministicTestConfig();
	return runTestSuite({
	    {"bribe_cost", test_bribe_cost},
	    {"bribed_by", test_bribed_by},
	    {"sign_treaty", test_sign_treaty},
	    {"player_relation_mirror", test_player_relation_mirror},
	});
}
