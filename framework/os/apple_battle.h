#pragma once
#include <atomic>
#include <cstdint>
#include <string>
namespace OpenApoc
{
// Publish one consistent snapshot from the boot worker to the menu.
struct BattlePreparation
{
	enum Phase : uint32_t
	{
		Idle,
		Reading,
		Textures,
		Maps,
		Ready,
		Failed
	};
	Phase phase;
	uint16_t completed;
	uint16_t total;

	constexpr int percent() const
	{
		if (phase == Ready)
			return 100;
		if (phase == Textures && total)
			return 20 * completed / total;
		if (phase == Maps && total)
			return 20 + 80 * completed / total;
		return 0;
	}
};
extern std::atomic<BattlePreparation> battleProgress;
extern std::atomic<bool> stopBattlePreparation;
std::string battleResources();
bool prepareAppleBattles(const std::string &resources, const std::string &cache,
                         const std::string &disc);
} // namespace OpenApoc
