#include "game/ui/tileview/citymesh.h"
#include <algorithm>
#include <cmath>
#include <map>
#include <tuple>

namespace OpenApoc
{
namespace
{
constexpr double radians = 3.141592653589793 / 180;

struct Projection
{
	double a, b, t, c;
	Projection(double yaw, double pitch)
	    : a(std::cos(yaw * radians)), b(std::sin(yaw * radians)), t(std::sin(pitch * radians)),
	      c(std::sqrt(2.0 / 3) * std::cos(pitch * radians))
	{
	}
};

void clampCenter(Vec3<double> &center)
{
	center.x = clamp(center.x, 0.0, 3200.0);
	center.y = clamp(center.y, 0.0, 3200.0);
}

Colour bilinear(const Colour *pixel, int stride, float dx, float dy)
{
	auto channel = [&](uint8_t Colour::*c)
	{
		const float top = mix(pixel[0].*c, pixel[1].*c, dx);
		const float bottom = mix(pixel[stride].*c, pixel[stride + 1].*c, dx);
		return uint8_t(mix(top, bottom, dy) + 0.5f);
	};
	return {channel(&Colour::r), channel(&Colour::g), channel(&Colour::b)};
}

// Keep original paint intact. Fill unpainted regions from a consistent adjacent storey,
// then reflect the pattern at the nearest painted edge (surface.js: paint).
void paintTile(CityMesh::Tile &tile, const CityMesh::Tile &below, const CityMesh::Tile &above)
{
	constexpr int count = 65 * 49;
	std::array<int, count> nearest, queue;
	int end = 0;
	for (int i = 0; i < count; i++)
	{
		nearest[i] = tile.sprite[i] ? i : -1;
		if (tile.sprite[i])
			queue[end++] = i;
	}
	if (!end)
		return;
	for (int i = 0; i < end; i++)
	{
		const int p = queue[i];
		for (int next : {p - 1, p + 1, p - 65, p + 65})
		{
			if (next < 0 || next >= count || nearest[next] != -1 ||
			    std::abs(next % 65 - p % 65) > 1)
				continue;
			nearest[next] = nearest[p];
			queue[end++] = next;
		}
	}
	tile.paint = tile.sprite;
	for (int i = 0; i < count; i++)
	{
		auto &index = tile.paint[i];
		const int u = i % 65, v = i / 65;
		if (!index && v <= 32)
			index = above.sprite[i + 16 * 65];
		if (!index && v >= 16)
			index = below.sprite[i - 16 * 65];
		const int x = nearest[i] % 65, y = nearest[i] / 65;
		for (double k : {1.0, 0.5, 0.25})
		{
			if (index)
				break;
			const int a = std::floor(x + (x - u) * k + 0.5), b = std::floor(y + (y - v) * k + 0.5);
			if (a >= 0 && a < 65 && b >= 0 && b < 49)
				index = tile.sprite[b * 65 + a];
		}
		if (!index)
			index = tile.sprite[nearest[i]];
	}
}

struct Patch
{
	int plane, u, v, width, height;
};

// The interior of each tile is reusable. Its boundary depends on the actual neighbouring tile.
std::vector<Patch> patches(const CityMesh::Tile &tile, int direction,
                           const CityMesh::Tile *neighbor)
{
	const int axis = direction / 2, sign = direction % 2 ? -1 : 1;
	const int depth = axis == 2 ? 16 : 32, rows = axis == 2 ? 32 : 16;
	const int stride = axis == 0 ? 1 : axis == 1 ? 32 : 1024;
	const int jump = sign * stride * (neighbor ? 1 - depth : 1);
	const auto &other = neighbor ? neighbor->solid : tile.solid;
	std::vector<Patch> result;
	for (int plane = 0; plane < depth; plane++)
	{
		if ((plane == (sign > 0 ? depth - 1 : 0)) != (neighbor != nullptr))
			continue;
		std::array<bool, 1024> mask;
		for (int i = 0; i < rows * 32; i++)
		{
			const int at = stride * plane + (i % 32) * (axis == 0 ? 32 : 1) +
			               (i / 32) * (axis == 2 ? 32 : 1024);
			mask[i] = tile.solid[at] && !other[at + jump];
		}
		for (int i = 0; i < rows * 32; i++)
		{
			if (!mask[i])
				continue;
			const int x = i % 32, y = i / 32;
			int w = 1, h = 1;
			while (x + w < 32 && mask[i + w])
				w++;
			while (y + h < rows)
			{
				auto row = mask.begin() + i + h * 32;
				if (std::find(row, row + w, false) != row + w)
					break;
				h++;
			}
			for (int j = 0; j < h; j++)
				std::fill_n(mask.begin() + i + j * 32, w, false);
			result.push_back({plane + (sign > 0), x, y, w, h});
		}
	}
	return result;
}
} // namespace

Vec2<double> CityCamera::project(Vec3<double> point) const
{
	const Projection p(yaw, pitch);
	const auto d = point - center;
	return scale * Vec2<double>{d.x * p.b - d.y * p.a, (d.x * p.a + d.y * p.b) * p.t - d.z * p.c};
}

Vec3<double> CityCamera::plane(Vec2<double> screen, double height) const
{
	const Projection p(yaw, pitch);
	const double depth = (screen.y / scale + (height - center.z) * p.c) / p.t;
	return {center.x + p.b * screen.x / scale + p.a * depth,
	        center.y - p.a * screen.x / scale + p.b * depth, height};
}

void CityCamera::orbit(double horizontal, double vertical)
{
	yaw = std::fmod(yaw + horizontal, 360.0);
	pitch = clamp(pitch + vertical, 9.0, 90.0);
}

void CityCamera::resetAngles()
{
	yaw = 45;
	pitch = 30;
}

void CityCamera::pan(Vec2<double> delta)
{
	center = plane(-delta, center.z);
	clampCenter(center);
}

void CityCamera::zoom(double factor, Vec2<double> cursor, double height)
{
	center = plane(cursor, height);
	scale = clamp(scale * factor, 0.08, 18.0);
	pan(cursor);
}

void CityCamera::fit(Vec2<int> viewport)
{
	center = {1600, 1600, 26};
	yaw = 30;
	pitch = 27;
	const Projection p(yaw, pitch);
	const double side = 3200 * (p.a + p.b);
	scale = std::min(std::max(1, viewport.x - 32) / side,
	                 std::max(1, viewport.y - 100) / (side * p.t + 160 * p.c));
}

void CityMesh::build()
{
	std::vector<std::array<int, 2>> layers(tiles.size(), {-1, -1});
	std::map<std::tuple<int, int, int>, std::vector<Patch>> cache;
	faces.clear();
	colours.clear();
	std::vector<uint8_t> height(3200 * 3200);
	for (int p = 0; p < (int)layout.size(); p++)
	{
		const int id = layout[p];
		if (!id)
			continue;
		const int x = p % 100, y = p / 100 % 100, z = p / 10000;
		const int neighbors[] = {x < 99 ? layout[p + 1] : 0, x ? layout[p - 1] : 0,
		                         y < 99 ? layout[p + 100] : 0, y ? layout[p - 100] : 0,
		                         z < 9 ? layout[p + 10000] : 0};
		if (z && tiles[id].building)
		{
			for (int j : {0, 1})
			{
				int donor = j ? neighbors[4] : layout[p - 10000];
				auto &layer = layers[id][j];
				if (!tiles[donor].building || (layer >= 0 && layer != donor))
					donor = 0;
				layer = donor;
			}
		}
		for (int dir = 0; dir < 5; dir++)
		{
			for (int other : {-1, neighbors[dir]})
			{
				auto [it, inserted] = cache.try_emplace(std::make_tuple(id, dir, other));
				if (inserted)
					it->second = patches(tiles[id], dir, other < 0 ? nullptr : &tiles[other]);
				for (const auto &r : it->second)
				{
					faces.push_back({{x, y, z}, id, dir, r.plane, r.u, r.v, r.width, r.height});
					if (dir != 4)
						continue;
					for (int j = 0; j < r.height; j++)
					{
						int start = (32 * y + r.v + j) * 3200 + 32 * x + r.u;
						std::fill_n(height.begin() + start, r.width, z * 16 + r.plane);
					}
				}
			}
		}
	}
	for (size_t i = 1; i < tiles.size(); i++)
		paintTile(tiles[i], tiles[std::max(0, layers[i][0])], tiles[std::max(0, layers[i][1])]);
	// Propagate the skyline one column at a time along the direction of the sun.
	shade.assign(height.size(), 0);
	for (int x = 1; x < 3200; x++)
	{
		for (size_t i = x; i < shade.size(); i += 3200)
		{
			const auto prev = i - 1 + (x % 2) * 3200;
			if (prev < shade.size())
				shade[i] = std::max(0, std::max(height[prev], shade[prev]) - 1);
		}
	}
}

double CityMesh::pickHeight(const CityCamera &camera, Vec2<double> cursor) const
{
	const auto start = camera.plane(cursor, 160);
	const auto delta = camera.plane(cursor, 0) - start;
	const int steps = std::ceil(3 * std::max({160.0, std::abs(delta.x), std::abs(delta.y)}));
	for (int i = 0; i < steps; i++)
	{
		const auto p = start + delta * ((i + 0.5) / steps);
		if (p.x < 0 || p.y < 0 || p.x >= 3200 || p.y >= 3200)
			continue;
		const Vec3<int> v(p);
		const int id = layout[v.x / 32 + 100 * (v.y / 32) + 10000 * (v.z / 16)];
		if (tiles[id].solid[v.x % 32 + 32 * (v.y % 32) + 1024 * (v.z % 16)])
			return p.z;
	}
	return camera.center.z;
}

void CityMesh::updateTextures(const std::vector<Colour> &palette)
{
	if (palette == colours && !colours.empty())
		return;
	colours = palette;
	colours.resize(256);
	// Match the prototype's 8-pixel gutter so the coarsest mip never samples another tile.
	mipmaps[0].resize(tiles.size() * 80 * 64);
	for (size_t i = 0; i < tiles.size(); i++)
	{
		for (int y = 0; y < 64; y++)
		{
			for (int x = 0; x < 80; x++)
			{
				int p = clamp(y - 8, 0, 48) * 65 + clamp(x - 8, 0, 64);
				mipmaps[0][(i * 64 + y) * 80 + x] = colours[tiles[i].paint[p]];
			}
		}
	}
	for (int level = 1; level <= 3; level++)
	{
		const int width = 80 >> level;
		const auto &src = mipmaps[level - 1];
		auto &dest = mipmaps[level];
		dest.resize(src.size() / 4);
		for (size_t p = 0; p < dest.size(); p++)
			dest[p] = bilinear(&src[4 * p - 2 * (p % width)], 2 * width, 0.5f, 0.5f);
	}
}

// Every projected face is a parallelogram. Invert its two screen axes once per face,
// then use local voxel coordinates for both depth and sprite sampling.
void CityMesh::render(const CityCamera &camera, Vec2<int> size, const std::vector<Colour> &palette,
                      Colour *pixels, bool original)
{
	updateTextures(palette);
	const double footprint = std::sqrt(2.0) / camera.scale;
	const int level = clamp(int(std::round(std::log2(footprint))), 0, 3);
	const int stride = 80 >> level;
	const double shrink = 1.0 / (1 << level);
	const auto count = size.x * size.y;
	std::fill_n(pixels, count, Colour{16, 23, 32});
	std::vector<float> depth(count, -1);
	const auto x = camera.project(camera.center + Vec3<double>{1, 0, 0});
	const auto y = camera.project(camera.center + Vec3<double>{0, 1, 0});
	const auto z = camera.project(camera.center + Vec3<double>{0, 0, 1});
	const auto origin = camera.project({0, 0, 0}) + Vec2<double>(size) * 0.5;
	constexpr double light[] = {0.68, 0.92, 0.87, 0.74, 1.0};
	for (const auto &face : faces)
	{
		const int dir = face.direction, axis = dir / 2;
		const auto u = axis == 0 ? y : x, v = axis == 2 ? y : z;
		const double determinant = u.x * v.y - u.y * v.x;
		if ((dir == 1 || dir == 2 ? -determinant : determinant) < 1e-9)
			continue;
		const auto base = face.cell * Vec3<int>{32, 32, 16};
		const auto normal = axis == 0 ? x : axis == 1 ? y : z;
		const auto corner = origin + x * double(base.x) + y * double(base.y) + z * double(base.z) +
		                    normal * double(face.plane) + u * double(face.u) + v * double(face.v);
		const auto du = u * double(face.width), dv = v * double(face.height);
		const int left =
		    std::max(0, int(std::floor(corner.x + std::min(du.x, 0.0) + std::min(dv.x, 0.0))));
		const int right =
		    std::min(size.x, int(std::ceil(corner.x + std::max(du.x, 0.0) + std::max(dv.x, 0.0))));
		const int top =
		    std::max(0, int(std::floor(corner.y + std::min(du.y, 0.0) + std::min(dv.y, 0.0))));
		const int bottom =
		    std::min(size.y, int(std::ceil(corner.y + std::max(du.y, 0.0) + std::max(dv.y, 0.0))));
		if (left >= right || top >= bottom)
			continue;
		const auto &tile = tiles[face.tile];
		const auto *texture = &mipmaps[level][face.tile * stride * (64 >> level)];
		const double inv = 1 / determinant;
		for (int j = top; j < bottom; j++)
		{
			for (int i = left; i < right; i++)
			{
				// Break exact edge ties consistently across adjoining floors and walls.
				const double dx = i + 0.5000001 - corner.x, dy = j + 0.5000003 - corner.y;
				const double a = (dx * v.y - dy * v.x) * inv;
				const double b = (dy * u.x - dx * u.y) * inv;
				if (a < 0 || b < 0 || a >= face.width || b >= face.height)
					continue;
				const int at = j * size.x + i;
				const double lz = axis == 2 ? face.plane : face.v + b;
				const double high = base.z + lz;
				// Along any ray looking down, the highest point is the closest.
				if (high <= depth[at])
					continue;
				depth[at] = high;
				double lx = axis == 0 ? face.plane : face.u + a;
				double ly = axis == 1 ? face.plane : axis == 0 ? face.u + a : face.v + b;
				const int sx = std::min(3199, base.x + int(lx)),
				          sy = std::min(3199, base.y + int(ly));
				if (dir == 1)
					lx = 32 - lx;
				if (dir == 3)
					ly = 32 - ly;
				const double tx = 32 + lx - ly, ty = 16 + (lx + ly) * 0.5 - lz;
				const int texel = int(tx) + 65 * int(ty);
				if (original && tile.sprite[texel])
				{
					pixels[at] = colours[tile.sprite[texel]];
					continue;
				}
				const double h = clamp((shade[sy * 3200 + sx] - high - 1) * 0.5, 0.0, 1.0);
				const double sun = 1 - 0.26 * h * h * (3 - 2 * h);
				Colour colour = original ? Colour{199, 222, 245} : colours[tile.paint[texel]];
				if (!original && footprint > 1)
				{
					const double s = (8 + tx) * shrink - 0.5, t = (8 + ty) * shrink - 0.5;
					colour = bilinear(texture + int(s) + stride * int(t), stride, s - int(s),
					                  t - int(t));
				}
				double gain = sun * (original ? light[dir] : 0.56 + 0.46 * light[dir]);
				if (colour.r > 224 && colour.g > 224 && colour.b < 189)
					gain = 1;
				auto lit = [gain](int channel)
				{ return uint8_t(std::min(255.0, channel * gain + 0.5)); };
				pixels[at] = {lit(colour.r), lit(colour.g), lit(colour.b)};
			}
		}
	}
}

} // namespace OpenApoc
