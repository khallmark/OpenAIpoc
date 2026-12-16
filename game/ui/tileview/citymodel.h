#pragma once

#include "library/rect.h"
#include "library/sp.h"
#include <array>
#include <cmath>
#include <functional>
#include <map>
#include <vector>

namespace OpenApoc
{
class CityMesh;
namespace City3D
{
using Point = Vec3<double>;
using UV = Vec2<double>;
using Rows = std::vector<std::vector<int>>;
constexpr double pi = 3.141592653589793;
constexpr int atlasWidth = 2560, atlasHeight = 4096;
inline UV turn(double x, double y, int k)
{
	return std::array<UV, 4>{{{x, y}, {-y, x}, {-x, -y}, {y, -x}}}[k & 3];
}
inline Point rotate(double x, double y, double z, int k) { return {turn(x, y, k), z}; }
inline UV tileUV(int id, double u, double v)
{
	return {8 + id % 32 * 80 + u, 8 + id / 32 * 64 + v};
}
struct Sheet
{
	int x, y, w, h;
	UV operator()(double u, double v) const
	{
		return {x + clamp(u, 1., w - 2.), y + clamp(v, 1., h - 2.)};
	}
};
// Flat materials refer to palette indices. Projected materials are evaluated once at build time.
struct Paint
{
	int index = -1;
	std::function<UV(double, double, double)> project;
	Paint(int index) : index(index) {}
	template <typename F,
	          typename = std::enable_if_t<std::is_invocable_v<F, double, double, double>>>
	Paint(F f) : project(f)
	{
	}
};
using Sides = std::array<Paint, 4>;
inline Paint tilePaint(int t)
{
	return [=](double x, double y, double z)
	{ return tileUV(t, 32 + x - y, 32 + (x + y) / 2 - z); };
}
struct Quad
{
	std::array<Point, 4> points;
	std::array<Vec2<float>, 4> uv;
	float light;
	int index;
};
struct Model
{
	std::vector<Quad> quads;
	bool receiveShadows = false;
	void quad(Point a, Point b, Point c, Point d, const Paint &paint, double light = 1);
	void frustum(double x, double y, double w, double z, double X, double Y, double W, double Z,
	             const Sides &sides, const Paint &cap = -1);
	void frustum(double x, double y, double w, double z, double X, double Y, double W, double Z,
	             const Paint &side, const Paint &cap = -1)
	{
		frustum(x, y, w, z, X, Y, W, Z, {side, side, side, side}, cap);
	}
};
struct Instance
{
	sp<Model> model;
	Point center;
	int rotation;
	double radius;
	Point world(Point p) const { return Vec3<float>(center + rotate(p.x, p.y, p.z, rotation)); }
};
enum class Part : uint8_t
{
	Original,
	Module,
	Rebuilt
};
struct Scene
{
	std::vector<Instance> instances;
	std::vector<Part> parts;
	std::vector<uint8_t> atlas, height, shade, referenceShade;
	std::vector<uint16_t> sun;
	double detailHeight(Point base, Point delta) const;
	void skyline(const CityMesh &mesh);
};

class Builder
{
	CityMesh &mesh;
	Scene &scene;
	int sheetX = 8, sheetY = 2180, rowHeight = 0;
	std::map<int, Sheet> materials, wallMaterials;
	std::vector<int> footprints, group;
	std::map<int, std::pair<int, bool>> partners;
	void pairFacades();
	void roof(Rect<int> lot, int &slot);
	void modules();
	void roads();
	void buildings();
	void vegetation();
	void transit();
	void twinPlant(Model &shape, const Rows &rows);
	void building(Model &shape, const Rows &rows, int type);
	void storey(Model &shape, int type);
	void clad(Model &shape);
	void landmark(Model &shape, const Rows &rows, int type);
	void tower(Model &shape, const Rows &rows, int type);
	Sheet sheet(int w, int h, int gap = 15);
	Sheet composite(const Rows &rows, int size = 1);
	Sheet stack(std::initializer_list<int> ids);
	uint8_t &pixel(int x, int y) { return scene.atlas[y * atlasWidth + x]; }
	int sprite(int t, int u, int v) const;
	int tile(int pos) const;
	bool occupied(int t, int i) const;
	Instance &place(sp<Model> shape, int p, int k = 0, int levels = 1, double radius = 24,
	                Part kind = Part::Module);

  public:
	explicit Builder(CityMesh &mesh);
	int opposite(int pos, int axis, int d, int along, int level) const;
};
} // namespace City3D
} // namespace OpenApoc
