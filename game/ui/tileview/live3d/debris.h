#pragma once

#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/explorergles.h"
#include "game/ui/tileview/groundgl.h"
#include "library/xorshift.h"
#include <array>
#include <glm/gtc/quaternion.hpp>
#include <map>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace OpenApoc
{
class BattleTiles;

// The pieces of what broke, as ground/debris.js shows them in the web viewer: each part breaks by
// its material, and the pieces fly, land and stay. The game knows nothing of them. The shapes come
// from the pack that tools/bake_battle_models.py writes. Without it nothing is drawn.
class Debris
{
  public:
	explicit Debris(const std::string &pack);
	// Break what broke since the last frame and move the pieces by the game's clock.
	void update(const OABattleFrame &frame, const BattleTiles &tiles);
	// Call from GroundCamera::actors.
	void draw(const OABattleFrame &frame, const GroundCamera &camera, Vec2<int> size,
	          const GroundStage &stage, const GroundFx &fx);

  private:
	struct Shape
	{
		int first, count;
	};
	struct Piece
	{
		const Shape *shape;
		glm::vec3 half;       // of its own axes, all of equal scale
		glm::vec3 at, push;   // in texels of the map
		glm::quat turn, rest; // how it lies now, and how it will come to lie
		glm::vec3 spin;       // the axis it tumbles about, as long as the speed
		glm::vec3 paint;
		float shade, shine, hot; // seconds of glow left
		bool handful, through;   // spreads out as it lands; is the same all through
		bool bounced = false, landed = false;
		float spread = 1, settled = 0;
		int floor = -1; // the tile whose floor holds it, or -1 for the bottom of the map
	};
	struct Look
	{
		int material;
		std::vector<Vec3<float>> paints;
	};

	std::map<std::string, Shape> shapes;
	std::vector<float> vertices;
	std::vector<uint8_t> picture;
	int side = 0;
	std::unordered_map<int, Look> looks; // by kind * 256 + number
	std::vector<Piece> pieces;           // oldest first
	uint32_t seen = 0;
	double seconds = 0;
	Xorshift128Plus<uint32_t> rng{1};

	uint64_t revision = 0;
	Vec3<int> size{0, 0, 0};
	std::unordered_set<int> floors, walls; // tiles, and tiles * 4 + kind

	GLuint program = 0, mesh = 0, texture = 0, instances = 0;
	std::unordered_map<std::string, GLint> places;

	GLint at(const char *name);
	bool prepare();
	float random(float from = 0, float to = 1);
	int tile(const glm::vec3 &at) const;
	void look(const OABattleFrame &frame);
	void shatter(const OABreak &broken, const BattleTiles &tiles, int alien, float share);
	void step(Piece &piece, float time);
};
} // namespace OpenApoc
