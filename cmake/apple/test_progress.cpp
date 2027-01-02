#include "framework/os/apple_battle.h"
#include <cassert>

int main()
{
	using Step = OpenApoc::BattlePreparation;
	std::atomic<Step> progress{Step{}};
	assert(progress.load().phase == Step::Idle);
	progress.store({Step::Reading, 0, 0});
	assert(progress.load().percent() == 0);
	int previous = 0;
	for (uint16_t i = 1; i <= 2221; ++i)
	{
		progress.store({Step::Textures, i, 2221});
		assert(progress.load().percent() >= previous);
		previous = progress.load().percent();
	}
	assert(previous == 20);
	for (uint16_t i = 0; i < 48; ++i)
	{
		progress.store({Step::Maps, i, 48});
		const auto percent = progress.load().percent();
		assert(percent >= previous && percent < 100);
		previous = percent;
	}
	progress.store({Step::Ready, 0, 0});
	assert(progress.load().percent() == 100);
}
