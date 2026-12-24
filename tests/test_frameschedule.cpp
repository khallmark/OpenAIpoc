#include "framework/frameschedule.h"
#include <cstdio>

using namespace OpenApoc;
using namespace std::chrono_literals;
using Time = FrameSchedule::Clock::time_point;

// Sample the same second at millisecond resolution, without sleeping or needing a display.
static bool checkRates(int updateRate, int renderRate)
{
	FrameSchedule schedule(Time{}, updateRate, renderRate);
	int updates = 0, renders = 0;
	for (auto now = Time{}; now < Time{} + 1s; now += 1ms)
	{
		const auto work = schedule.advance(now);
		updates += work.update;
		renders += work.render;
		if (schedule.nextDeadline() <= now)
			return false;
	}
	if (updates != updateRate || renders != renderRate)
	{
		fprintf(stderr, "Expected %d updates and %d renders, got %d and %d\n", updateRate,
		        renderRate, updates, renders);
		return false;
	}
	return true;
}

int main()
{
	if (!checkRates(60, 60) || !checkRates(60, 120) || !checkRates(60, 30) ||
	    !checkRates(72, 144) || !checkRates(1000, 120))
		return 1;

	FrameSchedule schedule(Time{}, 100, 200);
	schedule.advance(Time{});
	// A blocked swap spans three updates. Draw the latest state once, on the original grid.
	for (int step = 1; step <= 3; step++)
	{
		const auto work = schedule.advance(Time{} + 32ms);
		if (!work.update || work.render != (step == 3))
			return 2;
	}
	if (schedule.nextDeadline() != Time{} + 35ms)
		return 3;

	// A long load must not run five seconds of updates on the next screen.
	const auto afterLoad = schedule.advance(Time{} + 5s);
	if (!afterLoad.update || !afterLoad.render || schedule.nextDeadline() != Time{} + 5005ms)
		return 4;
	schedule.resetUpdates(Time{} + 5080ms);
	const auto newStage = schedule.advance(Time{} + 5080ms);
	if (newStage.update || !newStage.render)
		return 5;

	// Even a stage taking twice its budget must still get a chance to draw.
	FrameSchedule slow(Time{}, 60, 120);
	slow.advance(Time{});
	for (int step = 1; step <= 5; step++)
	{
		if (slow.advance(Time{} + step * 34ms).render)
			return 0;
	}
	return 6;
}
