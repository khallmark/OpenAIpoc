#include "framework/frameschedule.h"
#include <cstdio>

using namespace OpenApoc;
using namespace std::chrono_literals;
using Time = FrameSchedule::Clock::time_point;

// Sample the same second at millisecond resolution, without sleeping or needing a display.
static bool checkRates(int updateRate, int renderRate)
{
	FrameSchedule schedule(Time{}, updateRate, renderRate);
	int steps = 0, updates = 0, renders = 0;
	for (auto now = Time{}; now < Time{} + 1s; now += 1ms)
	{
		const auto work = schedule.advance(now);
		steps += work.simulate;
		updates += work.update;
		renders += work.render;
		if (schedule.nextDeadline() <= now)
			return false;
	}
	if (steps != updateRate || updates != 60 || renders != renderRate)
	{
		fprintf(stderr, "Expected %d steps, 60 UI updates and %d renders, got %d, %d and %d\n",
		        updateRate, renderRate, steps, updates, renders);
		return false;
	}
	return true;
}

int main()
{
	// In ten minutes the original BIOS cadence permits 10,923.9 frames, or 43,695.6
	// quarter-tick steps. Count the step at zero, excluding the end of the interval.
	for (int rate : {15, 60, 120, 144})
	{
		FrameSchedule native(Time{}, FrameSchedule::simulationRate(0, 1), rate);
		int steps = 0;
		while (native.nextDeadline() < Time{} + 600s)
			steps += native.advance(native.nextDeadline()).simulate;
		if (steps != 43696)
			return 7;
	}
	if (FrameSchedule::simulationRate(60, 2) != 60 ||
	    FrameSchedule::simulationRate(0, 0.5) != FrameSchedule::originalRate / 2 ||
	    FrameSchedule::simulationRate(0, 0) != FrameSchedule::originalRate)
		return 8;

	if (!checkRates(60, 60) || !checkRates(60, 120) || !checkRates(60, 30) ||
	    !checkRates(10, 144) || !checkRates(1000, 120))
		return 1;

	FrameSchedule schedule(Time{}, 100, 200);
	schedule.advance(Time{});
	if (schedule.fraction(Time{} + 5ms) != 0.5f || schedule.fraction(Time{} + 32ms) != 1.0f)
		return 9;
	// A blocked swap spans three updates. Draw the latest state once, on the original grid.
	for (int step = 1; step <= 3; step++)
	{
		const auto work = schedule.advance(Time{} + 32ms);
		if (!work.simulate || work.update != (step == 1) || work.render != (step == 3))
			return 2;
	}
	if (schedule.advance(Time{} + 34ms).simulate || schedule.nextDeadline() != Time{} + 35ms)
		return 3;

	// A slow game clock must not leave scrolling stuck at the swap rate.
	FrameSchedule slowGame(Time{}, 10, 120);
	slowGame.advance(Time{});
	for (int i = 1; i <= 3; ++i)
	{
		const auto work = slowGame.advance(Time{} + 51ms);
		if (work.simulate || !work.update || work.render != (i == 3))
			return 11;
	}

	// A long load must not run five seconds of updates on the next screen.
	const auto afterLoad = schedule.advance(Time{} + 5s);
	if (!afterLoad.simulate || !afterLoad.update || !afterLoad.render ||
	    schedule.nextDeadline() != Time{} + 5005ms)
		return 4;
	schedule.resetUpdates(Time{} + 5080ms);
	const auto newStage = schedule.advance(Time{} + 5080ms);
	if (newStage.simulate || newStage.update || !newStage.render)
		return 5;
	const auto turbo = schedule.advance(Time{} + 5081ms, true);
	if (!turbo.simulate || turbo.update || turbo.render ||
	    schedule.advance(Time{} + 5090ms).simulate)
		return 10;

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
