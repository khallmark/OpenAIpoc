#pragma once

#include "library/colour.h"
#include "library/vec.h"
#include <array>
#include <bitset>
#include <vector>

namespace OpenApoc
{

// Voxel coordinates within the original 100 x 100 x 10 map (without the extractor's border).
class CityCamera
{
	double yaw = 45, pitch = 30;

  public:
	Vec3<double> center = {1600, 1600, 26};
	double scale = 1;
	Vec2<double> project(Vec3<double> point) const;
	Vec3<double> plane(Vec2<double> screen, double height) const;
	void orbit(double horizontal, double vertical);
	void resetAngles();
	void pan(Vec2<double> delta);
	void zoom(double factor, Vec2<double> cursor, double height);
	void fit(Vec2<int> viewport);
};

class CityMesh
{
  public:
	struct Tile
	{
		std::bitset<32 * 32 * 16> solid;
		std::array<uint8_t, 65 * 49> sprite{}, paint{};
		bool building = false;
	};
	struct Face
	{
		Vec3<int> cell;
		int tile;
		// +X, -X, +Y, -Y, +Z. There are no downward-facing surfaces in the explorer.
		int direction, plane, u, v, width, height;
	};
	std::vector<Tile> tiles{1}; // Zero is empty space.
	std::vector<int> layout = std::vector<int>(100 * 100 * 10);
	std::vector<Face> faces;
	void build();
	double pickHeight(const CityCamera &camera, Vec2<double> cursor) const;
	void render(const CityCamera &camera, Vec2<int> size, const std::vector<Colour> &palette,
	            Colour *pixels, bool original);

  private:
	std::vector<uint8_t> shade;
	std::vector<Colour> colours;
	std::array<std::vector<Colour>, 4> mipmaps;
	void updateTextures(const std::vector<Colour> &palette);
};

} // namespace OpenApoc
