#include "game/state/city/economyinfo.h"
#include "game/state/gamestate.h"
#include "library/xorshift.h"
#include <algorithm>

namespace OpenApoc
{
// UFO2P.EXE (ISO non-4): stock at file 0xF8BDC, price at 0xF8D20. Every division truncates.
bool EconomyInfo::update(GameState &state)
{
	if (currentPrice == 0)
	{
		currentPrice = basePrice;
	}
	const int week = static_cast<int>(state.gameTime.getWeek());
	const int averageStock = (minStock + maxStock) / 2;

	if (weekAvailable > 0 && weekAvailable <= week)
	{
		const int oldStock = currentStock;
		currentStock =
		    clamp(randBoundsInclusive(state.rng, 0, averageStock + oldStock), minStock, maxStock);
		lastStock += currentStock - oldStock;
	}
	// Only goods the city does not restock have no minimum: X-Com's own, alien ones, Psiclone,
	// Elerium and craft.
	if (currentStock != 0 && minStock == 0)
	{
		currentStock -= currentStock / 8;
		const int roll = randBoundsInclusive(state.rng, 0, 100);
		if (roll > 40)
		{
			currentStock -= currentStock / 5;
		}
		if (roll > 70)
		{
			currentStock -= currentStock / 3;
		}
	}

	// A new game sets the stock but leaves every price at its base.
	if (week > 1)
	{
		int percent = 100;
		if (weekAvailable == 0)
		{
			// Judged by the stock still unsold, not by this week's sales; the price never recovers.
			if (currentStock >= maxStock * 2)
			{
				percent -= randBoundsInclusive(state.rng, 10, 15);
			}
			else if (currentStock >= maxStock)
			{
				percent -= randBoundsInclusive(state.rng, 5, 10);
			}
			else if (currentStock >= maxStock / 2)
			{
				percent -= randBoundsInclusive(state.rng, 3, 5);
			}
		}
		else if (minStock > 0)
		{
			// Goods not on sale yet have no stock, so they rise until the week they arrive.
			percent += clamp(averageStock - currentStock, -3, 3);
		}
		currentPrice = clamp(currentPrice * percent / 100, basePrice / 2, basePrice * 2);
	}
	return week != 1 && week == weekAvailable;
}
} // namespace OpenApoc
