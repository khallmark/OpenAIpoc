#include "framework/configfile.h"
#include "game/state/city/economyinfo.h"
#include "game/state/gamestate.h"
#include "game/state/gametime.h"
#include "tests/test_helpers.h"
#include <algorithm>
#include <map>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

// Expected values below follow UFO2P.EXE (ISO non-4), stock at file 0xF8BDC and price at 0xF8D20.
static EconomyInfo sampleEconomy(int week, int minStock, int maxStock, int stock)
{
	EconomyInfo e;
	e.weekAvailable = week;
	e.basePrice = 1000;
	e.minStock = minStock;
	e.maxStock = maxStock;
	e.currentPrice = 1000;
	e.currentStock = stock;
	return e;
}

static bool test_new_game_keeps_base_prices()
{
	GameState state;
	state.gameTime = GameTime(0);
	TEST_REQUIRE(state.gameTime.getWeek() == 1, "week at t=0 is {0}", state.gameTime.getWeek());
	auto onSale = sampleEconomy(1, 10, 40, 0);
	TEST_REQUIRE(!onSale.update(state), "goods of week 1 are not new arrivals");
	TEST_REQUIRE(onSale.currentStock >= 10 && onSale.currentStock <= 40, "opening stock {0}",
	             onSale.currentStock);
	TEST_REQUIRE(onSale.currentPrice == 1000, "opening price {0}", onSale.currentPrice);
	return true;
}

static bool test_future_goods_rise_until_they_arrive()
{
	GameState state;
	auto e = sampleEconomy(4, 10, 40, 0);
	for (const int price : {1030, 1060})
	{
		state.gameTime = GameTime(state.gameTime.getTicks() + 7 * TICKS_PER_DAY);
		TEST_REQUIRE(!e.update(state) && e.currentStock == 0, "goods arrived early");
		TEST_REQUIRE(e.currentPrice == price, "price {0}, expected {1}", e.currentPrice, price);
	}
	state.gameTime = GameTime(state.gameTime.getTicks() + 7 * TICKS_PER_DAY);
	TEST_REQUIRE(e.update(state) && e.currentStock >= 10, "goods did not arrive in week 4");
	return true;
}

static bool test_unsold_stock_decays()
{
	GameState state;
	state.gameTime = GameTime(7 * TICKS_PER_DAY);
	std::map<int, int> seen;
	for (uint32_t seed = 1; seed <= 2000; seed++)
	{
		state.rng.seed(seed);
		auto e = sampleEconomy(0, 0, 1000, 100);
		e.update(state);
		seen[e.currentStock]++;
	}
	// 100 - 100/8 = 88, then - 88/5 = 71, then - 71/3 = 48, at 41, 30 and 30 rolls in 101.
	TEST_REQUIRE(seen.size() == 3 && seen.count(88) && seen.count(71) && seen.count(48),
	             "unexpected stock after a week");
	TEST_CHECK(seen[88] > 700 && seen[88] < 920 && seen[71] > 500 && seen[71] < 690,
	           "decay odds: {0}, {1}, {2}", seen[88], seen[71], seen[48]);
	return true;
}

static bool test_standing_stock_cuts_the_price()
{
	GameState state;
	state.gameTime = GameTime(7 * TICKS_PER_DAY);
	struct
	{
		int maxStock, lowest, highest;
	} const cases[] = {
	    // A stock of two never decays, so each case sits exactly on or just off a threshold.
	    {6, 1000, 1000},
	    {5, 950, 970},
	    {3, 950, 970},
	    {2, 900, 950},
	    {1, 850, 900}};
	for (const auto &c : cases)
	{
		int lowest = 1000, highest = 0;
		for (uint32_t seed = 1; seed <= 200; seed++)
		{
			state.rng.seed(seed);
			auto e = sampleEconomy(0, 0, c.maxStock, 2);
			e.update(state);
			TEST_REQUIRE(e.currentStock == 2, "a stock of two decayed to {0}", e.currentStock);
			lowest = std::min(lowest, e.currentPrice);
			highest = std::max(highest, e.currentPrice);
		}
		TEST_CHECK(lowest == c.lowest && highest == c.highest,
		           "two unsold of max {0}: price {1} to {2}, expected {3} to {4}", c.maxStock,
		           lowest, highest, c.lowest, c.highest);
	}
	// Nothing sold since, but the standing stock keeps cutting the price down to half.
	auto e = sampleEconomy(0, 0, 2, 2);
	for (int week = 0; week < 30; week++)
	{
		e.update(state);
	}
	TEST_CHECK(e.currentPrice == 500, "price floor {0}", e.currentPrice);
	return true;
}

static bool test_city_goods_follow_their_stock()
{
	GameState state;
	state.gameTime = GameTime(7 * TICKS_PER_DAY);
	// Middle stock is (1 + 10) / 2 = 5; one percent for each unit away from it, at most three.
	const std::map<int, int> expected = {{1, 1030}, {2, 1030}, {3, 1020}, {4, 1010}, {5, 1000},
	                                     {6, 990},  {7, 980},  {8, 970},  {9, 970},  {10, 970}};
	std::map<int, int> seen;
	for (uint32_t seed = 1; seed <= 400; seed++)
	{
		state.rng.seed(seed);
		auto e = sampleEconomy(1, 1, 10, 8);
		e.update(state);
		seen[e.currentStock] = e.currentPrice;
	}
	TEST_CHECK(seen == expected, "price does not follow the distance from the middle stock");
	return true;
}

static void loadVanillaRatingRules(GameState &state)
{
	// Same pairs as UFO2P non-4 0xF6EC7 idiv bands / gamestate.xml weekly_rating_rules.
	state.weekly_rating_rules = {{-1600, -4}, {-800, -5}, {-400, -10}, {0, -15},  {12800, 4},
	                             {6400, 5},   {3200, 8},  {1600, 12},  {800, 16}, {400, 20}};
}

static bool expectFunding(GameState &state, int score, int expected)
{
	state.weekScore.reset();
	state.weekScore.tacticalMissions = score;
	TEST_REQUIRE(state.weekScore.getTotal() == score, "weekScore total {0}",
	             state.weekScore.getTotal());
	const int got = state.calculateFundingModifier();
	TEST_REQUIRE(got == expected, "score {0} modifier {1}, expected {2}", score, got, expected);
	return true;
}

static bool test_senate_tightest_band()
{
	GameState state;
	loadVanillaRatingRules(state);
	// Last-match-wins on XML order would give 10000 → 20. Original uses 6400 → 5.
	TEST_REQUIRE(expectFunding(state, 10000, 5), "10000");
	TEST_REQUIRE(expectFunding(state, 6401, 5), "6401");
	TEST_REQUIRE(expectFunding(state, 3201, 8), "3201");
	TEST_REQUIRE(expectFunding(state, 401, 20), "401");
	TEST_REQUIRE(expectFunding(state, 400, 0), "400 is not > 400");
	TEST_REQUIRE(expectFunding(state, 200, 0), "200 below first positive band");
	TEST_REQUIRE(expectFunding(state, 0, 0), "zero is not < 0");
	TEST_REQUIRE(expectFunding(state, -1, -15), "-1");
	TEST_REQUIRE(expectFunding(state, -401, -10), "-401");
	TEST_REQUIRE(expectFunding(state, -1601, -4), "-1601 uses -1600 not 0");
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
	    {"new_game_keeps_base_prices", test_new_game_keeps_base_prices},
	    {"future_goods_rise_until_they_arrive", test_future_goods_rise_until_they_arrive},
	    {"unsold_stock_decays", test_unsold_stock_decays},
	    {"standing_stock_cuts_the_price", test_standing_stock_cuts_the_price},
	    {"city_goods_follow_their_stock", test_city_goods_follow_their_stock},
	    {"senate_tightest_band", test_senate_tightest_band},
	});
}
