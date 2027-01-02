#pragma once

#include "game/ui/tileview/citymodel.h"
#include "library/colour.h"
#include "library/vec.h"
#include <array>
#include <bitset>
#include <map>
#include <string>
#include <vector>

namespace OpenApoc
{

// Voxel coordinates within the original 100 x 100 x 10 map (without the extractor's border).
class CityCamera
{
  public:
	double yaw = 45, pitch = 30;
	Vec3<double> center = {1600, 1600, 26};
	double scale = 1;
	Vec2<double> project(Vec3<double> point) const;
	Vec3<double> plane(Vec2<double> screen, double height) const;
	void orbit(double horizontal, double vertical);
	void resetAngles();
	void pan(Vec2<double> delta);
	void zoom(double factor, Vec2<double> cursor, double height, double minimum = .08);
	double fitScale(Vec2<int> viewport) const;
	// How far toward the viewer a point lies from the center, as the renderer orders it.
	double depth(Vec3<double> point) const;
	// Sort effects above their craft without moving the picture.
	double effectDepth(Vec3<double> point) const;
	// The offset that changes depth by one and stays on the same screen position.
	Vec3<double> toward() const;
	void fit(Vec2<int> viewport);
};

class CityMesh
{
  public:
	enum class Style
	{
		Upscaled,
		Filled,
		Projection,
		Voxels,
		Mesh
	};
	struct Settings
	{
		Style style;
		bool lighting = true, dusk = false, motion = false;
		bool layers = false;
	};
	struct Tile
	{
		std::bitset<32 * 32 * 16> solid;
		std::array<uint8_t, 65 * 49> sprite{}, paint{};
		bool general = true;
		bool building = false;
	};
	struct Face
	{
		Vec3<int> cell;
		int tile; // or in the Alien Dimension 4096 * material + left of its cut
		// +X, -X, +Y, -Y, +Z. There are no downward-facing surfaces in the explorer.
		int direction, plane, u, v, width, height;
		int rear = 0, layer = 0; // or the top of its cut as `rear`
		// The side of the GLB model that it is cut from. Only the ground has one.
		const City3D::Quad *side = nullptr;
		City3D::Point point(int i) const;
		// What is drawn, unlike point() for the original voxels. The paint is in the sprite.
		struct Surface
		{
			std::array<City3D::Point, 4> points;
			std::array<Vec2<float>, 4> uv;
			float light;
		};
		Surface surface() const;
	};
	// Optional, provided by the native Live3D renderer.
	std::string patchCache;
	std::vector<Rect<int>> lots;
	City3D::Scene scene;
	std::vector<Tile> tiles{1}; // Zero is empty space.
	std::vector<int> layout = std::vector<int>(100 * 100 * 10);
	std::vector<Face> faces;
	void build(const std::vector<int> &original = {});
	const City3D::Quad *groundSide(int tile, int direction);
	// Add the surfaces of a cell's own tile that face a neighbour with this tile, or with -1
	// those within the cell. They show this cut, only where `kept` allows it: by column, then row.
	void expose(int cell, int direction, int neighbour, const City3D::Scene::Cut &cut,
	            const std::bitset<1024> &kept = std::bitset<1024>().set());
	double pickHeight(const CityCamera &camera, Vec2<double> cursor,
	                  Style style = Style::Filled) const;
	void render(const CityCamera &camera, Vec2<int> size, const std::vector<Colour> &palette,
	            Colour *pixels, Settings settings);
	static Colour background(Vec2<int> size, int x, int y);

  private:
	std::map<int, sp<City3D::Model>> grounds;
	std::vector<Colour> colours;
	std::array<std::vector<Colour>, 4> mipmaps;
	void updateTextures(const std::vector<Colour> &palette);
};

} // namespace OpenApoc
