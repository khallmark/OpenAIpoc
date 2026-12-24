#pragma once

#include <algorithm>
#include <chrono>
#include <cmath>

namespace OpenApoc
{

class FrameSchedule
{
  public:
	using Clock = std::chrono::steady_clock;
	struct Work
	{
		bool simulate;
		bool update;
		bool render;
	};

	// Both original loops wait for one BIOS tick. Four OpenApoc steps advance the
	// same amount of game time, preserving the 144-tick save and physics units.
	static constexpr double originalRate = 4.0 * 1193182 / 65536;
	static double simulationRate(int target, double speed)
	{
		if (target > 0)
			return target;
		return originalRate * (std::isfinite(speed) && speed > 0 ? speed : 1.0);
	}

	FrameSchedule(Clock::time_point start, double stepsPerSecond, int rendersPerSecond)
	    : stepPeriod(period(stepsPerSecond)), renderPeriod(period(rendersPerSecond)),
	      nextStep(start), nextUpdate(start), nextRender(start),
	      catchUpLimit(std::max<int64_t>(5, std::chrono::milliseconds(50) / stepPeriod))
	{
	}

	Clock::time_point nextDeadline() const { return std::min({nextStep, nextUpdate, nextRender}); }

	void resetUpdates(Clock::time_point now)
	{
		nextStep = now + stepPeriod;
		nextUpdate = now + uiPeriod;
		deferredRenders = 0;
	}

	float fraction(Clock::time_point now) const
	{
		return std::clamp(1.0f - float((nextStep - now).count()) / stepPeriod.count(), 0.0f, 1.0f);
	}

	Work advance(Clock::time_point now, bool turbo = false)
	{
		const bool simulate = turbo || now >= nextStep;
		const bool update = now >= nextUpdate;
		// Discard load/suspend time independently for each clock. Turbo has no BIOS wait.
		if (simulate)
			nextStep = (turbo || now - nextStep > maxDebt ? now : nextStep) + stepPeriod;
		if (update)
			nextUpdate = (now - nextUpdate > maxDebt ? now : nextUpdate) + uiPeriod;

		// Pay back short swap stalls one update at a time, servicing events and commands
		// between steps. Bound the wait for a draw even if updates alone saturate the CPU.
		if (now < nextRender ||
		    (now >= std::min(nextStep, nextUpdate) && ++deferredRenders < catchUpLimit))
			return {simulate, update, false};

		deferredRenders = 0;
		// Skip missed presents without shifting the phase of the next one.
		nextRender += (1 + (now - nextRender) / renderPeriod) * renderPeriod;
		return {simulate, update, true};
	}

  private:
	static Clock::duration period(double rate)
	{
		using Seconds = std::chrono::duration<double>;
		return std::chrono::duration_cast<Clock::duration>(
		    Seconds(std::clamp(1.0 / rate, Seconds(Clock::duration{1}).count(), 3600.0)));
	}

	static constexpr auto maxDebt = std::chrono::milliseconds(250);
	const Clock::duration uiPeriod = period(60);
	const Clock::duration stepPeriod, renderPeriod;
	Clock::time_point nextStep, nextUpdate, nextRender;
	const int64_t catchUpLimit;
	int64_t deferredRenders = 0;
};

} // namespace OpenApoc
