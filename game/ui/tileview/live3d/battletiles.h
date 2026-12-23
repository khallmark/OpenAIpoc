#pragma once

#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/groundgl.h"
#include <map>
#include <string>
#include <unordered_set>

namespace OpenApoc
{
// One tileset from the pack written by tools/bake_battle3d.py: the shape and picture of every
// part, and how neighbouring parts join. Follows scene() in ground/model.js, which places the
// same parts for the web viewer's authored layouts.
class BattleTiles
{
  public:
	// Throws when the pack is missing or damaged.
	explicit BattleTiles(const std::string &pack);
	// Place these parts. Changes only what a layout holds: size, instances and batches.
	void place(const OABattleFrame &frame);
	// The parts between tiles, which change on every frame.
	void move(const OABattleFrame &frame);
	GroundMesh map;

  private:
	struct Shape
	{
		int start, count;
		bool glass, field;
		int texture, group, loose, underColumn, onPad;
		std::string effect;
	};
	struct Part
	{
		int sprite = 0, shape = -1;
		bool cutout = false;
		std::string tag;
	};
	std::vector<Shape> shapes;
	std::array<Part, 1024> parts;
	int tube = -1, joined = -1;
	std::array<int, 3> faces{-1, -1, -1};
	bool office = false;
	// The walls at rest, as tile * 4 + kind.
	std::unordered_set<int> walls;
	// Floors that show another height than they block. See plainFloors in groundmesh.cpp.
	bool plain(int sprite) const;
};
} // namespace OpenApoc
