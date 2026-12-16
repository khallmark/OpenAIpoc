#include "game/ui/tileview/citymesh.h"
#include <algorithm>
#include <glm/geometric.hpp>

namespace OpenApoc::City3D
{
void Model::quad(Point a, Point b, Point c, Point d, const Paint &paint, double light)
{
	Quad q{{a, b, c, d}, {}, float(light), paint.index};
	for (int i = 0; i < 4; i++)
	{
		auto p = q.points[i];
		q.uv[i] =
		    paint.project ? paint.project(p.x, p.y, p.z) : UV{paint.index + .5, atlasHeight - .5};
	}
	quads.push_back(q);
}

void Model::frustum(double x, double y, double w, double z, double X, double Y, double W, double Z,
                    const Sides &sides, const Paint &cap)
{
	auto corners = [](double a, double b, double r, double h)
	{
		return std::array<Point, 4>{
		    {{a - r, b - r, h}, {a + r, b - r, h}, {a + r, b + r, h}, {a - r, b + r, h}}};
	};
	auto l = corners(x, y, w, z), u = corners(X, Y, W, Z);
	constexpr double light[] = {.86, .83, 1, .97};
	for (int i = 0; i < 4; i++)
	{
		int j = (i + 1) % 4;
		quad(l[i], l[j], u[j], u[i], sides[i], light[i]);
	}
	if (cap.index >= 0 || cap.project)
		quad(u[0], u[1], u[2], u[3], cap);
}

int Builder::tile(int p) const { return p < 0 || p >= 100000 ? 0 : mesh.layout[p]; }
int Builder::sprite(int t, int u, int v) const
{
	return t < int(mesh.tiles.size()) && u >= 0 && v >= 0 && u < 65 && v < 49
	           ? mesh.tiles[t].sprite[v * 65 + u]
	           : 0;
}
bool Builder::occupied(int t, int i) const
{
	return t < int(mesh.tiles.size()) && i >= 0 && i < 16384 && mesh.tiles[t].solid[i];
}

Instance &Builder::place(sp<Model> shape, int p, int k, int levels, double radius, Part kind)
{
	for (int i = 0; i < levels; i++)
		scene.parts[p + i * 10000] = kind;
	scene.instances.push_back(
	    {shape, {p % 100 * 32 + 16, p / 100 % 100 * 32 + 16, p / 10000 * 16}, k, radius});
	return scene.instances.back();
}

Sheet Builder::stack(std::initializer_list<int> ids)
{
	Rows rows;
	for (int id : ids)
		rows.push_back({id});
	return composite(rows);
}

// Match the clean CITY rectangles in modules.js. Keep the samples indexed for dusk and
// share one padded sheet per shade, regardless of how many times a building occurs.
void Builder::clad(Model &shape)
{
	struct Finish
	{
		int low, high, tile, left, top, width, height, midtone;
	};
	static constexpr Finish finishes[] = {
	    {6, 11, 490, 19, 8, 14, 10, 7},      {16, 19, 229, 45, 18, 11, 10, 17},
	    {20, 25, 398, 20, 30, 16, 8, 23},    {25, 27, 558, 7, 24, 18, 9, 27},
	    {28, 39, 317, 34, 16, 14, 10, 36},   {52, 63, 384, 24, 27, 6, 8, 106},
	    {64, 65, 770, 30, 11, 11, 11, 64},   {66, 75, 248, 23, 21, 9, 8, 72},
	    {76, 85, 766, 16, 16, 32, 9, 84},    {85, 87, 206, 13, 27, 12, 8, 87},
	    {88, 99, 907, 40, 8, 7, 4, 93},      {100, 111, 384, 24, 27, 6, 8, 106},
	    {112, 123, 900, 18, 9, 29, 13, 122}, {124, 135, 638, 27, 15, 22, 12, 129},
	    {136, 142, 247, 11, 30, 8, 4, 140},  {143, 147, 476, 10, 10, 10, 10, 21},
	    {148, 159, 370, 32, 5, 7, 7, 149},   {172, 183, 672, 22, 20, 13, 8, 178},
	    {184, 195, 523, 29, 21, 20, 12, 22}, {196, 207, 229, 45, 18, 11, 10, 17},
	    {208, 215, 770, 30, 11, 11, 11, 64}, {224, 229, 909, 26, 23, 10, 8, 225},
	    {230, 244, 476, 10, 10, 10, 10, 21}};
	constexpr int size = 80;
	for (auto &q : shape.quads)
	{
		int c = q.index;
		if (c < 0)
			continue;
		auto f = std::find_if(std::begin(finishes), std::end(finishes),
		                      [c](const Finish &m) { return c >= m.low && c <= m.high; });
		if (f == std::end(finishes))
			continue;
		auto &s = materials[c];
		if (!s.w)
		{
			s = sheet(size, size, 8);
			int contrast = f->low == 6 || f->low == 66 ? 1 : 2;
			for (int y = 0; y < size; y++)
				for (int x = 0; x < size; x++)
				{
					int src = sprite(f->tile, f->left + x % f->width, f->top + y % f->height);
					if (f->tile == 766)
						src = src == 144 ? 85 : src == 194 ? 83 : src;
					int relief = src ? clamp(src - f->midtone, -contrast, contrast) : 0;
					pixel(s.x + x, s.y + y) = clamp(c + relief, f->low, f->high);
				}
		}
		// The diagonals also give a normal for fans where two corners coincide.
		const auto &p = q.points;
		auto n = glm::abs(glm::cross(p[2] - p[0], p[3] - p[1]));
		double largest = std::max({n.x, n.y, n.z}) - 1e-7;
		int axis = n.x >= largest ? 0 : n.y >= largest ? 1 : 2;
		// Above one tile face, break the stamp into staggered two-pixel patches.
		// Use the same unsigned arithmetic as wallPanel, independent of game RNG.
		bool wall = axis != 2 && n[axis] >= 2 * 32 * 16 && !(c >= 224 && c <= 229);
		auto &panel = wall ? wallMaterials[c] : s;
		if (!panel.w)
		{
			panel = sheet(size, size, 8);
			for (int y = 0; y < size; y++)
				for (int x = 0; x < size; x++)
				{
					int row = y / 2, col = (x + row % 2) / 2;
					uint32_t id = (row * size + col) * 0x9e3779b1u;
					uint32_t seed = (id ^ (id >> 16)) * 0x85ebca6bu;
					int u = (x + (seed >> 16)) % f->width;
					int v = (y + (seed & 65535)) % f->height;
					pixel(panel.x + x, panel.y + y) = pixel(s.x + u, s.y + v);
				}
		}
		auto coordinate = [&](int j, int period, int sign)
		{
			double low = sign * p[0][j], high = low;
			for (auto v : p)
			{
				low = std::min(low, sign * v[j]);
				high = std::max(high, sign * v[j]);
			}
			double start = wall ? clamp(size / 2 + low, 6., std::max(6., size - 6 - (high - low)))
			                    : 6 + low - period * std::floor((low + 1e-7) / period);
			double scale = std::min(1., (size - 6 - start) / std::max(1., high - low));
			return [=](Point v) { return start + (sign * v[j] - low) * scale; };
		};
		auto u = coordinate(axis == 0 ? 1 : 0, f->width, 1);
		auto v = coordinate(axis == 2 ? 1 : 2, f->height, axis == 2 ? 1 : -1);
		for (int i = 0; i < 4; i++)
			q.uv[i] = panel(u(p[i]), v(p[i]));
		q.index = -1;
	}
}

Sheet Builder::sheet(int w, int h, int gap)
{
	if (sheetX + w + gap > atlasWidth)
	{
		sheetX = 8;
		sheetY += rowHeight + 12;
		rowHeight = 0;
	}
	if (sheetY < atlasHeight && sheetY + h >= atlasHeight - 1)
	{
		sheetX = 8;
		sheetY = atlasHeight;
		rowHeight = 0;
	}
	Sheet s{sheetX, sheetY, w, h};
	sheetX += w + gap;
	rowHeight = std::max(rowHeight, h);
	if ((sheetY + h) * atlasWidth > int(scene.atlas.size()))
		scene.atlas.resize((sheetY + h + 7) / 8 * 8 * atlasWidth);
	return s;
}

// Reassemble multi-storey sprites before sampling a wall. The floor above often
// masks rubble or windows painted on the tile below.
Sheet Builder::composite(const Rows &rows, int size)
{
	int w = size * 64 + 1, h = int(rows.size()) * 16 + size * 32 + 1;
	auto s = sheet(w, h);
	for (int k = 0; k < int(rows.size()); k++)
		for (int i = 0; i < int(rows[k].size()); i++)
		{
			int id = rows[k][i];
			if (!id)
				continue;
			int x = i % size, y = i / size, l = s.x + 32 * (size - 1 + x - y),
			    top = s.y + 16 * (int(rows.size()) - 1 - k + x + y);
			for (int b = 0; b < 49; b++)
				for (int a = 0; a < 65; a++)
					if (int c = sprite(id, a, b))
						pixel(l + a, top + b) = c;
		}
	for (int i = s.x; i < s.x + w; i++)
	{
		uint8_t last = 0;
		for (int dir : {1, -1})
			for (int j = 0; j < h; j++)
			{
				auto &c = pixel(i, s.y + (dir == 1 ? j : h - j - 1));
				if (c)
					last = c;
				else
					c = last;
			}
	}
	return s;
}

Builder::Builder(CityMesh &mesh) : mesh(mesh), scene(mesh.scene), footprints(10000), group(100000)
{
	scene = {};
	scene.parts.resize(100000);
	scene.atlas.resize(atlasWidth * atlasHeight);
	for (int i = 0; i < int(mesh.lots.size()); i++)
	{
		auto lot = mesh.lots[i];
		if (!Rect<int>(0, 0, 100, 100).within(lot))
			continue;
		for (int y = lot.p0.y; y < lot.p1.y; y++)
			for (int x = lot.p0.x; x < lot.p1.x; x++)
				footprints[y * 100 + x] = i + 1;
	}
	pairFacades();
	modules();
	buildings();
	vegetation();
	transit();
	std::stable_sort(scene.instances.begin(), scene.instances.end(),
	                 [](const Instance &a, const Instance &b)
	                 {
		                 int ay = int(a.center.y) / 128, by = int(b.center.y) / 128;
		                 return ay == by ? a.center.x < b.center.x : ay < by;
	                 });
}

// Match connected storeys, not entire lots: a courtyard may contain several towers.
void Builder::pairFacades()
{
	std::map<std::tuple<int, int, int>, double> scores;
	auto similar = [&](int a, int b, int flip)
	{
		auto [it, inserted] = scores.try_emplace({a, b, flip});
		if (inserted)
		{
			int both = 0, either = 0;
			for (int z = 2; z < 16; z += 4)
				for (int y = 2; y < 32; y += 4)
					for (int x = 2; x < 32; x += 4)
					{
						bool l = occupied(a, x + 32 * y + 1024 * z),
						     r = occupied(b, (flip & 1 ? 31 - x : x) +
						                         32 * (flip & 2 ? 31 - y : y) + 1024 * z);
						both += l && r;
						either += l || r;
					}
			it->second = double(both) / std::max(1, either);
		}
		return it->second;
	};
	auto part = [&](int p) { return tile(p) > 133 && mesh.tiles[tile(p)].building; };
	for (int seed = 10000; seed < 100000; seed++)
	{
		const int lot = footprints[seed % 10000];
		if (!lot || group[seed] || !part(seed))
			continue;
		std::vector<int> floor{seed};
		group[seed] = seed;
		int l = 99, r = 0, b = 9900, f = 0;
		for (size_t i = 0; i < floor.size(); i++)
		{
			int p = floor[i], x = p % 100, y = p % 10000 - x;
			l = std::min(l, x);
			r = std::max(r, x);
			b = std::min(b, y);
			f = std::max(f, y);
			for (int q : {p - 1, p + 1, p - 100, p + 100})
				if (q / 10000 == seed / 10000 && !group[q] && footprints[q % 10000] == lot &&
				    part(q))
				{
					group[q] = seed;
					floor.push_back(q);
				}
		}
		for (int flip : {3, 1, 2})
		{
			auto reflect = [&](int p)
			{
				int x = p % 100;
				return p + (flip & 1 ? l + r - 2 * x : 0) +
				       (flip & 2 ? b + f - 2 * (p % 10000 - x) : 0);
			};
			double total = 0;
			for (int p : floor)
			{
				int q = reflect(p);
				if (group[q] == seed)
					total += similar(tile(p), tile(q), flip);
			}
			if (total < floor.size() * .82)
				continue;
			for (int p : floor)
			{
				int q = reflect(p);
				if (group[q] != seed || similar(tile(p), tile(q), flip) < .8 ||
				    (tile(q) >= 356 && tile(q) <= 369))
					continue;
				for (int axis : {0, 1})
				{
					int step = axis ? 100 : 1;
					if ((flip & (1 << axis)) && group[p - step] != seed &&
					    (q + step >= 100000 || group[q + step] != seed))
						partners.try_emplace(p * 2 + axis, q, flip == 3);
				}
			}
		}
	}
}

int Builder::opposite(int p, int axis, int d, int along, int level) const
{
	const int step = axis ? 100 : 1;
	auto find = [&](int t, bool reverse)
	{
		int row = level * 1024 + (reverse ? 31 - along : along) * (axis ? 1 : 32);
		for (int i = 31; i >= 0; i--)
			if (occupied(t, row + i * (axis ? 32 : 1)))
				return t + 1024 * i + (reverse ? 32768 : 0);
		return 0;
	};
	auto pair = partners.find(p * 2 + axis);
	if (pair != partners.end())
		if (int result = find(tile(pair->second.first), pair->second.second))
			return result;
	int end = p;
	if (group[p])
		while (end + step < 100000 && group[end + step] == group[p])
			end += step;
	for (int i = end; i >= p; i -= step)
	{
		if (i != p && tile(i) >= 356 && tile(i) <= 369)
			continue;
		if (int result = find(tile(i), false))
			return result;
	}
	return tile(p) + 1024 * (31 - d);
}

// Infer a radial roof profile only for sparse upper lofts with a symmetric painted crest.
void Builder::roof(Rect<int> lot, int &slot)
{
	std::vector<int> parts;
	for (int z = 9; z > 0; z--)
		for (int y = lot.p0.y; y < lot.p1.y; y++)
			for (int x = lot.p0.x; x < lot.p1.x; x++)
			{
				int p = x + 100 * y + 10000 * z;
				if (mesh.tiles[tile(p)].building)
					parts.push_back(p);
			}
	if (parts.empty() || parts.front() / 10000 < 4 || slot >= 10)
		return;
	int top = parts.front() / 10000, base = 16 * (top + 1), floor = base - 64, xMin = 100,
	    yMin = 100, n = 0, solids = 0;
	for (int p : parts)
		if (p / 10000 >= top - 2)
		{
			xMin = std::min(xMin, p % 100);
			yMin = std::min(yMin, p / 100 % 100);
			solids += mesh.tiles[tile(p)].solid.count();
			n++;
		}
	if (n < 9 || solids > n * 3200)
		return;
	std::vector<uint8_t> image(256 * 256);
	auto stamp = [&](int p)
	{
		int x = p % 100 - xMin, y = p / 100 % 100 - yMin;
		for (int v = 0; v < 49; v++)
			for (int u = 0; u < 65; u++)
			{
				int a = 96 + 32 * (x - y) + u, b = 16 * (top - p / 10000 + x + y) + v;
				if (a >= 0 && a < 256 && b >= 0 && b < 256)
					if (int c = sprite(tile(p), u, v))
						image[b * 256 + a] = c;
			}
	};
	std::reverse(parts.begin(), parts.end());
	for (int p : parts)
		if (p / 10000 >= top - 2)
			stamp(p);
	std::array<int, 256> crest;
	crest.fill(256);
	int l = 256, r = -1;
	for (int i = 0; i < 65536; i++)
		if (image[i] && crest[i % 256] == 256)
		{
			crest[i % 256] = i / 256;
			l = std::min(l, i % 256);
			r = std::max(r, i % 256);
		}
	int mid = (l + r + 2) / 2, radius = int((r - l - 2) / std::sqrt(8.));
	if (radius < 32 || radius > 64 || std::abs(mid - 128) > 16)
		return;
	int error = 0;
	for (int i = 1; i < radius; i++)
		error += std::abs(crest[mid - i] - crest[mid + i]);
	if (error > 5 * radius || crest[mid + radius] < crest[mid] + 8)
		return;
	double cx = xMin * 32 + radius + (mid - 128) * .5, cy = yMin * 32 + radius - (mid - 128) * .5;
	if (cx < radius || cy < radius || cx + radius > 3200 || cy + radius > 3200)
		return;
	int origin = base + radius;
	std::fill(image.begin(), image.end(), 0);
	for (int p : parts)
		if (p / 10000 >= top - 2 || (std::abs(p % 100 * 32 + 16 - cx) <= radius + 16 &&
		                             std::abs(p / 100 % 100 * 32 + 16 - cy) <= radius + 16))
		{
			stamp(p);
			if (p / 10000 * 16 >= floor)
				scene.parts[p] = Part::Module;
		}
	for (int x = 0; x < 256; x++)
	{
		int last = 0;
		for (int y = 0; y < 256 && !last; y++)
			last = image[y * 256 + x];
		for (int y = 0; y < 256; y++)
		{
			if (image[y * 256 + x])
				last = image[y * 256 + x];
			pixel(slot * 256 + x, 1920 + y) = last;
		}
	}
	double rim = clamp(origin - (crest[l] + crest[r]) * .5, double(floor),
	                   origin - crest[mid] - radius * sqrt(.5));
	double rise = sqrt(std::max(0., std::pow(origin - rim - crest[mid], 2) - radius * radius * .5));
	auto dome = mksp<Model>();
	auto skin = [&](double x, double y, double z)
	{ return UV{slot * 256 + mid + x - y, 1920 + origin - z + std::abs(x + y) * .5}; };
	auto point = [&](int i, int j)
	{
		double theta = i * pi / 48, phi = std::max(0, j) * pi / 48, r = radius * cos(phi);
		return Point{r * cos(theta), r * sin(theta), j < 0 ? floor : rim + rise * sin(phi)};
	};
	for (int i = 0; i < 96; i++)
		for (int j = -1; j < 24; j++)
			dome->quad(point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1), skin);
	scene.instances.push_back({dome, {cx, cy, 0}, 0, double(radius)});
	slot++;
}
} // namespace OpenApoc::City3D
