#pragma once
#include <atomic>
#include <string>
namespace OpenApoc
{
// Called on the boot worker after the disc is mounted. Negative means inactive.
extern std::atomic<int> battleProgress;
extern std::atomic<bool> stopBattlePreparation;
std::string battleResources();
bool prepareAppleBattles(const std::string &resources, const std::string &cache,
                         const std::string &disc);
} // namespace OpenApoc
