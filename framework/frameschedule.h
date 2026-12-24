#pragma once

#include <algorithm>
#include <chrono>

namespace OpenApoc
{

class FrameSchedule
{
  public:
	using Clock = std::chrono::steady_clock;
	struct Work
	{
		bool update;
		bool render;
	};

	// Allow five steps per overdue draw, or 50 ms worth at higher update rates.
	// With blocking 60 Hz swaps, five steps alone would cap a 1000 Hz run at 300 updates/s.
	FrameSchedule(Clock::time_point start, int updatesPerSecond, int rendersPerSecond)
	    : updatePeriod(period(updatesPerSecond)), renderPeriod(period(rendersPerSecond)),
	      nextUpdate(start), nextRender(start), catchUpLimit(std::max(5, updatesPerSecond / 20))
	{
	}

	Clock::time_point nextDeadline() const { return std::min(nextUpdate, nextRender); }

	void resetUpdates(Clock::time_point now) { nextUpdate = now + updatePeriod; }

	Work advance(Clock::time_point now)
	{
		const bool update = now >= nextUpdate;
		if (update)
		{
			// Never replay a load or a suspend as a burst of simulation steps.
			if (now - nextUpdate > std::chrono::milliseconds(250))
				resetUpdates(now);
			else
				nextUpdate += updatePeriod;
		}

		// Pay back short swap stalls one update at a time, servicing events and commands
		// between steps. Bound the wait for a draw even if updates alone saturate the CPU.
		if (now < nextRender || (now >= nextUpdate && ++deferredRenders < catchUpLimit))
			return {update, false};

		deferredRenders = 0;
		// Skip missed presents without shifting the phase of the next one.
		nextRender += (1 + (now - nextRender) / renderPeriod) * renderPeriod;
		return {update, true};
	}

  private:
	static Clock::duration period(int rate)
	{
		return std::max(Clock::duration{1}, Clock::duration(std::chrono::seconds(1)) / rate);
	}

	const Clock::duration updatePeriod, renderPeriod;
	Clock::time_point nextUpdate, nextRender;
	const int catchUpLimit;
	int deferredRenders = 0;
};

} // namespace OpenApoc
