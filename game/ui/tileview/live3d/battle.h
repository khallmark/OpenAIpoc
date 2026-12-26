#pragma once

#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/live3d/battletiles.h"
#include "game/ui/tileview/live3d/debris.h"
#include "game/ui/tileview/live3d/people.h"
#include "game/ui/tileview/live3d/retry.h"

namespace OpenApoc
{
class BattleScene
{
  public:
	explicit BattleScene(const std::string &directory);
	bool draw(OABattleFrame &frame, OATileImage &image);
	bool failed = false;
	SceneRetry retry;

  private:
	std::string directory;
	up<GroundGL> gpu;
	up<BattleTiles> tiles;
	up<People> people;
	up<Debris> debris;
	bool outdated = false;
	std::vector<Colour> pixels;
};
} // namespace OpenApoc
